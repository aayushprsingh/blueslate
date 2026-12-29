# SPDX-License-Identifier: LGPL-2.1-or-later
"""The release check accepts matching versions only, and takes the right changelog section."""
import sys
import unittest

from project import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import release_notes  # noqa: E402

PACKAGE = b'<package xmlns="https://wiki.freecad.org/Package_Metadata"><version>1.2.3</version></package>'
CHANGELOG = "## [Unreleased]\n\n## [1.2.3] - 2000-01-01\n\n### Fixed\n\n- This.\n\n## [1.2.2]\n\n- That.\n"


class ReleaseNotes(unittest.TestCase):
    def test_takes_one_section(self):
        self.assertEqual(release_notes.notes("v1.2.3", PACKAGE, CHANGELOG), "### Fixed\n\n- This.\n")

    def test_refuses_what_does_not_match(self):
        for tag, changelog in (("v1.2.4", CHANGELOG), ("1.2.3", CHANGELOG), ("v1.2.3", "## [1.2.2]\n\n- That.\n")):
            with self.subTest(tag=tag, changelog=changelog), self.assertRaises(ValueError):
                release_notes.notes(tag, PACKAGE, changelog)


if __name__ == "__main__":
    unittest.main()
