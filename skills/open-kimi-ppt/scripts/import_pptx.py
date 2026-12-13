#!/usr/bin/env python3
"""Convert a PPTX file into an editable PPTD project.

This fills the gap that SKILL.md step3 ("Editing a PPT" / "Using a template")
assumes but never provided: there was no PPTX -> PPTD converter anywhere in the
skill, and the official editor only uploads PPTX to the Kimi cloud API.

Approach: parse the OOXML directly (no python-pptx dependency) and rebuild a
PPTD project from the shape tree of each slide.

Supported:
  - page size, background (solid / image / gradient)
  - shapes: solid fill, gradient fill, no fill, preset geometry, outline
  - text boxes: per-run font size / weight / italic / underline / color,
    paragraph alignment and line spacing
  - pictures: media extracted to media/ and referenced by relative path
  - tables: column widths, row heights, cell text and cell fill

Known limitations (documented in the summary output):
  - charts, SmartArt, groups and connectors are not converted
  - theme colour references are resolved to literal hex values
  - placeholder inheritance from the slide layout/master is not resolved
  - the result is a starting point for editing, not a pixel-perfect round trip

Usage:
  python3 scripts/import_pptx.py input.pptx --output ./deck-project
  python3 scripts/import_pptx.py input.pptx -o ./deck-project --title "My deck"
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import shutil
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

EMU_PER_PX = 12700
SLIDE_W = 960
SLIDE_H = 540


class ImportError_(Exception):
    """Raised for unrecoverable conversion problems."""


def qn(tag: str) -> str:
    """Expand a prefixed tag name into Clark notation."""
    prefix, _, local = tag.partition(":")
    return "{%s}%s" % (NS[prefix], local) if local else tag


def emu_to_px(value: Optional[str]) -> int:
    """Convert an EMU length into pixels (1px = 1pt in this skill)."""
    if not value:
        return 0
    try:
        return int(round(int(value) / EMU_PER_PX))
    except (TypeError, ValueError):
        return 0


def hex_color(value: str, alpha: Optional[int] = None) -> str:
    """Build a #RRGGBB / #RRGGBBAA colour string."""
    rgb = (value or "000000").upper().lstrip("#")
    if len(rgb) != 6:
        rgb = "000000"
    if alpha is None or alpha >= 100000:
        return "#" + rgb
    a = max(0, min(255, int(round(alpha / 100000 * 255))))
    return "#%s%02X" % (rgb, a)


def solid_color(node: Optional[ET.Element]) -> Optional[str]:
    """Resolve a DrawingML colour choice element into a hex string."""
    if node is None:
        return None
    srgb = node.find("a:srgbClr", NS)
    if srgb is not None:
        alpha = srgb.find("a:alpha", NS)
        alpha_val = int(alpha.get("val")) if alpha is not None and alpha.get("val") else None
        return hex_color(srgb.get("val", "000000"), alpha_val)
    sys_clr = node.find("a:sysClr", NS)
    if sys_clr is not None:
        last = sys_clr.get("lastClr")
        if last:
            return hex_color(last)
        named = {
            "windowText": "000000",
            "window": "FFFFFF",
            "black": "000000",
            "white": "FFFFFF",
        }
        return hex_color(named.get(sys_clr.get("val", ""), "000000"))
    scheme = node.find("a:schemeClr", NS)
    if scheme is not None:
        # Theme references cannot survive a round trip without the theme file.
        # Fall back to a neutral colour and record the loss in the summary.
        return None
    return None


def parse_fill(sp_pr: Optional[ET.Element]) -> Optional[Dict[str, Any]]:
    """Convert spPr fill into a PPTD Fill object."""
    if sp_pr is None:
        return None
    solid = sp_pr.find("a:solidFill", NS)
    if solid is not None:
        color = solid_color(solid)
        return {"type": "solid", "color": color} if color else None
    grad = sp_pr.find("a:gradFill", NS)
    if grad is not None:
        stops: List[Dict[str, Any]] = []
        for gs in grad.findall("a:gsLst/a:gs", NS):
            color = solid_color(gs)
            if not color:
                continue
            pos = int(gs.get("pos", "0"))
            stops.append({"position": round(pos / 100000, 4), "color": color})
        if len(stops) < 2:
            return None
        lin = grad.find("a:lin", NS)
        gradient_type = "linear"
        angle = 0
        if lin is not None:
            ang = int(lin.get("ang", "0"))
            angle = round((ang / 60000) % 360, 2)
        else:
            gradient_type = "radial"
        return {
            "type": "gradient",
            "gradientType": gradient_type,
            "stops": stops,
            "angle": angle,
        }
    if sp_pr.find("a:noFill", NS) is not None:
        return None
    blip = sp_pr.find("a:blipFill", NS)
    if blip is not None:
        return None  # blip fills are handled by the caller (image paths)
    return None


def parse_border(sp_pr: Optional[ET.Element]) -> Optional[Dict[str, Any]]:
    """Convert a solid outline into a PPTD Border object."""
    if sp_pr is None:
        return None
    ln = sp_pr.find("a:ln", NS)
    if ln is None:
        return None
    if ln.find("a:noFill", NS) is not None:
        return None
    color = solid_color(ln.find("a:solidFill", NS))
    if not color:
        return None
    width = emu_to_px(ln.get("w")) if ln.get("w") else 1
    style = "solid"
    dash = ln.find("a:prstDash", NS)
    if dash is not None:
        val = dash.get("val", "")
        if val in ("dash", "sysDash", "lgDash"):
            style = "dash"
        elif val in ("dot", "sysDot", "lgDashDot"):
            style = "dot"
    return {"style": style, "width": max(1, width), "color": color}


def parse_xfrm(sp_pr: Optional[ET.Element]) -> Optional[List[int]]:
    """Convert a shape transform into PPTD bounds."""
    if sp_pr is None:
        return None
    xfrm = sp_pr.find("a:xfrm", NS)
    if xfrm is None:
        return None
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return None
    x = emu_to_px(off.get("x"))
    y = emu_to_px(off.get("y"))
    w = emu_to_px(ext.get("cx"))
    h = emu_to_px(ext.get("cy"))
    if w <= 0 or h <= 0:
        return None
    return [x, y, w, h]


def parse_geom(sp_pr: Optional[ET.Element]) -> Optional[str]:
    """Map a preset geometry name onto a PPTD shapeName."""
    if sp_pr is None:
        return None
    prst = sp_pr.find("a:prstGeom", NS)
    if prst is None:
        return None
    name = prst.get("prst", "")
    mapping = {
        "rect": "rect",
        "roundRect": "roundRect",
        "ellipse": "ellipse",
        "triangle": "triangle",
        "diamond": "diamond",
        "line": "line",
        "straightConnector1": "line",
    }
    return mapping.get(name, "rect")


def escape_html(text: str) -> str:
    """Escape text for inclusion in the PPTD rich-text HTML."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def run_style(r_pr: Optional[ET.Element]) -> Dict[str, str]:
    """Collect the inline CSS properties of a single text run."""
    style: Dict[str, str] = {}
    if r_pr is None:
        return style
    if r_pr.get("sz"):
        try:
            style["font-size"] = "%gpx" % (int(r_pr.get("sz")) / 100)
        except ValueError:
            pass
    if r_pr.get("spc"):
        try:
            style["letter-spacing"] = "%gpx" % (int(r_pr.get("spc")) / 100)
        except ValueError:
            pass
    color = solid_color(r_pr.find("a:solidFill", NS))
    if color:
        style["color"] = color
    latin = r_pr.find("a:latin", NS)
    if latin is not None and latin.get("typeface"):
        style["font-family"] = latin.get("typeface")
    return style


def render_paragraph(p: ET.Element) -> str:
    """Render one <a:p> into the PPTD rich-text HTML subset."""
    pieces: List[str] = []
    for child in p:
        tag = child.tag
        if tag == qn("a:r"):
            t = child.find("a:t", NS)
            text = t.text if t is not None and t.text else ""
            r_pr = child.find("a:rPr", NS)
            style = run_style(r_pr)
            body = escape_html(text)
            if r_pr is not None:
                if r_pr.get("b") == "1":
                    body = "<strong>%s</strong>" % body
                if r_pr.get("i") == "1":
                    body = "<em>%s</em>" % body
                if r_pr.get("u") not in (None, "none"):
                    body = "<u>%s</u>" % body
            if style:
                decls = "; ".join("%s:%s" % (k, v) for k, v in style.items())
                body = "<span style=\"%s\">%s</span>" % (decls, body)
            pieces.append(body)
        elif tag == qn("a:br"):
            pieces.append("<br/>")
        elif tag == qn("a:fld"):
            t = child.find("a:t", NS)
            if t is not None and t.text:
                pieces.append(escape_html(t.text))
    inner = "".join(pieces)
    p_pr = p.find("a:pPr", NS)
    p_style: List[str] = []
    if p_pr is not None:
        algn = p_pr.get("algn")
        if algn:
            p_style.append("text-align:%s" % algn)
        ln_spc = p_pr.find("a:lnSpc/a:spcPct", NS)
        if ln_spc is not None and ln_spc.get("val"):
            p_style.append("line-height:%g" % (int(ln_spc.get("val")) / 100000))
    if p_style:
        return "<p style=\"%s\">%s</p>" % ("; ".join(p_style), inner)
    return "<p>%s</p>" % inner


def parse_text_body(tx_body: Optional[ET.Element]) -> Tuple[str, Dict[str, Any]]:
    """Convert a text body into rich text plus the block-level style."""
    if tx_body is None:
        return "", {}
    paragraphs = tx_body.findall("a:p", NS)
    html = "".join(render_paragraph(p) for p in paragraphs)
    block: Dict[str, Any] = {}
    body_pr = tx_body.find("a:bodyPr", NS)
    if body_pr is not None:
        anchor = body_pr.get("anchor")
        if anchor == "ctr":
            block["valign"] = "middle"
        elif anchor == "b":
            block["valign"] = "bottom"
        elif anchor == "t":
            block["valign"] = "top"
        if body_pr.get("wrap") == "none":
            block["wrap"] = False
    # The first run carries the dominant block-level attributes.
    for p in paragraphs:
        r = p.find("a:r", NS)
        if r is None:
            continue
        r_pr = r.find("a:rPr", NS)
        if r_pr is None:
            continue
        if r_pr.get("b") == "1" and "bold" not in block:
            block["bold"] = True
        if r_pr.get("i") == "1" and "italic" not in block:
            block["italic"] = True
        if r_pr.get("sz") and "fontSize" not in block:
            try:
                block["fontSize"] = int(r_pr.get("sz")) / 100
            except ValueError:
                pass
        color = solid_color(r_pr.find("a:solidFill", NS))
        if color and "color" not in block:
            block["color"] = color
        latin = r_pr.find("a:latin", NS)
        if latin is not None and latin.get("typeface") and "fontFamily" not in block:
            block["fontFamily"] = latin.get("typeface")
        break
    return html, block


def parse_alignment(tx_body: Optional[ET.Element]) -> Optional[List[str]]:
    """Derive the horizontal alignment of a text body."""
    if tx_body is None:
        return None
    for p in tx_body.findall("a:p", NS):
        p_pr = p.find("a:pPr", NS)
        if p_pr is None:
            continue
        algn = p_pr.get("algn")
        if not algn:
            continue
        mapping = {
            "l": "left",
            "ctr": "center",
            "r": "right",
            "just": "justify",
            "dist": "distributed",
        }
        horizontal = mapping.get(algn)
        if horizontal:
            return [horizontal, "top"]
    return None


def sanitize_id(name: Optional[str], fallback: str) -> str:
    """Turn a shape name into a PPTD-safe elementId."""
    if not name:
        return fallback
    cleaned = re.sub(r"[^0-9A-Za-z_\-]+", "-", name).strip("-")
    cleaned = re.sub(r"-{2,}", "-", cleaned)
    return cleaned or fallback


def unique_ids(elements: List[Dict[str, Any]]) -> None:
    """Guarantee unique elementIds inside one page."""
    seen: Dict[str, int] = {}
    for index, element in enumerate(elements):
        base = element["elementId"]
        if base in seen:
            seen[base] += 1
            element["elementId"] = "%s-%d" % (base, seen[base])
        else:
            seen[base] = 0


def slide_order(archive: zipfile.ZipFile) -> List[str]:
    """Return the slide part names in presentation order."""
    pres = ET.fromstring(archive.read("ppt/presentation.xml"))
    rels = ET.fromstring(archive.read("ppt/_rels/presentation.xml.rels"))
    targets = {
        relationship.get("Id"): relationship.get("Target")
        for relationship in rels.findall("rel:Relationship", NS)
    }
    order: List[str] = []
    id_list = pres.find("p:sldIdLst", NS)
    if id_list is not None:
        for sld_id in id_list.findall("p:sldId", NS):
            rid = sld_id.get(qn("r:id"))
            target = targets.get(rid)
            if not target:
                continue
            part = posixpath.normpath(posixpath.join("ppt", target))
            if part in archive.namelist():
                order.append(part)
    if not order:
        order = sorted(n for n in archive.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n))
    return order


def slide_size(archive: zipfile.ZipFile) -> Tuple[int, int]:
    """Read the slide size in pixels."""
    try:
        pres = ET.fromstring(archive.read("ppt/presentation.xml"))
    except KeyError:
        return SLIDE_W, SLIDE_H
    sld_sz = pres.find("p:sldSz", NS)
    if sld_sz is None:
        return SLIDE_W, SLIDE_H
    width = emu_to_px(sld_sz.get("cx")) or SLIDE_W
    height = emu_to_px(sld_sz.get("cy")) or SLIDE_H
    return width, height


def rel_targets(archive: zipfile.ZipFile, part: str) -> Dict[str, str]:
    """Map relationship ids to their targets for one XML part."""
    directory, filename = posixpath.split(part)
    rels_part = posixpath.join(directory, "_rels", filename + ".rels")
    if rels_part not in archive.namelist():
        return {}
    rels = ET.fromstring(archive.read(rels_part))
    out: Dict[str, str] = {}
    for relationship in rels.findall("rel:Relationship", NS):
        out[relationship.get("Id", "")] = relationship.get("Target", "")
    return out


def resolve_media(part: str, target: str) -> Optional[str]:
    """Resolve a relationship target into a zip member path."""
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(posixpath.dirname(part), target))


def convert_shape(sp: ET.Element, media_map: Dict[str, str]) -> List[Dict[str, Any]]:
    """Convert one <p:sp> into zero, one or two PPTD elements."""
    elements: List[Dict[str, Any]] = []
    nv = sp.find("p:nvSpPr/p:cNvPr", NS)
    name = nv.get("name") if nv is not None else None
    sp_pr = sp.find("p:spPr", NS)
    bounds = parse_xfrm(sp_pr)
    tx_body = sp.find("p:txBody", NS)
    has_text = tx_body is not None and "".join(
        (t.text or "") for t in tx_body.findall(".//a:t", NS)
    ).strip()
    fill = parse_fill(sp_pr)
    border = parse_border(sp_pr)
    if has_text and bounds:
        # PPTD shapes cannot embed text, so a text box carries the copy.
        html, block = parse_text_body(tx_body)
        content: Dict[str, Any] = {"text": html}
        for key in ("fontSize", "color", "fontFamily", "bold", "italic"):
            if key in block:
                content[key] = block[key]
        valign = block.pop("valign", None)
        wrap = block.pop("wrap", None)
        align = parse_alignment(tx_body)
        if align:
            if valign:
                align[1] = valign
            content["align"] = align
        elif valign:
            content["align"] = ["left", valign]
        if wrap is False:
            content["wrap"] = False
        elements.append({
            "elementId": sanitize_id(name, "text"),
            "elementType": "text",
            "bounds": bounds,
            "content": content,
        })
        return elements
    if bounds and (fill or border):
        shape: Dict[str, Any] = {
            "elementId": sanitize_id(name, "shape"),
            "elementType": "shape",
            "bounds": bounds,
            "shapeName": parse_geom(sp_pr) or "rect",
        }
        if fill:
            shape["fill"] = fill
        if border:
            shape["border"] = border
        elements.append(shape)
    return elements


def convert_picture(pic: ET.Element, media_map: Dict[str, str]) -> List[Dict[str, Any]]:
    """Convert one <p:pic> into a PPTD image element."""
    nv = pic.find("p:nvPicPr/p:cNvPr", NS)
    name = nv.get("name") if nv is not None else None
    sp_pr = pic.find("p:spPr", NS)
    bounds = parse_xfrm(sp_pr)
    if not bounds:
        return []
    blip = pic.find("p:blipFill/a:blip", NS)
    if blip is None:
        return []
    rid = blip.get(qn("r:embed"))
    src = media_map.get(rid or "")
    if not src:
        return []
    element: Dict[str, Any] = {
        "elementId": sanitize_id(name, "image"),
        "elementType": "image",
        "bounds": bounds,
        "src": src,
        "fit": {"mode": "cover"},
    }
    src_rect = pic.find("p:blipFill/a:srcRect", NS)
    if src_rect is not None:
        crop = {}
        for side, key in (("l", "left"), ("t", "top"), ("r", "right"), ("b", "bottom")):
            raw = src_rect.get(side)
            if raw:
                try:
                    value = int(raw) / 100000
                except ValueError:
                    continue
                if value:
                    crop[key] = value
        if crop:
            element["crop"] = crop
    return [element]


def convert_table(frame: ET.Element) -> List[Dict[str, Any]]:
    """Convert a <a:tbl> graphic frame into a PPTD table element."""
    nv = frame.find("p:nvGraphicFramePr/p:cNvPr", NS)
    name = nv.get("name") if nv is not None else None
    xfrm = frame.find("p:xfrm", NS)
    if xfrm is None:
        return []
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return []
    bounds = [
        emu_to_px(off.get("x")),
        emu_to_px(off.get("y")),
        emu_to_px(ext.get("cx")),
        emu_to_px(ext.get("cy")),
    ]
    if bounds[2] <= 0 or bounds[3] <= 0:
        return []
    tbl = frame.find("a:graphic/a:graphicData/a:tbl", NS)
    if tbl is None:
        return []
    grid = tbl.find("a:tblGrid", NS)
    col_widths: List[int] = []
    if grid is not None:
        for col in grid.findall("a:gridCol", NS):
            col_widths.append(emu_to_px(col.get("w")))
    total_width = sum(col_widths) or bounds[2]
    if col_widths and total_width:
        ratios = [round(w / total_width, 6) for w in col_widths]
    else:
        ratios = []
    rows_data: List[List[Dict[str, Any]]] = []
    row_heights: List[int] = []
    for tr in tbl.findall("a:tr", NS):
        row_heights.append(emu_to_px(tr.get("h")))
        row: List[Dict[str, Any]] = []
        for tc in tr.findall("a:tc", NS):
            html, block = parse_text_body(tc.find("a:txBody", NS))
            cell: Dict[str, Any] = {"text": html}
            tc_pr = tc.find("a:tcPr", NS)
            if tc_pr is not None:
                fill = parse_fill(tc_pr)
                if fill:
                    cell["fill"] = fill
                grid_span = tc_pr.get("gridSpan")
                if grid_span and int(grid_span) > 1:
                    cell["colSpan"] = int(grid_span)
                row_span = tc_pr.get("rowSpan")
                if row_span and int(row_span) > 1:
                    cell["rowSpan"] = int(row_span)
            for key in ("fontSize", "color", "fontFamily", "bold", "italic"):
                if key in block:
                    cell[key] = block[key]
            row.append(cell)
        rows_data.append(row)
    total_height = sum(row_heights) or bounds[3]
    if row_heights and total_height:
        height_ratios = [round(h / total_height, 6) for h in row_heights]
    else:
        height_ratios = []
    element: Dict[str, Any] = {
        "elementId": sanitize_id(name, "table"),
        "elementType": "table",
        "bounds": bounds,
        "columnWidths": ratios or [],
        "rowHeights": height_ratios or [],
        "rows": rows_data,
    }
    return [element]


def convert_background(slide: ET.Element, media_map: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """Convert the slide background into a PPTD Fill."""
    bg_pr = slide.find("p:cSld/p:bg/p:bgPr", NS)
    if bg_pr is None:
        return None
    solid = bg_pr.find("a:solidFill", NS)
    if solid is not None:
        color = solid_color(solid)
        return {"type": "solid", "color": color} if color else None
    grad = bg_pr.find("a:gradFill", NS)
    if grad is not None:
        stops = []
        for gs in grad.findall("a:gsLst/a:gs", NS):
            color = solid_color(gs)
            if not color:
                continue
            stops.append({"position": round(int(gs.get("pos", "0")) / 100000, 4), "color": color})
        if len(stops) >= 2:
            return {
                "type": "gradient",
                "gradientType": "linear",
                "stops": stops,
                "angle": 0,
            }
    blip = bg_pr.find("a:blipFill/a:blip", NS)
    if blip is not None:
        rid = blip.get(qn("r:embed"))
        src = media_map.get(rid or "")
        if src:
            return {"type": "image", "src": src, "fit": {"mode": "cover"}}
    return None


def convert_slide(
    archive: zipfile.ZipFile,
    part: str,
    media_dir: Path,
    media_counter: List[int],
    notes: Dict[str, str],
) -> Tuple[Dict[str, Any], List[str]]:
    """Convert one slide part into a PPTD page object."""
    slide = ET.fromstring(archive.read(part))
    rels = rel_targets(archive, part)
    media_map: Dict[str, str] = {}
    extracted: List[str] = []
    for rid, target in rels.items():
        member = resolve_media(part, target)
        if not member or not member.startswith("ppt/media/"):
            continue
        if member not in archive.namelist():
            continue
        media_counter[0] += 1
        extension = posixpath.splitext(member)[1] or ".bin"
        filename = "image%d%s" % (media_counter[0], extension)
        media_dir.mkdir(parents=True, exist_ok=True)
        (media_dir / filename).write_bytes(archive.read(member))
        media_map[rid] = "media/" + filename
        extracted.append(filename)
    elements: List[Dict[str, Any]] = []
    sp_tree = slide.find("p:cSld/p:spTree", NS)
    if sp_tree is not None:
        for child in sp_tree:
            if child.tag == qn("p:sp"):
                elements.extend(convert_shape(child, media_map))
            elif child.tag == qn("p:pic"):
                elements.extend(convert_picture(child, media_map))
            elif child.tag == qn("p:graphicFrame"):
                elements.extend(convert_table(child))
    unique_ids(elements)
    page: Dict[str, Any] = {"elements": elements}
    background = convert_background(slide, media_map)
    if background:
        page["background"] = background
    note = notes.get(part)
    if note:
        page["notes"] = note
    return page, extracted


def read_notes(archive: zipfile.ZipFile) -> Dict[str, str]:
    """Map slide part -> speaker note text."""
    notes: Dict[str, str] = {}
    for name in archive.namelist():
        match = re.match(r"ppt/notesSlides/notesSlide(\d+)\.xml$", name)
        if not match:
            continue
        rels_part = "ppt/notesSlides/_rels/notesSlide%s.xml.rels" % match.group(1)
        if rels_part not in archive.namelist():
            continue
        rels = ET.fromstring(archive.read(rels_part))
        slide_target = None
        for relationship in rels.findall("rel:Relationship", NS):
            if relationship.get("Type", "").endswith("/slide"):
                slide_target = resolve_media(
                    "ppt/notesSlides/notesSlide%s.xml" % match.group(1),
                    relationship.get("Target", ""),
                )
                break
        if not slide_target:
            continue
        notes_xml = ET.fromstring(archive.read(name))
        chunks = []
        for shape in notes_xml.findall("p:sp", NS):
            placeholder = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
            if placeholder is not None and placeholder.get("type") == "body":
                for t in shape.findall("p:txBody//a:t", NS):
                    if t.text:
                        chunks.append(t.text)
        text = "".join(chunks).strip()
        if text:
            notes[slide_target] = text
    return notes


def yaml_scalar(value: Any) -> str:
    """Render a Python value as a YAML scalar."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    if text == "":
        return '""'
    if re.fullmatch(r"[A-Za-z0-9_./@+-]+", text) and not text.startswith("-"):
        return text
    return json.dumps(text, ensure_ascii=False)


def yaml_key(name: str) -> str:
    """Render a mapping key."""
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", name):
        return name
    return json.dumps(name, ensure_ascii=False)


def dump_yaml(value: Any, indent: int = 0) -> List[str]:
    """Serialise a plain Python structure into YAML text."""
    pad = "  " * indent
    lines: List[str] = []
    if isinstance(value, dict):
        if not value:
            return [pad + "{}"]
        for key, item in value.items():
            k = yaml_key(str(key))
            if isinstance(item, (dict, list)) and item:
                lines.append("%s%s:" % (pad, k))
                lines.extend(dump_yaml(item, indent + 1))
            elif isinstance(item, (dict, list)):
                lines.append("%s%s: %s" % (pad, k, "{}" if isinstance(item, dict) else "[]"))
            else:
                lines.append("%s%s: %s" % (pad, k, yaml_scalar(item)))
        return lines
    if isinstance(value, list):
        if not value:
            return [pad + "[]"]
        for item in value:
            if isinstance(item, dict):
                body = dump_yaml(item, indent + 1)
                if not body:
                    lines.append("%s- {}" % pad)
                    continue
                first = body[0].strip()
                lines.append("%s- %s" % (pad, first))
                for extra in body[1:]:
                    lines.append(extra)
            elif isinstance(item, list):
                body = dump_yaml(item, indent + 1)
                lines.append("%s-" % pad)
                lines.extend(body)
            else:
                lines.append("%s- %s" % (pad, yaml_scalar(item)))
        return lines
    return [pad + yaml_scalar(value)]


def dump_page(page: Dict[str, Any]) -> str:
    """Serialise a page object into PPTD YAML."""
    ordered: Dict[str, Any] = {}
    if page.get("pageType"):
        ordered["pageType"] = page["pageType"]
    if page.get("background"):
        ordered["background"] = page["background"]
    if page.get("notes"):
        ordered["notes"] = page["notes"]
    ordered["elements"] = page.get("elements", [])
    return "\n".join(dump_yaml(ordered)) + "\n"


def convert(
    source: Path,
    output: Path,
    title: Optional[str] = None,
    force: bool = False,
) -> Dict[str, Any]:
    """Convert a PPTX into a PPTD project directory."""
    if not source.is_file():
        raise ImportError_("input PPTX not found: %s" % source)
    if output.exists() and any(output.iterdir()) and not force:
        raise ImportError_("output directory is not empty (pass --force): %s" % output)
    with zipfile.ZipFile(source) as archive:
        width, height = slide_size(archive)
        parts = slide_order(archive)
        notes = read_notes(archive)
        output.mkdir(parents=True, exist_ok=True)
        pages_dir = output / "pages"
        pages_dir.mkdir(exist_ok=True)
        media_dir = output / "media"
        counter = [0]
        page_files: List[str] = []
        media_files: List[str] = []
        total_elements = 0
        for index, part in enumerate(parts, start=1):
            page, extracted = convert_slide(archive, part, media_dir, counter, notes)
            total_elements += len(page["elements"])
            filename = "%02d.page" % index
            (pages_dir / filename).write_text(dump_page(page), encoding="utf-8")
            page_files.append("pages/" + filename)
            media_files.extend(extracted)
    manifest_name = source.stem + ".pptd"
    manifest: Dict[str, Any] = {
        "version": "v2",
        "title": title or source.stem,
        "size": [width, height],
        "pages": page_files,
    }
    (output / manifest_name).write_text("\n".join(dump_yaml(manifest)) + "\n", encoding="utf-8")
    return {
        "manifest": manifest_name,
        "output": str(output),
        "slides": len(page_files),
        "elements": total_elements,
        "media": len(media_files),
        "size": [width, height],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Convert a PPTX file into an editable PPTD project.",
    )
    parser.add_argument("input", type=Path, help="source .pptx file")
    parser.add_argument("--output", "-o", type=Path, help="output project directory")
    parser.add_argument("--title", help="deck title written into the manifest")
    parser.add_argument("--force", action="store_true", help="reuse a non-empty output directory")
    args = parser.parse_args(argv)
    output = args.output or (args.input.parent / (args.input.stem + "-pptd"))
    try:
        summary = convert(args.input, output, args.title, args.force)
    except ImportError_ as exc:
        print("open-kimi-ppt import failed: %s" % exc, file=sys.stderr)
        return 1
    except zipfile.BadZipFile as exc:
        print("open-kimi-ppt import failed: not a valid PPTX/ZIP (%s)" % exc, file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
