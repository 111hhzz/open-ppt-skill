#!/usr/bin/env python3
"Tests for the PPTX -> PPTD converter."

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import import_pptx  # noqa: E402
import yaml  # noqa: E402


MINIMAL_SLIDE = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
         xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
         xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="101014"/></a:solidFill></p:bgPr></p:bg>
    <p:spTree>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="2" name="hero"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="0" y="0"/><a:ext cx="12192000" cy="6858000"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          <a:solidFill><a:srgbClr val="FF6900"><a:alpha val="80000"/></a:srgbClr></a:solidFill>
        </p:spPr>
      </p:sp>
      <p:sp>
        <p:nvSpPr><p:cNvPr id="3" name="title"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
        <p:spPr>
          <a:xfrm><a:off x="762000" y="1117600"/><a:ext cx="8890000" cy="736600"/></a:xfrm>
          <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
          <a:noFill/>
        </p:spPr>
        <p:txBody>
          <a:bodyPr anchor="ctr"/>
          <a:lstStyle/>
          <a:p>
            <a:pPr algn="ctr"><a:lnSpc><a:spcPct val="120000"/></a:lnSpc></a:pPr>
            <a:r>
              <a:rPr lang="en-US" sz="4200" b="1" spc="100">
                <a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>
                <a:latin typeface="MiSans"/>
              </a:rPr>
              <a:t>核心实力</a:t>
            </a:r>
          </a:p>
        </p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>
"""

PRESENTATION_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
                 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>
  <p:sldSz cx="12192000" cy="6858000" type="custom"/>
</p:presentation>
"""

PRESENTATION_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1"
                Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
                Target="slides/slide1.xml"/>
</Relationships>
"""


def build_pptx(path: Path) -> None:
    """Write a minimal but valid PPTX with one slide."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("ppt/presentation.xml", PRESENTATION_XML)
        archive.writestr("ppt/_rels/presentation.xml.rels", PRESENTATION_RELS)
        archive.writestr("ppt/slides/slide1.xml", MINIMAL_SLIDE)


class ImportPptxTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="open-kimi-ppt-import-"))
        self.source = self.tmp / "deck.pptx"
        build_pptx(self.source)
        self.output = self.tmp / "project"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_conversion_creates_manifest_and_pages(self):
        summary = import_pptx.convert(self.source, self.output)
        self.assertEqual(summary["slides"], 1)
        manifest = self.output / "deck.pptd"
        self.assertTrue(manifest.is_file())
        text = manifest.read_text(encoding="utf-8")
        self.assertIn("version: v2", text)
        self.assertIn("pages/01.page", text)
        self.assertTrue((self.output / "pages" / "01.page").is_file())

    def test_slide_size_is_converted_to_pixels(self):
        summary = import_pptx.convert(self.source, self.output)
        self.assertEqual(summary["size"], [960, 540])

    def test_shape_becomes_a_shape_element_with_alpha_colour(self):
        import_pptx.convert(self.source, self.output)
        page = (self.output / "pages" / "01.page").read_text(encoding="utf-8")
        self.assertIn("elementType: shape", page)
        self.assertIn("shapeName: rect", page)
        # 80% alpha -> #FF6900CC
        self.assertIn("#FF6900CC", page)

    def test_text_box_becomes_a_text_element(self):
        import_pptx.convert(self.source, self.output)
        page = (self.output / "pages" / "01.page").read_text(encoding="utf-8")
        self.assertIn("elementType: text", page)
        self.assertIn("核心实力", page)
        self.assertIn("fontSize: 42", page)
        self.assertIn("align:", page)
        self.assertIn("middle", page)
        self.assertIn("MiSans", page)

    def test_background_is_converted(self):
        import_pptx.convert(self.source, self.output)
        page = (self.output / "pages" / "01.page").read_text(encoding="utf-8")
        self.assertIn("background:", page)
        self.assertIn("#101014", page)

    def test_refuses_to_overwrite_non_empty_output(self):
        self.output.mkdir(parents=True)
        (self.output / "keep.txt").write_text("x", encoding="utf-8")
        with self.assertRaises(import_pptx.ImportError_):
            import_pptx.convert(self.source, self.output)

    def test_missing_input_raises(self):
        with self.assertRaises(import_pptx.ImportError_):
            import_pptx.convert(self.tmp / "missing.pptx", self.output)

    def test_generated_yaml_is_parseable(self):
        import_pptx.convert(self.source, self.output)
        manifest = yaml.safe_load(
            (self.output / "deck.pptd").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["version"], "v2")
        self.assertEqual(manifest["pages"], ["pages/01.page"])
        page = yaml.safe_load(
            (self.output / "pages" / "01.page").read_text(encoding="utf-8")
        )
        self.assertEqual(len(page["elements"]), 2)


if __name__ == "__main__":
    unittest.main()
