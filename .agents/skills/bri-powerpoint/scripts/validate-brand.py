"""Read-only BRI OOXML checks; never extracts, renders, or edits a presentation.

Strict-faithful edits require slide_id, shape_id, find and replace. Repair edits
use operation set_text_color, set_geometry, set_fill or delete_shape; deletion
also requires an exact allow_delete_shape_ids entry and an unprotected original.
Legacy kind aliases and PascalCase keys remain supported. No action authorizes
logo/artwork, notes, design or payload changes.
"""

import argparse
import colorsys
import copy
import hashlib
import json
import math
import posixpath
import stat
import zlib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from xml.parsers import expat
from zipfile import BadZipFile, ZipFile


ROOT = Path(__file__).resolve().parents[1]
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships"}
MAX_PART, MAX_TOTAL, MAX_XML, MAX_ENTRIES = 32 << 20, 256 << 20, 8 << 20, 4096
INPUT_ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, BadZipFile,
                ET.ParseError, expat.ExpatError, RuntimeError, zlib.error, NotImplementedError)


def tokens():
    return json.loads((ROOT / "assets/bri-design-tokens.json").read_text(encoding="utf-8"))


def rgb(value):
    value = value.lstrip("#")
    if len(value) != 6:
        raise ValueError("Expected a six-digit RGB color")
    return tuple(int(value[offset:offset + 2], 16) / 255 for offset in (0, 2, 4))


def contrast_ratio(foreground, background):
    def luminance(color):
        channels = rgb(color) if isinstance(color, str) else color
        linear = [value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
                  for value in channels]
        return sum(value * weight for value, weight in zip(linear, (.2126, .7152, .0722)))
    first, second = sorted((luminance(foreground), luminance(background)))
    return (second + .05) / (first + .05)


def parse_xml(payload):
    if len(payload) > MAX_XML:
        raise ValueError("XML size limit exceeded")
    parser = expat.ParserCreate()
    def reject(*unused):
        raise ValueError("DTD/entity declarations are forbidden")
    parser.StartDoctypeDeclHandler = reject
    parser.EntityDeclHandler = reject
    parser.ExternalEntityRefHandler = reject
    parser.Parse(payload, True)
    root = ET.fromstring(payload)
    pending = [(root, 0)]
    count = 0
    while pending:
        node, depth = pending.pop()
        count += 1
        if depth > 128 or count > 100000:
            raise ValueError("XML complexity limit exceeded")
        pending.extend((child, depth + 1) for child in node)
    return root


def safe_name(name):
    decoded = unquote(name)
    return (bool(decoded) and not decoded.startswith("/") and "\\" not in decoded
            and ":" not in decoded and "\x00" not in decoded
            and all(piece not in ("", ".", "..") for piece in decoded.split("/")))


class Package:
    def __init__(self, path):
        self.data, self.xml, self.rels = {}, {}, {}
        canonical_names, xml_bytes = set(), 0
        path = Path(path)
        if path.stat().st_size > MAX_TOTAL:
            raise ValueError("ZIP size limit exceeded")
        with ZipFile(path) as archive:
            members = archive.infolist()
            if len(members) > MAX_ENTRIES or sum(item.file_size for item in members) > MAX_TOTAL:
                raise ValueError("ZIP entry/expanded-size limit exceeded")
            for item in members:
                name = item.filename
                if not safe_name(name.rstrip("/") if item.is_dir() else name):
                    raise ValueError("Unsafe ZIP part path: " + name)
                if item.is_dir():
                    continue
                canonical = unquote(name).casefold()
                if canonical in canonical_names or stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("Duplicate or symlink ZIP part: " + name)
                canonical_names.add(canonical)
                if (item.flag_bits & 1 or item.file_size > MAX_PART
                        or (item.file_size > (1 << 20) and item.file_size > 250 * max(item.compress_size, 1))):
                    raise ValueError("Encrypted or oversized ZIP part: " + name)
                with archive.open(item) as stream:
                    payload = stream.read(MAX_PART + 1)
                if len(payload) != item.file_size or len(payload) > MAX_PART:
                    raise ValueError("ZIP expanded-size mismatch: " + name)
                self.data[name] = payload
                if name.endswith((".xml", ".rels", ".svg")):
                    xml_bytes += len(payload)
                    if xml_bytes > 32 << 20:
                        raise ValueError("Total XML size limit exceeded")
                    self.xml[name] = parse_xml(payload)

    def relationships(self, report):
        expected = {"officeDocument": "p:presentation", "slide": "p:sld", "slideLayout": "p:sldLayout",
                    "slideMaster": "p:sldMaster", "notesSlide": "p:notes", "theme": "a:theme", "tags": "p:tagLst"}
        content_types = self.xml.get("[Content_Types].xml")
        if content_types is None:
            issue(report, "CONTENT_TYPES_MISSING", "Missing [Content_Types].xml")
        elif content_types.tag != "{http://schemas.openxmlformats.org/package/2006/content-types}Types":
            issue(report, "CONTENT_TYPES_INVALID", "Invalid content types root")
        else:
            for entry in content_types:
                if entry.get("PartName") and unquote(entry.get("PartName")).lstrip("/") not in self.data:
                    issue(report, "CONTENT_TYPE_TARGET", "Content-type override references a missing part")
        for name, root in self.xml.items():
            if not name.endswith(".rels"):
                continue
            source = "" if name == "_rels/.rels" else posixpath.join(
                posixpath.dirname(posixpath.dirname(name)), posixpath.basename(name)[:-5])
            if root.tag != q("rel:Relationships") or (source and source not in self.data):
                issue(report, "RELATIONSHIP_OWNER", "Invalid relationship part: " + name)
            links = self.rels.setdefault(source, {})
            for relation in root:
                identifier, kind = relation.get("Id"), relation.get("Type", "").rsplit("/", 1)[-1]
                raw = relation.get("Target", "")
                external = relation.get("TargetMode") == "External"
                if not identifier or identifier in links or not kind:
                    issue(report, "RELATIONSHIP_ID", "Missing/duplicate relationship ID in " + name)
                if external:
                    permitted = urlsplit(raw).scheme.lower() in ("http", "https", "mailto")
                    issue(report, "EXTERNAL_RELATIONSHIP", "Uninspected external " + kind + " in " + source, manual=permitted)
                    target = raw
                else:
                    decoded = unquote(raw)
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), decoded))
                    if decoded.startswith("/"):
                        target = decoded.lstrip("/")
                    if not safe_name(target):
                        raise ValueError("Unsafe relationship target in " + name)
                    if target not in self.data:
                        issue(report, "RELATIONSHIP_MISSING", source + " references absent " + target)
                    elif kind in expected and (target not in self.xml or self.xml[target].tag != q(expected[kind])):
                        issue(report, "RELATIONSHIP_TYPE", "Wrong XML root for " + kind + ": " + target)
                links[identifier] = (kind, target, external)
        for part, root in self.xml.items():
            for node in root.iter():
                for key, value in node.attrib.items():
                    if key.startswith("{" + NS["r"] + "}") and value not in self.rels.get(part, {}):
                        issue(report, "RELATIONSHIP_REFERENCE", part + " uses undefined relationship " + value)

    def targets(self, part, kind):
        return [target for relation, target, external in self.rels.get(part, {}).values()
                if relation == kind and not external and target in self.xml]

    def tags(self, part, element):
        result = {}
        paths = ("p:cSld/p:custDataLst/p:tags", "p:custDataLst/p:tags")
        if element.tag in {q("p:" + kind) for kind in ("sp", "pic", "graphicFrame", "grpSp", "cxnSp")}:
            paths = ("*/p:nvPr/p:custDataLst/p:tags",)
        for path in paths:
            for reference in element.findall(path, NS):
                relation = self.rels.get(part, {}).get(reference.get(q("r:id")))
                if relation and relation[0] == "tags" and not relation[2]:
                    for tag in self.xml.get(relation[1], ET.Element("empty")):
                        result[tag.get("name", "").upper()] = tag.get("val", "")
        return result


def q(name):
    prefix, local = name.split(":")
    return "{" + NS[prefix] + "}" + local


def find(element, path):
    return element.find(path, NS) if element is not None else None


def text(element):
    return "\n".join("".join(node.itertext()) for node in element.findall(".//a:t", NS))


def shapes(root):
    tree = find(root, "p:cSld/p:spTree")
    return list(tree)[2:] if tree is not None else []


def placeholder(shape):
    node = find(shape, ".//p:ph")
    return (node.get("type", "obj"), node.get("idx", "0")) if node is not None else None


def identity(shape):
    node = find(shape, ".//p:cNvPr")
    return (node.get("id", "?"), node.get("name", "")) if node is not None else ("?", "")


def inherited(shape, candidates, by_type=False):
    key = placeholder(shape)
    if key is None:
        return None
    matches = [item for item in candidates if placeholder(item) is not None and
               (placeholder(item)[0] == key[0] if by_type else placeholder(item)[1] == key[1])]
    return matches[0] if len(matches) == 1 else None


def color(container, theme, mapping, depth=0, ph_color=None):
    if container is None or depth > 8:
        return None
    node = next((child for child in container if child.tag in
                 {q("a:" + kind) for kind in ("srgbClr", "schemeClr", "sysClr")}), None)
    if node is None:
        return None
    opacity = 1.0
    if node.tag == q("a:schemeClr"):
        key = node.get("val", "")
        resolved = ph_color if key == "phClr" else color(find(theme, "a:themeElements/a:clrScheme/a:" + mapping.get(key, key)), theme, mapping, depth + 1)
        if resolved is None:
            return None
        channels, opacity = resolved
    else:
        channels = rgb(node.get("lastClr" if node.tag == q("a:sysClr") else "val", ""))
    for transform in node:
        kind, amount = transform.tag.rsplit("}", 1)[-1], int(transform.get("val", "0")) / 100000
        if kind == "alpha":
            opacity = amount
        elif kind in ("alphaMod", "alphaOff"):
            opacity = opacity * amount if kind == "alphaMod" else opacity + amount
        elif kind == "shade":
            channels = tuple(value * amount for value in channels)
        elif kind in ("lumMod", "lumOff"):
            hue, lightness, saturation = colorsys.rgb_to_hls(*channels)
            lightness = lightness * amount if kind == "lumMod" else lightness + amount
            channels = colorsys.hls_to_rgb(hue, max(0, min(1, lightness)), saturation)
        else:
            return None
    return channels, max(0, min(1, opacity))


def composite(paint, backing):
    if paint is None or (backing is None and paint[1] < 1):
        return None
    return tuple(channel * paint[1] + base * (1 - paint[1])
                 for channel, base in zip(paint[0], backing or (0, 0, 0)))


def geometry(chain):
    transform = next((node for shape in chain for node in
                      (find(shape, "p:spPr/a:xfrm"), find(shape, "p:xfrm")) if node is not None), None)
    if transform is None or any(transform.get(key, "0") not in ("0", "false") for key in ("rot", "flipH", "flipV")):
        return None
    offset, extent = find(transform, "a:off"), find(transform, "a:ext")
    if offset is None or extent is None:
        return None
    rectangle = tuple(int(value) for value in (offset.get("x"), offset.get("y"), extent.get("cx"), extent.get("cy")))
    if chain[0].tag == q("p:cxnSp") and min(rectangle[2:]) >= 0:
        line = find(chain[0], "p:spPr/a:ln")
        preset = find(chain[0], "p:spPr/a:prstGeom")
        if line is None or line.get("w") is None or preset is None or preset.get("prst") != "line":
            return None
        padding = max(int(line.get("w")), 1)
        if any(find(line, "a:" + end) is not None for end in ("headEnd", "tailEnd")):
            padding = max(padding * 10, *rectangle[2:])
        return rectangle[0] - padding, rectangle[1] - padding, rectangle[2] + padding * 2, rectangle[3] + padding * 2
    return rectangle if rectangle[2] > 0 and rectangle[3] > 0 else None


def shape_fill(chain, theme, mapping):
    for shape in chain:
        properties = find(shape, "p:spPr")
        if properties is not None:
            for child in properties:
                if child.tag == q("a:noFill"):
                    return "transparent"
                if child.tag == q("a:solidFill"):
                    return color(child, theme, mapping)
                if child.tag in (q("a:gradFill"), q("a:blipFill"), q("a:pattFill"), q("a:grpFill")):
                    return None
        if shape.tag != q("p:sp") or find(shape, "p:style/a:fillRef") is not None:
            return None
    return "transparent"


def backing_at(index, records, background, theme, mapping, area=None, include_current=True):
    area = geometry(records[index][1]) if area is None else area
    if area is None:
        return None
    left, top, width, height = area
    backing = background
    for _, chain, _ in records[:index + int(include_current)]:
        paint = shape_fill(chain, theme, mapping)
        if paint == "transparent":
            continue
        other = geometry(chain)
        if other is None:
            backing = None
            continue
        other_left, other_top, other_width, other_height = other
        intersects = left < other_left + other_width and other_left < left + width and top < other_top + other_height and other_top < top + height
        if not intersects:
            continue
        contains = other_left <= left and other_top <= top and other_left + other_width >= left + width and other_top + other_height >= top + height
        preset = find(chain[0], "p:spPr/a:prstGeom")
        rectangular = (preset is None or preset.get("prst") == "rect") and find(chain[0], "p:spPr/a:custGeom") is None
        backing = composite(paint, backing) if contains and rectangular else None
    return backing


def run_style(run, paragraph, chain, master, presentation, heading, theme, mapping):
    paragraph_properties = find(paragraph, "a:pPr")
    level = int(paragraph_properties.get("lvl", "0")) + 1 if paragraph_properties is not None else 1
    level_path = "a:lvl" + str(level) + "pPr/a:defRPr"
    sources = [find(run, "a:rPr"), find(paragraph, "a:pPr/a:defRPr")]
    table_cell = chain[0].tag == q("a:tc")
    for shape in chain:
        body_path = "a:txBody" if shape.tag == q("a:tc") else "p:txBody"
        sources.extend((find(shape, body_path + "/a:lstStyle/" + level_path),
                        find(shape, body_path + "/a:p/a:pPr/a:defRPr")))
    ph = placeholder(chain[0])
    style = "titleStyle" if heading else "bodyStyle" if ph and ph[0] in ("body", "obj") else "otherStyle"
    if not table_cell:
        sources.extend((find(master, "p:txStyles/p:" + style + "/" + level_path),
                        find(presentation, "p:defaultTextStyle/" + level_path)))
    sources = [source for source in sources if source is not None]
    size = next((int(source.get("sz")) / 100 for source in sources if source.get("sz") is not None), None)
    family = next((find(source, "a:latin").get("typeface") for source in sources if find(source, "a:latin") is not None), None)
    font_ref = next((find(shape, "p:style/a:fontRef") for shape in chain if find(shape, "p:style/a:fontRef") is not None), None)
    theme_kind = "majorFont" if heading else "minorFont"
    if font_ref is not None:
        theme_kind = "majorFont" if font_ref.get("idx") == "major" else "minorFont"
    theme_reference = family in ("+mj-lt", "+mn-lt")
    if theme_reference:
        theme_kind, family = ("majorFont" if family == "+mj-lt" else "minorFont"), None
    if family is None and (not table_cell or theme_reference):
        latin = find(theme, "a:themeElements/a:fontScheme/a:" + theme_kind + "/a:latin")
        family = latin.get("typeface") if latin is not None else None
    fill_types = {q("a:" + kind) for kind in ("solidFill", "noFill", "gradFill", "pattFill", "blipFill")}
    foreground = next((child for source in sources for child in source if child.tag in fill_types), font_ref)
    if foreground is None and not table_cell:
        foreground = find(theme, "a:themeElements/a:clrScheme/a:" + mapping.get("tx1", "dk1"))
    return family, size, foreground


def table_text_contexts(table, area, index, records, background, theme, mapping):
    columns = [int(column.get("w", "0")) for column in table.findall("a:tblGrid/a:gridCol", NS)]
    rows = table.findall("a:tr", NS)
    heights = [int(row.get("h", "0")) for row in rows]
    simple = (area is not None and columns and heights and min(columns + heights) > 0
              and sum(columns) == area[2] and sum(heights) == area[3]
              and all(len(row.findall("a:tc", NS)) == len(columns) for row in rows)
              and not any(cell.get(key, default) != default for row in rows for cell in row.findall("a:tc", NS)
                          for key, default in (("gridSpan", "1"), ("rowSpan", "1"), ("hMerge", "0"), ("vMerge", "0"))))
    properties = find(table, "a:tblPr")
    first_row_heading = properties is not None and properties.get("firstRow", "0") in ("1", "true")
    fill_tags = {q("a:" + kind) for kind in ("solidFill", "noFill", "gradFill", "blipFill", "pattFill", "grpFill")}
    contexts = []
    for row_index, row in enumerate(rows):
        for column_index, cell in enumerate(row.findall("a:tc", NS)):
            cell_area = (area[0] + sum(columns[:column_index]), area[1] + sum(heights[:row_index]),
                         columns[column_index], heights[row_index]) if simple else None
            backing = backing_at(index, records, background, theme, mapping, cell_area, False) if cell_area is not None else None
            table_fill = next((child for child in properties if child.tag in fill_tags), None) if properties is not None else None
            if table_fill is not None and table_fill.tag != q("a:noFill"):
                backing = composite(color(table_fill, theme, mapping), backing)
            cell_properties = find(cell, "a:tcPr")
            fill = next((child for child in cell_properties if child.tag in fill_tags), None) if cell_properties is not None else None
            if fill is None:
                backing = None
            elif fill.tag != q("a:noFill"):
                backing = composite(color(fill, theme, mapping), backing)
            body = find(cell, "a:txBody/a:bodyPr")
            if body is not None and (body.get("rot", "0") != "0" or body.get("vert", "horz") != "horz"):
                backing = None
            contexts.append((cell, [cell], first_row_heading and row_index == 0, backing))
    return contexts, bool(simple)


def inspect_slide(package, part, slide_id, presentation, report, data, template):
    slide = package.xml[part]
    layouts = package.targets(part, "slideLayout")
    if len(layouts) != 1:
        issue(report, "LAYOUT_MISSING", "Expected one actual slide-layout relationship", slide_id)
        return
    layout_part = layouts[0]
    masters = package.targets(layout_part, "slideMaster")
    if len(masters) != 1:
        issue(report, "MASTER_MISSING", "Expected one actual slide-master relationship", slide_id)
        return
    layout, master = package.xml[layout_part], package.xml[masters[0]]
    themes = package.targets(masters[0], "theme")
    theme = package.xml[themes[0]] if len(themes) == 1 else None
    if theme is None:
        issue(report, "THEME_MISSING", "Cannot resolve the master theme", slide_id)
    if layout_part not in package.targets(masters[0], "slideLayout"):
        issue(report, "LAYOUT_MASTER_LINK", "Master does not reference this layout", slide_id)
    presentation_part = package.targets("", "officeDocument")[0]
    if masters[0] not in package.targets(presentation_part, "slideMaster"):
        issue(report, "PRESENTATION_MASTER_LINK", "Presentation does not reference this master", slide_id)
    mapping = dict(find(master, "p:clrMap").attrib) if find(master, "p:clrMap") is not None else {}
    for root in (layout, slide):
        override = find(root, "p:clrMapOvr/a:overrideClrMapping")
        if override is not None:
            mapping.update(override.attrib)
    background = None
    for root in (slide, layout, master):
        background_node = find(root, "p:cSld/p:bg")
        if background_node is not None:
            background = composite(color(find(background_node, "p:bgPr/a:solidFill"), theme, mapping), None)
            break
    name_node = find(layout, "p:cSld")
    layout_name = name_node.get("name", "") if name_node is not None else ""
    tags = package.tags(part, slide)
    rich = any(tags.get(key, "").lower() == "brand-safe-rich" for key in ("BRI_MODE", "BRI_BUILD_MODE", "BRI_WORKFLOW"))
    if background is None:
        issue(report, "BACKGROUND_UNRESOLVED", "Background requires native/manual inspection", slide_id, manual=True)
    elif layout_name == data["presentation"]["layouts"]["content"] or (rich and tags.get("BRI_ROLE", "").lower() == "content"):
        if background != rgb("FFFFFF"):
            issue(report, "CONTENT_NOT_WHITE", "BRI rich content canvas must be White (FFFFFF)", slide_id)
    slide_shapes, layout_shapes, master_shapes = shapes(slide), shapes(layout), shapes(master)
    identifiers = [identity(shape)[0] for shape in slide_shapes]
    if len(set(identifiers)) != len(identifiers) or "?" in identifiers:
        issue(report, "SHAPE_ID_INVALID", "Missing/duplicate live shape identities", slide_id)
    records = []
    for root, entries, owner in ((master, master_shapes, masters[0]), (layout, layout_shapes, layout_part)):
        if slide.get("showMasterSp") == "0" or (root is master and layout.get("showMasterSp") == "0"):
            continue
        for shape in entries:
            ph = placeholder(shape)
            if ph is None:
                records.append((shape, [shape], owner))
            elif ph[0] in ("dt", "ftr", "sldNum") and not any(placeholder(item) == ph for item in slide_shapes + (layout_shapes if root is master else [])):
                hf = find(layout, "p:hf")
                if hf is None or hf.get(ph[0], "1") not in ("0", "false"):
                    records.append((shape, [shape], owner))
    for shape in slide_shapes:
        layout_shape = inherited(shape, layout_shapes)
        master_shape = inherited(layout_shape if layout_shape is not None else shape, master_shapes, True)
        records.append((shape, [item for item in (shape, layout_shape, master_shape) if item is not None], part))
    if layout_name in data["presentation"]["layouts"].values() and not any(identity(record[0])[1] == "bri.logo" for record in records):
        issue(report, "LOGO_MISSING", "Protected bri.logo layout artwork is missing", slide_id)
    titles = [shape for shape in slide_shapes if placeholder(shape) and placeholder(shape)[0] in ("title", "ctrTitle")]
    if len(titles) != 1 or (not template and not text(titles[0]).strip()):
        issue(report, "TITLE_MISSING", "Exactly one populated semantic title placeholder is required", slide_id)
    notes = package.targets(part, "notesSlide")
    note_bodies = [shape for shape in shapes(package.xml[notes[0]]) if placeholder(shape) and placeholder(shape)[0] == "body"] if len(notes) == 1 else []
    if len(notes) != 1 or not note_bodies or not any(text(shape).strip() for shape in note_bodies):
        issue(report, "NOTES_BODY_MISSING", "A related notes slide with populated body is required", slide_id)
    elif part not in package.targets(notes[0], "slide"):
        issue(report, "NOTES_SLIDE_LINK", "Notes do not link back to this slide", slide_id)
    sizes, run_count = set(), 0
    for index, (shape, chain, owner) in enumerate(records):
        shape_id, shape_name = identity(shape)
        nonvisual = find(shape, ".//p:cNvPr")
        if nonvisual is not None and nonvisual.get("hidden") in ("1", "true"):
            if text(shape).strip():
                issue(report, "HIDDEN_TEXT", "Hidden text needs native review; excluded from visible size count", slide_id, shape_id, True)
            continue
        role = next((identity(item)[1][4:] for item in chain if identity(item)[1].startswith("bri.")), "")
        shape_tags = package.tags(owner, shape)
        role = shape_tags.get("BRI_ROLE", role)
        table = find(shape, "a:graphic/a:graphicData/a:tbl") if shape.tag == q("p:graphicFrame") else None
        if shape.tag != q("p:sp") and table is None:
            issue(report, "COMPLEX_VISUAL", "Images/groups/charts/connectors need native visual and typography review", slide_id, shape_id, True)
            continue
        if table is None and shape_fill(chain, theme, mapping) is None:
            issue(report, "FILL_UNRESOLVED", "Effective fill requires manual inspection", slide_id, shape_id, True)
        if any(find(shape, path) is not None for path in (".//a:gradFill", ".//a:blipFill", ".//a:pattFill", ".//a:custGeom")):
            issue(report, "COMPLEX_SURFACE", "Non-flat/custom surfaces require visual review", slide_id, shape_id, True)
        ph = placeholder(shape)
        text_shape = shape
        if ph is not None and ph[0] in ("dt", "ftr", "sldNum"):
            footer_settings = next((find(root, "p:hf") for root in (slide, layout, master) if find(root, "p:hf") is not None), None)
            if footer_settings is not None and footer_settings.get(ph[0], "1") in ("0", "false"):
                continue
            text_shape = next((item for item in chain if text(item).strip()), shape)
        heading = ((ph is not None and ph[0] in ("title", "ctrTitle"))
               or shape_tags.get("BRI_TEXT_STYLE", "").lower() == "heading"
               or role in ("title", "action_title", "heading") or role.startswith("heading."))
        area = geometry(chain)
        body_properties = [find(item, "p:txBody/a:bodyPr") for item in chain]
        transformed = any(node is not None and (node.get("rot", "0") != "0" or node.get("vert", "horz") != "horz") for node in body_properties)
        if (text(text_shape).strip() or find(shape, "p:spPr/a:xfrm") is not None) and (area is None or transformed):
            issue(report, "TEXT_GEOMETRY_UNRESOLVED", "Missing/transformed text bounds require native review", slide_id, shape_id, True)
        if role.startswith("body.") and area is not None:
            bounds = data["presentation"]["body"]
            left, top, width, height = (value / 12700 for value in area)
            if left < bounds["x"] - 1 or top < bounds["y"] - 1 or left + width > bounds["x"] + bounds["w"] + 1 or top + height > bounds["y"] + bounds["h"] + 1:
                issue(report, "BODY_BOUNDS", "Tagged body geometry exceeds the token body region", slide_id, shape_id)
        backing = None if transformed else backing_at(index, records, background, theme, mapping)
        contexts = [(text_shape, chain, heading, backing)]
        if table is not None:
            contexts, simple = table_text_contexts(table, area, index, records, background, theme, mapping)
            if not simple:
                issue(report, "TABLE_GEOMETRY_UNRESOLVED", "Merged/transformed or incomplete table bounds require native review", slide_id, shape_id, True)
        for text_shape, text_chain, text_heading, text_backing in contexts:
            body_path = "a:txBody" if text_shape.tag == q("a:tc") else "p:txBody"
            for paragraph in text_shape.findall(body_path + "/a:p", NS):
                for run in paragraph:
                    if run.tag not in (q("a:r"), q("a:fld")) or not text(run).strip():
                        continue
                    run_count += 1
                    if any(ord(character) > 0x024F for character in text(run)):
                        issue(report, "SCRIPT_FONT_REVIEW", "Non-Latin/symbol font selection requires native review", slide_id, shape_id, True)
                    family, size, foreground_node = run_style(run, paragraph, text_chain, master, presentation, text_heading, theme, mapping)
                    expected_font = data["fonts"]["heading" if text_heading else "body"]
                    if family != expected_font:
                        issue(report, "FONT_NAME", "Expected " + expected_font + "; effective font is " + str(family), slide_id, shape_id, family is None)
                    if size is None:
                        issue(report, "FONT_SIZE_UNRESOLVED", "Effective point size is unknown", slide_id, shape_id, True)
                    else:
                        sizes.add(size)
                        if size not in data["presentation"]["font_ladder"]:
                            issue(report, "FONT_LADDER", "Effective size " + str(size) + " is outside the ladder", slide_id, shape_id)
                    paint = color(foreground_node, theme, mapping)
                    effective = composite(paint, text_backing)
                    if effective is None or text_backing is None:
                        issue(report, "CONTRAST_UNRESOLVED", "Text/local backing contrast requires manual inspection", slide_id, shape_id, True)
                    elif contrast_ratio(effective, text_backing) < data["presentation"]["text_contrast_min"]:
                        issue(report, "TEXT_CONTRAST", "Text contrast is %.2f:1; minimum is 4.5:1" % contrast_ratio(effective, text_backing), slide_id, shape_id)
                    prompt = text(run).strip().lower()
                    if not template and (prompt in {"judul", "tanggal", "klasifikasi", "konteks presentasi"} or any(marker in prompt for marker in ("click to edit", "click to add", "lorem ipsum", "[insert", "klik untuk"))):
                        issue(report, "PLACEHOLDER_PROMPT", "Unreplaced placeholder prompt", slide_id, shape_id)
    if len(sizes) > data["presentation"]["max_sizes_per_slide"]:
        issue(report, "FONT_SIZE_CAP", "Visible sizes including inherited furniture exceed three: " + str(sorted(sizes)), slide_id)
    report["slides"].append({"id": slide_id, "part": part, "layout": layout_name, "layout_part": layout_part, "notes_part": notes[0] if len(notes) == 1 else None, "title": text(titles[0]) if titles else "", "sizes": sorted(sizes), "runs_checked": run_count})


def canonical_tag_payload(node):
    content = node.text if node.text and node.text.strip() else None
    tail = node.tail if node.tail and node.tail.strip() else None
    return (node.tag, tuple(sorted(node.attrib.items())), content, tail,
            tuple(canonical_tag_payload(child) for child in node))


def canonical(node, package, part, allowed=(), character_style=False, skip_shapes=False, parent=None):
    local = node.tag.rsplit("}", 1)[-1]
    if local in ("creationId", "modId"):
        return None
    character_style = character_style or local in ("rPr", "defRPr", "endParaRPr")
    transform = ((node.tag == q("a:xfrm") and parent in (q("p:spPr"), q("p:grpSpPr")))
                 or (node.tag == q("p:xfrm") and parent == q("p:graphicFrame")))
    fill = node.tag in {q("a:" + kind) for kind in ("solidFill", "noFill", "gradFill", "blipFill", "pattFill", "grpFill")}
    text_fill = parent in {q("a:" + kind) for kind in ("rPr", "defRPr", "endParaRPr")}
    if ((transform and "geometry" in allowed) or (fill and text_fill and "text_color" in allowed)
            or (fill and parent == q("p:spPr") and "fill" in allowed)):
        return None
    attributes = []
    for key, value in sorted(node.attrib.items()):
        if character_style and (key in ("dirty", "smtClean") or (key == "sz" and "font_size" in allowed) or (key == "typeface" and "font_name" in allowed)):
            continue
        if key.startswith("{" + NS["r"] + "}"):
            value = package.rels.get(part, {}).get(value, value)
            if isinstance(value, tuple) and value[0] == "tags" and not value[2]:
                tag_list = package.xml.get(value[1])
                if tag_list is not None and tag_list.tag == q("p:tagLst"):
                    value = (value[0], canonical_tag_payload(tag_list), value[2])
        attributes.append((key, value))
    content = None if node.tag == q("a:t") and "text" in allowed else node.text
    if node.tag != q("a:t") and content is not None and not content.strip():
        content = None
    elements = list(node)[:2] if skip_shapes and node.tag == q("p:spTree") else node
    children = [canonical(child, package, part, allowed, character_style, skip_shapes, node.tag) for child in elements]
    return node.tag, attributes, content, [child for child in children if child is not None]


def permissions(changes):
    if changes is None:
        return {}
    if isinstance(changes, (str, Path)):
        if Path(changes).stat().st_size > 1 << 20:
            raise ValueError("Changes JSON size limit exceeded")
        changes = json.loads(Path(changes).read_text(encoding="utf-8-sig"))
    mode, delete_ids = None, []
    if isinstance(changes, dict):
        changes = {key.replace("_", "").lower(): value for key, value in changes.items()}
        mode = changes.get("mode")
        if mode not in (None, "strict-faithful", "repair"):
            raise ValueError("Changes mode must be strict-faithful or repair")
        delete_ids = changes.get("allowdeleteshapeids", [])
        if not isinstance(delete_ids, list) or any(not isinstance(value, str) or len(value.split(":")) != 2
                                                 or not all(piece.isdecimal() for piece in value.split(":")) for value in delete_ids):
            raise ValueError("allow_delete_shape_ids must contain exact slideID:shapeID strings")
        if not {"edits", "changes", "repairs"} & changes.keys():
            raise ValueError("Changes object needs edits, changes or repairs")
        edits, repairs = changes.get("edits", changes.get("changes", [])), changes.get("repairs", [])
        if not isinstance(edits, list) or not isinstance(repairs, list):
            raise ValueError("Changes entries must be lists")
        changes = edits + repairs
    if not isinstance(changes, list):
        raise ValueError("Changes must contain an edits/changes list")
    allowed = {}
    for item in changes:
        if not isinstance(item, dict):
            raise ValueError("Each change must be an object")
        entry = {key.replace("_", "").lower(): value for key, value in item.items()}
        operation = entry.get("operation")
        operations = {"set_text_color": "text_color", "set_geometry": "geometry", "set_fill": "fill", "delete_shape": "delete_shape"}
        kind = entry.get("kind", entry.get("type", entry.get("action")))
        kind = kind.lower() if isinstance(kind, str) else kind
        if operation is not None:
            if operation not in operations or (kind is not None and kind != operations[operation]):
                raise ValueError("Unsupported or conflicting repair operation")
            kind = operations[operation]
            if kind in ("text_color", "fill"):
                value = entry.get("color")
                if not isinstance(value, str) or len(value) != 6:
                    raise ValueError("Repair color must be a six-digit RGB string")
                rgb(value)
            elif kind == "geometry":
                values = [entry.get(key) for key in ("x", "y", "w", "h")]
                if (any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) for value in values)
                        or values[2] <= 0 or values[3] <= 0):
                    raise ValueError("Repair geometry requires finite x/y/w/h points and positive w/h")
        replacement = "find" in entry or "replace" in entry
        if replacement:
            kind = kind or "text"
            if kind != "text" or not isinstance(entry.get("find"), str) or not entry["find"] or not isinstance(entry.get("replace"), str):
                raise ValueError("Text edits require a nonempty find string and a replace string")
        if mode == "strict-faithful" and (kind != "text" or not replacement):
            raise ValueError("Strict-faithful edits authorize only exact find/replace text changes")
        if kind not in {"text", "font_name", "font_size", "text_color", "geometry", "fill", "delete_shape"} or not entry.get("slideid") or not entry.get("shapeid"):
            raise ValueError("Each change needs slide_id, shape_id and a supported kind")
        selector = str(entry["slideid"]), str(entry["shapeid"])
        if not all(value.isdecimal() and int(value) > 0 for value in selector):
            raise ValueError("Change selectors must be positive slide/shape IDs")
        if kind == "delete_shape" and ":".join(selector) not in delete_ids:
            raise ValueError("Deletion requires an exact allow_delete_shape_ids entry")
        permission = allowed.setdefault(selector, {"kinds": set(), "replacements": []})
        permission["kinds"].add(kind)
        if replacement:
            permission["replacements"].append((entry["find"], entry["replace"]))
    return allowed


def expected_text(shape, replacements):
    expected = copy.deepcopy(shape)
    for needle, replacement in replacements:
        candidates = []
        for paragraph in expected.findall("p:txBody/a:p", NS):
            for run in paragraph:
                node = find(run, "a:t") if run.tag in (q("a:r"), q("a:fld")) else None
                if node is not None and needle in (node.text or ""):
                    if node.text.find(needle) != node.text.rfind(needle):
                        raise ValueError("Find text is not unique within its original run")
                    candidates.append(node)
        if len(candidates) != 1:
            raise ValueError("Find text must occur exactly once in one existing shape run")
        candidates[0].text = candidates[0].text.replace(needle, replacement, 1)
    return expected


def shape_protection(package, part, shape):
    protected, artwork = False, False
    protected_roles = {"title", "action_title", "closing_message", "subtitle", "date", "classification", "slide_number", "footer", "source_note"}
    for item in shape.iter():
        if item.tag not in {q("p:" + kind) for kind in ("sp", "pic", "graphicFrame", "grpSp", "cxnSp")}:
            continue
        ph = placeholder(item)
        labels = (identity(item)[1], package.tags(part, item).get("BRI_ROLE", ""))
        roles = [label.lower().removeprefix("bri.") for label in labels]
        artwork = artwork or item.tag == q("p:pic") or any(
            role in ("logo", "artwork") or role.startswith(("logo.", "artwork.")) for role in roles)
        protected = protected or (ph is not None and ph[0] in ("title", "ctrTitle", "subTitle", "dt", "ftr", "sldNum")) or any(
            role in protected_roles or role.startswith("source_note.") for role in roles)
    return protected or artwork, artwork


def preservation(current, report, baseline, changes, template):
    try:
        original = Package(baseline)
    except INPUT_ERRORS as error:
        issue(report, "BASELINE_INVALID", str(error))
        return
    before = validate_deck(baseline, template=template)
    original.relationships(before)
    try:
        allowed = permissions(changes)
    except INPUT_ERRORS as error:
        issue(report, "CHANGES_INVALID", str(error))
        return
    previous = {slide["id"]: slide for slide in before["slides"]}
    present = {slide["id"]: slide for slide in report["slides"]}
    initial_errors = len(report["errors"])
    initial_manual = len(report["manual_review"])
    if [slide["id"] for slide in before["slides"]] != [slide["id"] for slide in report["slides"]]:
        issue(report, "PRESERVE_SLIDE_IDS", "Slide identities/order changed")
    if not previous or any(item["code"].startswith(("PACKAGE", "RELATIONSHIP", "LAYOUT_", "MASTER_", "SLIDE_ID", "SHAPE_ID")) for item in before["errors"]):
        issue(report, "BASELINE_UNUSABLE", "Baseline structure cannot support preservation claims")
    matched, deleted_tag_references = set(), Counter()
    for slide_id in previous.keys() & present.keys():
        old_slide, new_slide = previous[slide_id], present[slide_id]
        old_part, new_part = old_slide["part"], new_slide["part"]
        old_shapes = {identity(shape)[0]: shape for shape in shapes(original.xml[old_part])}
        new_shapes = {identity(shape)[0]: shape for shape in shapes(current.xml[new_part])}
        deleted = set()
        for shape_id, old_shape in old_shapes.items():
            permission = allowed.get((slide_id, shape_id), {"kinds": set(), "replacements": []})
            edits = permission["kinds"].copy()
            matched.add((slide_id, shape_id))
            protected, artwork = shape_protection(original, old_part, old_shape)
            if "delete_shape" in edits:
                if protected:
                    issue(report, "CHANGE_PROTECTED_SHAPE", "Original protected placeholders, source notes and artwork cannot be deleted", slide_id, shape_id)
                else:
                    deleted.add(shape_id)
                    if shape_id not in new_shapes:
                        for reference in old_shape.findall(".//p:tags", NS):
                            identifier = reference.get(q("r:id"))
                            relation = original.rels.get(old_part, {}).get(identifier)
                            if relation and relation[0] == "tags" and not relation[2]:
                                deleted_tag_references[old_part, identifier] += 1
                    continue
            if shape_id not in new_shapes:
                continue
            expected = old_shape
            if artwork:
                if edits:
                    issue(report, "CHANGE_PROTECTED_SHAPE", "Original logo/artwork cannot be changed by a property allowance", slide_id, shape_id)
                edits = set()
            elif permission["replacements"]:
                edits.discard("text")
                try:
                    expected = expected_text(expected, permission["replacements"])
                except ValueError as error:
                    issue(report, "CHANGE_TEXT_CONFLICT", str(error), slide_id, shape_id)
            if canonical(expected, original, old_part, edits) != canonical(new_shapes[shape_id], current, new_part, edits):
                issue(report, "PRESERVE_SHAPE", "Unapproved text/geometry/color/run-format or relationship change", slide_id, shape_id)
        if [shape_id for shape_id in old_shapes if shape_id not in deleted] != list(new_shapes):
            issue(report, "PRESERVE_SHAPES", "Unapproved shape IDs/order changed; only authorized deletions may be omitted", slide_id)
        if canonical(original.xml[old_part], original, old_part, skip_shapes=True) != canonical(current.xml[new_part], current, new_part, skip_shapes=True):
            issue(report, "PRESERVE_SLIDE_STYLE", "Unapproved slide attributes/timing/transition/background/metadata change", slide_id)
        old_notes, new_notes = old_slide["notes_part"], new_slide["notes_part"]
        if (old_notes is None or new_notes is None
                or canonical(original.xml[old_notes], original, old_notes) != canonical(current.xml[new_notes], current, new_notes)):
            issue(report, "PRESERVE_NOTES", "Notes text, formatting, structure or relationships changed", slide_id)
        if old_slide["layout_part"] != new_slide["layout_part"]:
            issue(report, "PRESERVE_LAYOUT_MAPPING", "Layout part was remapped; inspect native identity", slide_id, manual=True)
    if set(allowed) - matched:
        issue(report, "CHANGE_SELECTOR_MISSING", "Change allowlist references unmatched slide/shape IDs")
    for prefix in ("ppt/media/", "ppt/charts/", "ppt/embeddings/"):
        old_hashes = Counter(hashlib.sha256(payload).hexdigest() for name, payload in original.data.items() if name.startswith(prefix) and not name.endswith(".rels"))
        new_hashes = Counter(hashlib.sha256(payload).hexdigest() for name, payload in current.data.items() if name.startswith(prefix) and not name.endswith(".rels"))
        if old_hashes != new_hashes:
            issue(report, "PRESERVE_PAYLOAD", "Payload count/content hashes changed under " + prefix)
    for package in (original, current):
        if not package.targets("", "officeDocument"):
            raise ValueError("Baseline/current presentation missing")
    original_references = Counter((part, value) for part, root in original.xml.items()
                                  for node in root.iter() for key, value in node.attrib.items()
                                  if key.startswith("{" + NS["r"] + "}"))
    removed_tag_parts, retained_tag_parts = set(), set()
    for part, relations in original.rels.items():
        for identifier, (kind, target, external) in relations.items():
            if kind == "tags" and not external:
                selector = part, identifier
                if deleted_tag_references[selector] and deleted_tag_references[selector] == original_references[selector]:
                    removed_tag_parts.add(target)
                else:
                    retained_tag_parts.add(target)
    removable_tags = Counter(canonical_tag_payload(original.xml[part])
                             for part in removed_tag_parts - retained_tag_parts
                             if part in original.xml and original.xml[part].tag == q("p:tagLst"))
    def design_snapshot(package):
        result, tag_payloads = {}, Counter()
        for part, root in package.xml.items():
            if root.tag == q("p:tagLst"):
                tag_payloads[canonical_tag_payload(root)] += 1
            elif root.tag in (q("p:sldLayout"), q("p:sldMaster"), q("p:notesMaster"), q("a:theme"), q("a:tblStyleLst")) or (part.startswith("ppt/charts/") and not part.endswith(".rels")):
                result[part] = canonical(root, package, part)
            elif root.tag == q("p:presentation"):
                result[part] = [canonical(node, package, part) for node in root.iter() if node.tag.rsplit("}", 1)[-1] in ("sectionLst", "sldSz", "defaultTextStyle")]
        return result, tag_payloads
    old_design, old_tags = design_snapshot(original)
    new_design, new_tags = design_snapshot(current)
    if old_design != new_design or new_tags - old_tags or (old_tags - new_tags) - removable_tags:
        issue(report, "PRESERVE_DESIGN", "Master/layout/theme, dimensions, sections or tag payload counts/content changed; review possible Office normalization")
    status = "fail" if len(report["errors"]) > initial_errors else "manual_review" if len(report["manual_review"]) > initial_manual else "pass"
    report["checks"]["preservation"] = {"status": status, "scope": "Shape XML (property allowlist, exact declared text replacements, protected deletion checks), notes XML, media/chart/embedding payload hashes, slide IDs/order, design XML, sections and timing. Not exact ZIP bytes or rendered fidelity."}


def issue(report, code, message, slide=None, shape=None, manual=False):
    entry = {"code": code, "slide": slide, "shape": shape, "message": message}
    bucket = report["manual_review" if manual else "errors"]
    if entry not in bucket:
        bucket.append(entry)


def validate_deck(deck, *, baseline=None, changes=None, template=False):
    report = {"status": "pass", "errors": [], "manual_review": [], "slides": [], "checks": {}}
    try:
        package = Package(deck)
        report["checks"]["package"] = {"status": "pass", "parts": len(package.data)}
        package.relationships(report)
        presentations = package.targets("", "officeDocument")
        if len(presentations) != 1:
            raise ValueError("Expected one root officeDocument relationship")
        presentation = package.xml[presentations[0]]
        data = tokens()
        slide_ids = presentation.findall("p:sldIdLst/p:sldId", NS)
        if not slide_ids:
            issue(report, "SLIDES_MISSING", "No presentation slide IDs")
        seen = set()
        for node in slide_ids:
            slide_id = node.get("id")
            relation = package.rels.get(presentations[0], {}).get(node.get(q("r:id")))
            if slide_id in seen or not relation or relation[0] != "slide" or relation[2] or relation[1] not in package.xml:
                issue(report, "SLIDE_ID_INVALID", "Duplicate/unresolved slide identity", slide_id)
                continue
            seen.add(slide_id)
            inspect_slide(package, relation[1], slide_id, presentation, report, data, template)
        titles = [slide["title"].strip().casefold() for slide in report["slides"] if slide["title"].strip()]
        if not template and len(titles) != len(set(titles)):
            issue(report, "TITLE_DUPLICATE", "Slides must have distinct semantic titles")
        if template:
            layouts = [find(root, "p:cSld").get("name", "") for root in package.xml.values() if root.tag == q("p:sldLayout") and find(root, "p:cSld") is not None]
            if sorted(layouts) != sorted(data["presentation"]["layouts"].values()) or len(slide_ids) != 4:
                issue(report, "TEMPLATE_CONTRACT", "Starter requires exactly four named layouts and four sample slides")
            if sorted(slide["layout"] for slide in report["slides"]) != sorted(data["presentation"]["layouts"].values()):
                issue(report, "TEMPLATE_SAMPLES", "Each starter layout requires one sample slide")
            for root in package.xml.values():
                if root.tag != q("p:sldLayout"):
                    continue
                slots = {placeholder(shape)[0] for shape in shapes(root) if placeholder(shape)}
                layout_name = find(root, "p:cSld").get("name", "")
                required = {"dt", "ftr", "sldNum"}
                if layout_name != data["presentation"]["layouts"]["content"]:
                    required.add("subTitle")
                if not required <= slots or not slots & {"title", "ctrTitle"} or not any(identity(shape)[1] == "bri.logo" for shape in shapes(root)):
                    issue(report, "TEMPLATE_PLACEHOLDERS", "Missing protected semantic slots/logo in " + layout_name)
            for part in package.targets(presentations[0], "slideMaster"):
                for theme_part in package.targets(part, "theme"):
                    for kind, font in (("majorFont", "heading"), ("minorFont", "body")):
                        latin = find(package.xml[theme_part], "a:themeElements/a:fontScheme/a:" + kind + "/a:latin")
                        if latin is None or latin.get("typeface") != data["fonts"][font]:
                            issue(report, "TEMPLATE_THEME_FONT", "Starter theme must define Inter SemiBold and Inter")
        report["checks"]["limits"] = "Static OOXML only; no font installation/rendering, text fit, reading order, nontext contrast, accessibility conformance or aesthetic approval. Complex visuals require manual review."
        if baseline is not None:
            preservation(package, report, baseline, changes, template)
        elif changes is not None:
            issue(report, "BASELINE_REQUIRED", "--changes requires --baseline")
    except INPUT_ERRORS as error:
        issue(report, "PACKAGE_INVALID", str(error))
    report["status"] = "fail" if report["errors"] else "manual_review" if report["manual_review"] else "pass"
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deck", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--changes", type=Path)
    parser.add_argument("--template", action="store_true")
    options = parser.parse_args(argv)
    report = validate_deck(options.deck, baseline=options.baseline, changes=options.changes, template=options.template)
    if options.output is not None:
        try:
            protected = [path.resolve() for path in (options.deck, options.baseline, options.changes) if path is not None]
            if options.output.suffix.lower() != ".json" or options.output.resolve() in protected or options.output.is_symlink():
                raise ValueError("QA output must be a new JSON file, never an input or symlink")
            with options.output.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2, ensure_ascii=True)
                stream.write("\n")
        except (OSError, ValueError) as error:
            issue(report, "OUTPUT_REFUSED", str(error))
            report["status"] = "fail"
    print(json.dumps(report, indent=2, ensure_ascii=True))
    return 1 if report["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
