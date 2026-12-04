#!/usr/bin/env python3
"""Build the standalone keyhole-view skill as a ZIP for skill marketplaces such as Agensi.

SKILL.md and README.md live next to this script. The code is copied unchanged from the
plugin, so the package never drifts from what the plugin ships, and the version comes from
the plugin manifest. The ZIP holds one folder named after the skill, SKILL.md at its root.
Before writing, a smoke test unpacks the ZIP and renders a small session with it.

    python3 packaging/agensi/build.py        # writes dist/keyhole-view-<version>.zip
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
NAME = "keyhole-view"
# Path inside the skill folder -> source. view.py finds common.py and transcripts.py
# one level up from itself, as it does in the plugin.
FILES = {
    "SKILL.md": HERE / NAME / "SKILL.md",
    "README.md": HERE / NAME / "README.md",
    "LICENSE": REPO / "LICENSE",
    "common.py": PLUGIN / "common.py",
    "transcripts.py": PLUGIN / "transcripts.py",
    "tools/view.py": PLUGIN / "tools/view.py",
}
LIMIT_FILES, LIMIT_BYTES = 100, 5 * 1024 * 1024  # Agensi's upload limits


def package(version):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for inside, source in FILES.items():
            text = source.read_text(encoding="utf-8")
            if inside == "SKILL.md":
                text, count = re.subn(r"(?m)^version: .*$", f"version: {version}", text,
                                      count=1)
                if not count:
                    sys.exit("SKILL.md has no version line")
            entry = zipfile.ZipInfo(f"{NAME}/{inside}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.external_attr = 0o644 << 16
            archive.writestr(entry, text, zipfile.ZIP_DEFLATED)
    return buffer.getvalue()


def smoke(data):
    """Render a two-event session from the unpacked ZIP, outside this repository."""
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp)
        zipfile.ZipFile(io.BytesIO(data)).extractall(temp / "skills")
        session = temp / "session.jsonl"
        session.write_text("\n".join(json.dumps(record) for record in [
            {"uuid": "a", "timestamp": "2026-01-01T10:00:00Z",
             "message": {"role": "user", "content": "smoke test prompt"}},
            {"uuid": "b", "timestamp": "2026-01-01T10:00:05Z",
             "message": {"role": "assistant", "content": [{"type": "text", "text": "done"}]}},
        ]) + "\n", encoding="utf-8")
        page = temp / "page.html"
        run = subprocess.run([sys.executable, str(temp / "skills" / NAME / "tools/view.py"),
                              str(session), "--output", str(page)],
                             cwd=temp, capture_output=True, text=True)
        if run.returncode or "smoke test prompt" not in page.read_text(encoding="utf-8"):
            sys.exit(f"Smoke test failed:\n{run.stdout}{run.stderr}")


def main():
    manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if len(FILES) > LIMIT_FILES:
        sys.exit("Too many files for one upload")
    data = package(version)
    if len(data) > LIMIT_BYTES:
        sys.exit("Package is over the upload size limit")
    smoke(data)
    output = REPO / "dist" / f"{NAME}-{version}.zip"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(data)
    print(f"{output} ({len(data):,} bytes, {len(FILES)} files, version {version})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
