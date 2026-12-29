# SPDX-License-Identifier: LGPL-2.1-or-later
"""Check that a tag, package.xml and CHANGELOG.md have the same version, and print its changelog section.

python3 tools/release_notes.py vX.Y.Z
"""
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "{https://wiki.freecad.org/Package_Metadata}version"


def notes(tag, package, changelog):
    """The changelog section of a tag's version. Raise ValueError if the versions differ."""
    match = re.fullmatch(r"v(\d+\.\d+\.\d+)", tag)
    if not match:
        raise ValueError(f"The tag {tag!r} is not of the form vX.Y.Z")
    version = match[1]
    found = sorted({v.text for v in ET.fromstring(package).iter(VERSION)})
    if found != [version]:
        raise ValueError(f"package.xml has version {', '.join(found)}, the tag has {version}")
    # a section ends at the next one, or at the link definitions at the end of the file
    section = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## |^\[[^\]\n]+\]:|\Z)", changelog,
                        re.M | re.S)
    if not section or not section[1].strip():
        raise ValueError(f"CHANGELOG.md has no section for {version}")
    return section[1].strip() + "\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        package = (ROOT / "package.xml").read_bytes()
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        sys.stdout.buffer.write(notes(sys.argv[1], package, changelog).encode("utf-8"))
    except (OSError, ValueError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
