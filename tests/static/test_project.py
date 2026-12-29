# SPDX-License-Identifier: LGPL-2.1-or-later
"""The version numbers agree, and links between documents lead somewhere."""
import re
import unittest
import urllib.parse
import xml.etree.ElementTree as ET

from project import ROOT, files, name, read

NS = "{https://wiki.freecad.org/Package_Metadata}"


class Versions(unittest.TestCase):
    def test_package_and_changelog_agree(self):
        package = ET.parse(ROOT / "package.xml").getroot()
        versions = [v.text for v in package.iter(NS + "version")]
        self.assertEqual(len(versions), 3)
        released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", read("CHANGELOG.md"), re.M)
        newest = max(released, key=lambda v: tuple(map(int, v.split("."))))
        self.assertEqual(versions, [newest] * 3)

    def test_files_named_in_the_package_exist(self):
        package = ET.parse(ROOT / "package.xml").getroot()
        named = [e.get("file") for e in package.iter(NS + "license")] + [e.text for e in package.iter(NS + "icon")]
        self.assertEqual([f for f in named if f and not (ROOT / f).is_file()], [])


class Links(unittest.TestCase):
    def test_relative_links_exist(self):
        broken = []
        for path in files(".md"):
            text = re.sub(r"```.*?```|`[^`\n]*`", "", read(path), flags=re.S)
            for link in re.findall(r"\]\(\s*<?([^)>\s]+)", text) + re.findall(r"^\[[^\]]+\]:\s*(\S+)", text, re.M):
                if re.match(r"[a-z][a-z0-9+.-]*:|#", link, re.I):
                    continue
                target = urllib.parse.unquote(link.split("#")[0])
                if not (path.parent / target).exists():
                    broken.append(f"{name(path)}: {link}")
        self.assertEqual(broken, [])


if __name__ == "__main__":
    unittest.main()
