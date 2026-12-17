import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from generate import render, ROOT

class ProfileTests(unittest.TestCase):
    def test_svgs(self):
        for path in (ROOT / "assets").glob("*.svg"):
            root = ET.parse(path).getroot()
            self.assertTrue(root.tag.endswith("}svg"))
    def test_readme_assets(self):
        for path in re.findall(r'src="(assets/[^"]+)"', (ROOT / "README.md").read_text()):
            self.assertTrue((ROOT / path).is_file(), path)
    def test_generation(self):
        user = {"repositories": {"totalCount": 2}, "followers": {"totalCount": 3},
                "contributionsCollection": {"contributionCalendar": {"totalContributions": 3,
                "weeks": [{"contributionDays": [{"weekday": 0, "contributionCount": 3},
                                               {"weekday": 1, "contributionCount": 0}]}]}}}
        result = render(user)
        self.assertEqual(len(result), 3)
        for svg in result.values():
            ET.fromstring(svg)
        self.assertIn("animateMotion", result["pacman.svg"])
        self.assertIn(">3</text>", result["metrics.svg"])

if __name__ == "__main__":
    unittest.main()
