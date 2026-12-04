"""Every source tag the checker prints must be documented. Standard library only."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "residential-space-designer"
REFS = SKILL / "references"


def documented():
    sources = (REFS / "sources.md").read_text()
    tags = set(re.findall(r"\*\*\[([^\]]+)\]\*\*", sources))
    tags |= set(json.loads((REFS / "video_sources.json").read_text())["videos"])
    return tags | {"std"}


def cited_by_checker():
    """Tags inside the messages passed to rep.warn / rep.error."""
    code = (SKILL / "scripts" / "check_layout.py").read_text()
    tags = set()
    for call in re.findall(r"rep\.(?:warn|error)\((.*?)\)\s*$", code, re.S | re.M):
        tags |= set(re.findall(r"\[([A-Z][A-Za-z0-9-]*(?: R\d+(?:\.\d+)*)?|std)\]", call))
    for m in re.finditer(r"#\s*\[([A-Z][A-Za-z0-9-]*)\]", code):   # constant comments like  # [NKBA]
        tags.add(m.group(1))
    return tags


class TestSourceTags(unittest.TestCase):
    def test_checker_tags_are_documented(self):
        docs = documented()
        missing = []
        for tag in sorted(cited_by_checker()):
            base = tag.split(" R")[0]             # "IRC R310" is documented as [IRC]
            if tag not in docs and base not in docs:
                missing.append(tag)
        self.assertEqual(missing, [], "add these to references/sources.md")

    def test_found_the_usual_tags(self):
        """Guard against the regex silently matching nothing."""
        tags = cited_by_checker()
        for t in ("NKBA", "IRC-P", "CPSC", "YT-K1", "SMPTE", "std"):
            self.assertIn(t, tags)

    def test_reference_tags_are_documented(self):
        """Tags in the room modules' source columns are documented too (video IDs included)."""
        docs = documented()
        missing = set()
        for f in (REFS / "rooms").rglob("*.md"):
            for tag in re.findall(r"\[((?:YT|HT)-[A-Z]\d+)\]", f.read_text()):
                if tag not in docs:
                    missing.add(f"{f.name}: {tag}")
        self.assertEqual(sorted(missing), [])


if __name__ == "__main__":
    unittest.main()
