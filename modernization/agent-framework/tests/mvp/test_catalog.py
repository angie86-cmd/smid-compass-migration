"""The code catalog and the human catalog (test-cases.md) must list the same cases."""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import catalog  # noqa: E402

DOCS = [HERE.parents[3] / "docs" / "validation" / "mvp" / "testing" / f"iteration-{n}" / "test-cases.md" for n in (1, 2)]
RETIRED = {"TC-I1-30", "TC-I1-52"}  # documented, not (or no longer) automated here


class CatalogTests(unittest.TestCase):
    def test_every_catalog_case_is_documented_and_vice_versa(self):
        documented = {i for doc in DOCS for i in re.findall(r"^\| (TC-(?:I[12]|WEB)-\d+) ", doc.read_text(encoding="utf-8"), re.M)}
        coded = {c.id for c in catalog.CASES}
        self.assertEqual(coded - documented, set(), "in code, missing from test-cases.md")
        self.assertEqual(documented - coded - RETIRED, set(), "in test-cases.md, missing from catalog.py (or add to RETIRED with a reason)")

    def test_ci_cases_name_tests_and_others_name_a_group(self):
        for c in catalog.CASES:
            self.assertTrue(c.tests if c.targets == ("ci",) else c.group, c.id)


if __name__ == "__main__":
    unittest.main()
