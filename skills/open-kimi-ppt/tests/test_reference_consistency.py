#!/usr/bin/env python3
"Consistency checks for the reference layer: fonts and design systems."

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
REFERENCE = SKILL_DIR / "reference"
DESIGN_SYSTEM = REFERENCE / "design_system"


def find_editor_root() -> Path:
    """Locate the bundled neo-ppt mirror.

    The editor lives in different places depending on the layout:
      - repository:  <repo>/skills/open-kimi-ppt/  ->  <repo>/editor/
      - installed:   <skill>/                     ->  <skill>/editor/
    """
    for candidate in (SKILL_DIR / "editor", SKILL_DIR.parent.parent / "editor"):
        if (candidate / "neo-ppt" / "assets").is_dir():
            return candidate
    return SKILL_DIR / "editor"


EDITOR_ROOT = find_editor_root()
EDITOR_FONTS = EDITOR_ROOT / "neo-ppt" / "fonts" / "fnt"

# The official editor lists 24 bundled families; only some ship with the mirror.
UNAVAILABLE_FONTS = {
    "Noto Sans SC",
    "思源宋体",
    "得意黑",
    "LXGW Bright",
    "ZCOOL KuaiLe",
    "精品点阵体",
    "站酷文艺体",
    "阿里妈妈刀隶体",
    "飞波正点体",
    "程荣光刻楷",
    "站酷庆科黄油体",
    "Long Cang",
}

# Named in the old catalogue but absent from the editor font list entirely.
UNSUPPORTED_FONTS = {"阿里妈妈东方大楷", "阿里妈妈数黑体", "霞鹜新致宋"}


def bundled_fonts() -> set:
    if not EDITOR_FONTS.is_dir():
        return set()
    return {p.stem for p in EDITOR_FONTS.glob("*.fntdata")}


def editor_font_families() -> set:
    """Families the official editor knows about (from its font manifest)."""
    source = EDITOR_ROOT / "neo-ppt" / "assets" / "ThumbnailSlide-COLdjDXw.js"
    if not source.is_file():
        return set()
    text = source.read_text(encoding="utf-8")
    return set(re.findall(r"fntdataUrl:`[^`]*?/([^/]+)\.fntdata", text))


def fonts_md() -> str:
    return (REFERENCE / "fonts.md").read_text(encoding="utf-8")


def tier_rows(text: str, start: str, end: str) -> list:
    i = text.find(start)
    j = text.find(end) if end else len(text)
    segment = text[i:j]
    rows = []
    for line in segment.splitlines():
        match = re.match(r"^\| ([^|]+?) \|", line)
        if not match:
            continue
        name = match.group(1).strip()
        if name == "Font name" or not name.strip("- "):
            continue
        rows.append(name)
    return rows


class FontTierTests(unittest.TestCase):
    """fonts.md must match what is actually bundled and what the editor supports."""

    def setUp(self) -> None:
        self.text = fonts_md()
        self.bundled = bundled_fonts()
        self.editor = editor_font_families()

    def test_tier_a_is_exactly_the_bundled_set(self):
        tier_a = set(tier_rows(self.text, "## Tier A", "## Tier B"))
        self.assertTrue(self.bundled, "no bundled fonts found - repo layout changed?")
        self.assertEqual(tier_a, self.bundled)

    def test_tier_b_families_are_known_to_the_editor_but_not_bundled(self):
        tier_b = set(tier_rows(self.text, "## Tier B", "## Tier C"))
        self.assertTrue(tier_b)
        for name in tier_b:
            self.assertIn(name, self.editor, f"{name} is not in the editor font list")
            self.assertNotIn(name, self.bundled, f"{name} must not be bundled")

    def test_tier_c_families_are_unknown_to_the_editor(self):
        tier_c = set(tier_rows(self.text, "## Tier C", "## Fallback map"))
        self.assertTrue(tier_c)
        for name in tier_c:
            self.assertNotIn(name, self.editor, f"{name} should not be in the editor font list")

    def test_tiers_do_not_overlap(self):
        a = set(tier_rows(self.text, "## Tier A", "## Tier B"))
        b = set(tier_rows(self.text, "## Tier B", "## Tier C"))
        c = set(tier_rows(self.text, "## Tier C", "## Fallback map"))
        self.assertFalse(a & b)
        self.assertFalse(b & c)
        self.assertFalse(a & c)

    def test_every_editor_family_is_documented(self):
        a = set(tier_rows(self.text, "## Tier A", "## Tier B"))
        b = set(tier_rows(self.text, "## Tier B", "## Tier C"))
        self.assertEqual(self.editor - (a | b), set())

    def test_fallback_map_covers_every_unavailable_font(self):
        i = self.text.find("## Fallback map")
        section = self.text[i:]
        for name in UNAVAILABLE_FONTS | UNSUPPORTED_FONTS:
            self.assertIn(name, section, f"{name} has no fallback entry")

    def test_presets_never_pair_an_unavailable_font(self):
        """A {latin, ea} pair must only reference bundled families."""
        if not self.bundled:
            self.skipTest("editor mirror not present")
        bad = []
        for path in DESIGN_SYSTEM.rglob("design.md"):
            text = path.read_text(encoding="utf-8")
            for match in re.finditer(r"\{latin:\s*([^,]+?),\s*ea:\s*([^}]+?)\}", text):
                for slot in (match.group(1), match.group(2)):
                    name = slot.strip()
                    if name and name not in self.bundled:
                        bad.append((path.name, name))
        self.assertEqual(bad, [])


class DesignSystemLayoutTests(unittest.TestCase):
    """The two preset libraries must stay split, indexed and unambiguous."""

    def setUp(self) -> None:
        self.main = sorted((DESIGN_SYSTEM / "main").glob("*/*/design.md"))
        self.extra = sorted((DESIGN_SYSTEM / "extra").glob("*/*/design.md"))

    def test_both_libraries_exist_with_thirty_presets(self):
        self.assertEqual(len(self.main), 30)
        self.assertEqual(len(self.extra), 30)

    def test_no_preset_is_lost(self):
        self.assertEqual(len(self.main) + len(self.extra), 60)

    def test_index_lists_every_preset(self):
        index = (DESIGN_SYSTEM / "index.md").read_text(encoding="utf-8")
        for path in self.main + self.extra:
            rel = path.relative_to(DESIGN_SYSTEM).as_posix()
            self.assertIn(rel, index, f"{rel} missing from index.md")

    def test_index_documents_every_name_collision(self):
        main_slugs = {p.parent.name for p in self.main}
        extra_slugs = {p.parent.name for p in self.extra}
        collisions = main_slugs & extra_slugs
        self.assertEqual(len(collisions), 16)
        index = (DESIGN_SYSTEM / "index.md").read_text(encoding="utf-8")
        for slug in collisions:
            self.assertIn(f"`{slug}`", index)

    def test_colliding_presets_really_differ(self):
        """The split only makes sense if the two files are different designs."""
        for path in self.main:
            slug = path.parent.name
            other = DESIGN_SYSTEM / "extra" / path.parent.parent.name / slug / "design.md"
            if not other.is_file():
                continue
            hex_re = re.compile(r"#[0-9A-Fa-f]{6}\b")
            a = set(hex_re.findall(path.read_text(encoding="utf-8")))
            b = set(hex_re.findall(other.read_text(encoding="utf-8")))
            self.assertFalse(a == b, f"{slug} is identical in both libraries")

    def test_no_legacy_numbered_tree_remains(self):
        legacy = [p for p in DESIGN_SYSTEM.iterdir() if p.is_dir() and re.match(r"^0\d_", p.name)]
        self.assertEqual(legacy, [])


class ThemeDocLinkTests(unittest.TestCase):
    """theme.md / theme_EN.md must point at files that exist."""

    def test_theme_links_resolve(self):
        # theme.md lives at the repository root, not inside the skill folder.
        roots = [SKILL_DIR, SKILL_DIR.parent.parent, SKILL_DIR.parent]
        for name in ("theme.md", "theme_EN.md"):
            path = next((r / name for r in roots if (r / name).is_file()), None)
            if path is None:
                continue
            text = path.read_text(encoding="utf-8")
            targets = re.findall(r"skills/open-kimi-ppt/reference/design_system/[^)\s]+\.md", text)
            self.assertTrue(targets, f"{name} has no design system links")
            for target in targets:
                # Resolve the link relative to wherever theme.md was found.
                resolved = (path.parent / target).resolve()
                self.assertTrue(resolved.is_file(), f"{name}: broken link {target}")


if __name__ == "__main__":
    unittest.main()
