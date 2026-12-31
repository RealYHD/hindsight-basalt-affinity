#!/usr/bin/env python3
"""Stamp the released version into version.py.

Invoked by semantic-release's @semantic-release/exec prepare step
(see .releaserc.json). Usage: python3 scripts/sync-version.py <version>
"""

import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
version_file = root / "version.py"

if len(sys.argv) != 2:
    sys.exit("usage: sync-version.py <version>")

version = sys.argv[1].lstrip("v")
text = version_file.read_text()
new = re.sub(r'__version__\s*=\s*"[^"]*"', f'__version__ = "{version}"', text)
if new == text:
    if f'__version__ = "{version}"' in text:
        print(f"version.py already at {version}")
        sys.exit(0)
    sys.exit(f"version.py does not declare __version__ (wanted {version})")
version_file.write_text(new)
print(f"version.py -> {version}")
