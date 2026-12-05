#!/usr/bin/env python3
"""Build keyhole's standalone skills as ZIPs for skill marketplaces such as Agensi.

keyhole-session-viewer is the session reader alone. keyhole-token-audit adds the per-tool
report, which imports the guard to replay its limits; no hook is installed. Each skill's
SKILL.md and README.md live in a folder next to this script. The code is copied unchanged
from the plugin, so a package never drifts from what the plugin ships, and the version
comes from the plugin manifest. Each ZIP holds one folder named after the skill, SKILL.md
at its root. Before writing, a smoke test unpacks each ZIP and runs its scripts on a small
session.

    python3 packaging/agensi/build.py        # writes dist/<skill>-<version>.zip
"""

import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins/keyhole"
# Plugin files each skill carries, at the same relative paths: the scripts find
# common.py, transcripts.py and hooks/ one level up from tools/, as in the plugin.
SKILLS = {
    "keyhole-session-viewer": ["common.py", "transcripts.py", "tools/view.py"],
    "keyhole-token-audit": ["common.py", "transcripts.py", "keyhole.default.json",
                      "hooks/guard.py", "tools/report.py", "tools/view.py"],
}
LIMIT_FILES, LIMIT_BYTES = 100, 5 * 1024 * 1024  # Agensi's upload limits
PROMPT = "smoke test prompt"


def sources(name):
    files = {"SKILL.md": HERE / name / "SKILL.md", "README.md": HERE / name / "README.md",
             "LICENSE": REPO / "LICENSE"}
    files.update({inside: PLUGIN / inside for inside in SKILLS[name]})
    return files


def package(name, version):
    files = sources(name)
    if len(files) > LIMIT_FILES:
        sys.exit(f"{name}: too many files for one upload")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for inside, source in files.items():
            text = source.read_text(encoding="utf-8")
            if inside == "SKILL.md":
                text, count = re.subn(r"(?m)^version: .*$", f"version: {version}", text,
                                      count=1)
                if not count:
                    sys.exit(f"{name}: SKILL.md has no version line")
            entry = zipfile.ZipInfo(f"{name}/{inside}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, text, zipfile.ZIP_DEFLATED)
    data = buffer.getvalue()
    if len(data) > LIMIT_BYTES:
        sys.exit(f"{name}: over the upload size limit")
    return data


def smoke(name, data):
    """Run the unpacked skill's scripts on a small session, outside this repository."""
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        zipfile.ZipFile(io.BytesIO(data)).extractall(temp / "skills")
        tools = temp / "skills" / name / "tools"
        session = temp / "session.jsonl"
        session.write_text("\n".join(json.dumps(record) for record in [
            {"uuid": "a", "timestamp": "2026-01-01T10:00:00Z",
             "message": {"role": "user", "content": PROMPT}},
            {"uuid": "b", "timestamp": "2026-01-01T10:00:05Z",
             "message": {"role": "assistant", "content": [{"type": "text", "text": "done"}]}},
        ]) + "\n", encoding="utf-8")
        page = temp / "page.html"
        checks = [([tools / "view.py", session, "--output", page],
                   lambda out: PROMPT in page.read_text(encoding="utf-8"))]
        if (tools / "report.py").exists():
            checks.append(([tools / "report.py", session], lambda out: "1 sessions" in out))
        for command, passed in checks:
            run = subprocess.run([sys.executable, *map(str, command)], cwd=temp,
                                 capture_output=True, text=True)
            if run.returncode or not passed(run.stdout):
                sys.exit(f"{name}: smoke test of {command[0].name} failed:\n"
                         f"{run.stdout}{run.stderr}")


def main():
    manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    for name in SKILLS:
        data = package(name, version)
        smoke(name, data)
        output = REPO / "dist" / f"{name}-{version}.zip"
        output.parent.mkdir(exist_ok=True)
        output.write_bytes(data)
        print(f"{output} ({len(data):,} bytes, {len(sources(name))} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
