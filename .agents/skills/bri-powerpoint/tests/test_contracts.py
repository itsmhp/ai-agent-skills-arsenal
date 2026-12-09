"""Synthetic contract checks; no private presentation data or PowerPoint automation."""

import hashlib
import importlib.util
import contextlib
import io
import json
import copy
import posixpath
import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_brand", ROOT / "scripts/validate-brand.py")
assert SPEC is not None and SPEC.loader is not None
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.folder = Path(self.directory.name)

    def archive(self, entries, name="fixture.pptx"):
        path = self.folder / name
        with ZipFile(path, "w", ZIP_DEFLATED) as archive:
            for part, payload in entries.items():
                archive.writestr(part, payload)
        return path

    def test_contrast_brand_orange_fails_blue_passes(self):
        self.assertLess(validator.contrast_ratio("F37021", "FFFFFF"), 4.5)
        self.assertGreaterEqual(validator.contrast_ratio("00529C", "FFFFFF"), 4.5)

    def test_token_invariants(self):
        data = validator.tokens()
        self.assertEqual(data["fonts"], {"heading": "Inter SemiBold", "body": "Inter"})
        self.assertEqual(data["light"]["background"], "FFFFFF")
        self.assertEqual(data["presentation"]["font_ladder"], [66, 40, 32, 24, 20, 16, 14, 12, 10, 8])
        self.assertEqual(len(set(data["presentation"]["layouts"].values())), 4)
        self.assertEqual(data["presentation"]["max_sizes_per_slide"], 3)

    def test_rejects_dtd_utf8_and_utf16(self):
        document = '<!DOCTYPE root [<!ENTITY secret SYSTEM "file:///private">]><root>&secret;</root>'
        for encoding in ("utf-8", "utf-16"):
            with self.subTest(encoding=encoding), self.assertRaises(ValueError):
                validator.parse_xml(document.encode(encoding))

    def test_rejects_zip_traversal(self):
        path = self.archive({"../escape.xml": "<root/>"})
        self.assertEqual(validator.validate_deck(path)["status"], "fail")
        self.assertFalse((self.folder.parent / "escape.xml").exists())

    def test_rejects_zip_bomb(self):
        path = self.archive({"oversized.xml": " " * (2 << 20)})
        self.assertEqual(validator.validate_deck(path)["status"], "fail")

    def test_validation_never_changes_input(self):
        path = self.archive({"test.xml": "<root/>"})
        before = hashlib.sha256(path.read_bytes()).hexdigest()
        validator.validate_deck(path)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def fixture(self, *, font="Inter", foreground="00529C", title=True, extra=""):
        namespaces = 'xmlns:p="' + validator.NS["p"] + '" xmlns:a="' + validator.NS["a"] + '" xmlns:r="' + validator.NS["r"] + '"'
        def root(kind, body):
            return '<p:' + kind + ' ' + namespaces + '>' + body + '</p:' + kind + '>'
        def shape(identifier, name, content, size, family, ph=""):
            return ('<p:sp><p:nvSpPr><p:cNvPr id="' + str(identifier) + '" name="' + name + '"/>'
                    '<p:cNvSpPr/><p:nvPr>' + ph + '</p:nvPr></p:nvSpPr><p:spPr><a:xfrm>'
                    '<a:off x="609600" y="' + ('685800' if name == 'bri.title' else '2159000') + '"/><a:ext cx="6000000" cy="600000"/></a:xfrm>'
                    '<a:noFill/></p:spPr><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr sz="' + str(size * 100) + '">'
                    '<a:solidFill><a:srgbClr val="' + foreground + '"/></a:solidFill><a:latin typeface="' + family + '"/>'
                    '</a:rPr><a:t>' + content + '</a:t></a:r></a:p></p:txBody></p:sp>')
        def tree(content, name=""):
            return '<p:cSld name="' + name + '"><p:spTree><p:nvGrpSpPr/><p:grpSpPr/>' + content + '</p:spTree></p:cSld>'
        def rels(*relations):
            return ('<Relationships xmlns="' + validator.NS["rel"] + '">' + ''.join(
                '<Relationship Id="' + identifier + '" Type="' + validator.NS["r"] + '/' + kind + '" Target="' + target + '"/>'
                for identifier, kind, target in relations) + '</Relationships>')
        content = shape(2, "bri.title", "A synthetic title", 40, "Inter SemiBold", '<p:ph type="title"/>') if title else ""
        content += shape(3, "bri.body.text", "Synthetic body", 20, font) + extra
        layout = tree("", "Synthetic_Light").replace('<p:spTree>', '<p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></p:bgPr></p:bg><p:spTree>')
        return {
            "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>',
            "_rels/.rels": rels(("root", "officeDocument", "ppt/presentation.xml")),
            "ppt/presentation.xml": root("presentation", '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="master"/></p:sldMasterIdLst><p:sldIdLst><p:sldId id="256" r:id="slide"/></p:sldIdLst>'),
            "ppt/_rels/presentation.xml.rels": rels(("slide", "slide", "slides/slide1.xml"), ("master", "slideMaster", "slideMasters/slideMaster1.xml")),
            "ppt/slides/slide1.xml": root("sld", tree(content)),
            "ppt/slides/_rels/slide1.xml.rels": rels(("layout", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("notes", "notesSlide", "../notesSlides/notesSlide1.xml")),
            "ppt/slideLayouts/slideLayout1.xml": root("sldLayout", layout),
            "ppt/slideLayouts/_rels/slideLayout1.xml.rels": rels(("master", "slideMaster", "../slideMasters/slideMaster1.xml")),
            "ppt/slideMasters/slideMaster1.xml": root("sldMaster", tree("")),
            "ppt/slideMasters/_rels/slideMaster1.xml.rels": rels(("layout", "slideLayout", "../slideLayouts/slideLayout1.xml"), ("theme", "theme", "../theme/theme1.xml")),
            "ppt/theme/theme1.xml": '<a:theme ' + namespaces + '><a:themeElements><a:fontScheme><a:majorFont><a:latin typeface="Inter SemiBold"/></a:majorFont><a:minorFont><a:latin typeface="Inter"/></a:minorFont></a:fontScheme></a:themeElements></a:theme>',
            "ppt/notesSlides/notesSlide1.xml": root("notes", tree(shape(2, "Notes", "Synthetic speaker notes", 11, "Calibri", '<p:ph type="body"/>'))),
            "ppt/notesSlides/_rels/notesSlide1.xml.rels": rels(("slide", "slide", "../slides/slide1.xml")),
        }

    def test_minimal_live_slide_passes_ignoring_notes_font(self):
        result = validator.validate_deck(self.archive(self.fixture()))
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["slides"][0]["sizes"], [20, 40])

    def test_font_contrast_and_missing_title_regressions(self):
        for options, code in (({"font": "Calibri"}, "FONT_NAME"), ({"foreground": "F37021"}, "TEXT_CONTRAST"), ({"title": False}, "TITLE_MISSING")):
            with self.subTest(options=options):
                result = validator.validate_deck(self.archive(self.fixture(**options)))
                self.assertIn(code, {item["code"] for item in result["errors"]}, result)

    def test_broken_actual_relationship_fails(self):
        entries = self.fixture()
        del entries["ppt/slideLayouts/slideLayout1.xml"]
        result = validator.validate_deck(self.archive(entries))
        self.assertIn("RELATIONSHIP_MISSING", {item["code"] for item in result["errors"]})

    def change_xml(self, entries, part, operation):
        root = ET.fromstring(entries[part])
        operation(root)
        entries[part] = ET.tostring(root, encoding="utf-8")

    def shape_tags(self, entries, tags, shape_id=3, part="ppt/slides/slide1.xml"):
        identifier = "shapeTags" + str(shape_id)
        tag_part = "ppt/tags/" + part.replace("/", "_") + "_" + str(shape_id) + ".xml"
        def attach(root):
            shape = next(item for item in validator.shapes(root) if validator.identity(item)[0] == str(shape_id))
            custom = ET.SubElement(shape.find("*/p:nvPr", validator.NS), validator.q("p:custDataLst"))
            ET.SubElement(custom, validator.q("p:tags"), {validator.q("r:id"): identifier})
        self.change_xml(entries, part, attach)
        folder, filename = part.rsplit("/", 1)
        self.change_xml(entries, folder + "/_rels/" + filename + ".rels", lambda root: ET.SubElement(
            root, validator.q("rel:Relationship"), {"Id": identifier, "Target": "/" + tag_part, "Type": validator.NS["r"] + "/tags"}))
        tag_list = ET.Element(validator.q("p:tagLst"))
        for name, value in tags.items():
            ET.SubElement(tag_list, validator.q("p:tag"), {"name": name, "val": value})
        entries[tag_part] = ET.tostring(tag_list)

    def test_tagged_heading_requires_brand_heading_font(self):
        for family in ("Inter SemiBold", "Inter", "Calibri"):
            with self.subTest(family=family):
                entries = self.fixture(font=family)
                self.shape_tags(entries, {"BRI_ROLE": "body.step_title.1", "BRI_TEXT_STYLE": "heading"})
                result = validator.validate_deck(self.archive(entries))
                if family == "Inter SemiBold":
                    self.assertEqual(result["status"], "pass", result)
                else:
                    self.assertIn("FONT_NAME", {item["code"] for item in result["errors"]}, result)

    def test_body_semibold_requires_heading_tag(self):
        for style in (None, "body"):
            with self.subTest(style=style):
                entries = self.fixture(font="Inter SemiBold")
                tags = {"BRI_ROLE": "body.step_title.1"}
                if style is not None:
                    tags["BRI_TEXT_STYLE"] = style
                self.shape_tags(entries, tags)
                result = validator.validate_deck(self.archive(entries))
                self.assertIn("FONT_NAME", {item["code"] for item in result["errors"]}, result)

    def test_inherited_heading_tags_use_owner_relationships(self):
        entries = self.fixture()
        heading = copy.deepcopy(validator.shapes(ET.fromstring(entries["ppt/slides/slide1.xml"]))[1])
        heading.find(".//a:latin", validator.NS).set("typeface", "Inter SemiBold")
        part = "ppt/slideLayouts/slideLayout1.xml"
        self.change_xml(entries, part, lambda root: root.find("p:cSld/p:spTree", validator.NS).append(heading))
        self.shape_tags(entries, {"BRI_TEXT_STYLE": "heading"}, part=part)
        self.shape_tags(entries, {"BRI_TEXT_STYLE": "body"})
        result = validator.validate_deck(self.archive(entries))
        self.assertEqual(result["status"], "pass", result)

    def test_baseline_authorizes_text_only(self):
        entries = self.fixture()
        before = self.archive(entries, "before.pptx")
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[1], "text", "Updated synthetic body"))
        after = self.archive(entries, "after.pptx")
        denied = validator.validate_deck(after, baseline=before)
        self.assertIn("PRESERVE_SHAPE", {item["code"] for item in denied["errors"]})
        changes = {"edits": [{"slide_id": 256, "shape_id": 3, "kind": "text"}]}
        allowed = validator.validate_deck(after, baseline=before, changes=changes)
        self.assertEqual(allowed["status"], "pass", allowed)
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.findall(".//a:xfrm/a:ext", validator.NS)[1].set("cx", "6000100"))
        altered = self.archive(entries, "altered.pptx")
        checked = validator.validate_deck(altered, baseline=before, changes=changes)
        self.assertIn("PRESERVE_SHAPE", {item["code"] for item in checked["errors"]})

    def table(self, entries, sizes=(16, 16), fill="FFFFFF", foreground="00529C", header=True):
        slide = ET.fromstring(entries["ppt/slides/slide1.xml"])
        body = validator.shapes(slide)[1]
        frame = ET.Element(validator.q("p:graphicFrame"))
        nonvisual = ET.SubElement(frame, validator.q("p:nvGraphicFramePr"))
        ET.SubElement(nonvisual, validator.q("p:cNvPr"), {"id": "30", "name": "bri.body.table"})
        ET.SubElement(nonvisual, validator.q("p:cNvGraphicFramePr"))
        ET.SubElement(nonvisual, validator.q("p:nvPr"))
        transform = ET.SubElement(frame, validator.q("p:xfrm"))
        ET.SubElement(transform, validator.q("a:off"), {"x": "609600", "y": "3000000"})
        ET.SubElement(transform, validator.q("a:ext"), {"cx": "6000000", "cy": str(400000 * len(sizes))})
        graphic = ET.SubElement(frame, validator.q("a:graphic"))
        data = ET.SubElement(graphic, validator.q("a:graphicData"), {"uri": validator.NS["a"] + "/table"})
        table = ET.SubElement(data, validator.q("a:tbl"))
        ET.SubElement(table, validator.q("a:tblPr"), {"firstRow": "1" if header else "0"})
        grid = ET.SubElement(table, validator.q("a:tblGrid"))
        ET.SubElement(grid, validator.q("a:gridCol"), {"w": "6000000"})
        for row_index, size in enumerate(sizes):
            row = ET.SubElement(table, validator.q("a:tr"), {"h": "400000"})
            cell = ET.SubElement(row, validator.q("a:tc"))
            text_body = copy.deepcopy(body.find("p:txBody", validator.NS))
            text_body.tag = validator.q("a:txBody")
            text_body.find(".//a:rPr", validator.NS).set("sz", str(size * 100))
            text_body.find(".//a:latin", validator.NS).set("typeface", "Inter SemiBold" if header and row_index == 0 else "Inter")
            text_body.find(".//a:srgbClr", validator.NS).set("val", foreground)
            cell.append(text_body)
            properties = ET.SubElement(cell, validator.q("a:tcPr"))
            if fill is None:
                ET.SubElement(properties, validator.q("a:noFill"))
            else:
                paint = ET.SubElement(properties, validator.q("a:solidFill"))
                ET.SubElement(paint, validator.q("a:srgbClr"), {"val": fill})
        slide.find("p:cSld/p:spTree", validator.NS).append(frame)
        entries["ppt/slides/slide1.xml"] = ET.tostring(slide)

    def test_explicit_table_cells_count_sizes_and_resolve_flat_surfaces(self):
        for fill in (None, "FFFFFF"):
            with self.subTest(fill=fill):
                entries = self.fixture()
                self.table(entries, fill=fill)
                result = validator.validate_deck(self.archive(entries))
                self.assertEqual(result["status"], "pass", result)
                self.assertEqual(result["slides"][0]["sizes"], [16, 20, 40])
                self.assertEqual(result["slides"][0]["runs_checked"], 4)

    def test_table_cell_low_contrast_uses_cell_fill(self):
        entries = self.fixture()
        self.table(entries, fill="00529C", foreground="00529C")
        result = validator.validate_deck(self.archive(entries))
        self.assertTrue(any(item["code"] == "TEXT_CONTRAST" and item["shape"] == "30" for item in result["errors"]), result)

    def test_fourth_font_size_from_table_cells_fails(self):
        entries = self.fixture()
        self.furniture(entries)
        self.table(entries)
        result = validator.validate_deck(self.archive(entries))
        self.assertEqual(result["slides"][0]["sizes"], [12, 16, 20, 40])
        self.assertIn("FONT_SIZE_CAP", {item["code"] for item in result["errors"]}, result)

    def test_table_body_cannot_inherit_heading_permission(self):
        entries = self.fixture()
        self.table(entries)
        self.shape_tags(entries, {"BRI_TEXT_STYLE": "heading"}, shape_id=30)
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.findall(".//a:tc//a:latin", validator.NS)[1].set("typeface", "Inter SemiBold"))
        result = validator.validate_deck(self.archive(entries))
        self.assertIn("FONT_NAME", {item["code"] for item in result["errors"]}, result)

    def test_table_and_zero_height_connector_do_not_obscure_distant_footer(self):
        entries = self.fixture()
        self.table(entries)
        def objects(root):
            tree = root.find("p:cSld/p:spTree", validator.NS)
            connector = copy.deepcopy(validator.shapes(root)[1])
            connector.tag = validator.q("p:cxnSp")
            connector.remove(connector.find("p:txBody", validator.NS))
            connector.find(".//p:cNvPr", validator.NS).set("id", "31")
            properties = connector.find("p:spPr", validator.NS)
            properties.remove(properties.find("a:noFill", validator.NS))
            properties.find("a:xfrm/a:ext", validator.NS).set("cy", "0")
            ET.SubElement(properties, validator.q("a:prstGeom"), {"prst": "line"})
            ET.SubElement(properties, validator.q("a:ln"), {"w": "25400"})
            tree.append(connector)
            footer = copy.deepcopy(validator.shapes(root)[1])
            footer.find(".//p:cNvPr", validator.NS).set("id", "32")
            footer.find(".//p:cNvPr", validator.NS).set("name", "bri.source_note")
            footer.find(".//a:off", validator.NS).set("y", "6248400")
            tree.append(footer)
        self.change_xml(entries, "ppt/slides/slide1.xml", objects)
        result = validator.validate_deck(self.archive(entries))
        self.assertFalse(any(item["code"] == "CONTRAST_UNRESOLVED" and item["shape"] == "32" for item in result["manual_review"]), result)

    def test_baseline_preserves_notes_and_media(self):
        entries = self.fixture()
        entries["ppt/media/synthetic.bin"] = b"original synthetic bytes"
        before = self.archive(entries, "before.pptx")
        entries["ppt/media/synthetic.bin"] = b"changed synthetic bytes"
        self.change_xml(entries, "ppt/notesSlides/notesSlide1.xml", lambda root: setattr(root.find(".//a:t", validator.NS), "text", "Changed notes"))
        after = self.archive(entries, "after.pptx")
        result = validator.validate_deck(after, baseline=before)
        codes = {item["code"] for item in result["errors"]}
        self.assertTrue({"PRESERVE_NOTES", "PRESERVE_PAYLOAD"} <= codes, result)

    def test_cli_json_errors_and_refuses_overwriting_source(self):
        path = self.archive(self.fixture())
        original = path.read_bytes()
        output = self.folder / "qa.json"
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(validator.main([str(path), "--output", str(output)]), 0)
            self.assertEqual(validator.main([str(path), "--output", str(path)]), 1)
            self.assertEqual(validator.main([str(self.folder / "absent.pptx")]), 1)
        self.assertEqual(json.loads(output.read_text())["status"], "pass")
        self.assertEqual(path.read_bytes(), original)

    def furniture(self, entries, kind="ftr", size=12):
        slide = ET.fromstring(entries["ppt/slides/slide1.xml"])
        footer = copy.deepcopy(validator.shapes(slide)[1])
        footer.find(".//p:cNvPr", validator.NS).set("name", "bri." + kind)
        footer.find(".//p:cNvPr", validator.NS).set("id", "20" if kind == "ftr" else "21")
        ET.SubElement(footer.find(".//p:nvPr", validator.NS), validator.q("p:ph"), {"type": kind, "idx": "12" if kind == "ftr" else "13"})
        footer.find(".//a:off", validator.NS).set("y", "6248400")
        footer.find(".//a:off", validator.NS).set("x", "609600" if kind == "ftr" else "7000000")
        footer.find(".//a:ext", validator.NS).set("cx", "1500000")
        field = footer.find(".//a:r", validator.NS)
        field.tag = validator.q("a:fld")
        field.set("id", "{synthetic-field}")
        field.set("type", "slidenum")
        field.find("a:t", validator.NS).text = "Synthetic footer"
        properties = field.find("a:rPr", validator.NS)
        properties.attrib.clear()
        properties.remove(properties.find("a:latin", validator.NS))
        level = ET.SubElement(footer.find(".//a:lstStyle", validator.NS), validator.q("a:lvl1pPr"))
        defaults = ET.SubElement(level, validator.q("a:defRPr"), {"sz": str(size * 100)})
        ET.SubElement(defaults, validator.q("a:latin"), {"typeface": "Inter"})
        self.change_xml(entries, "ppt/slideLayouts/slideLayout1.xml", lambda root: root.find("p:cSld/p:spTree", validator.NS).append(footer))

    def test_inherited_field_counts_but_editor_prompts_do_not(self):
        entries = self.fixture()
        self.furniture(entries)
        layout = ET.fromstring(entries["ppt/slideLayouts/slideLayout1.xml"])
        prompt = copy.deepcopy(validator.shapes(layout)[0])
        prompt.find(".//p:ph", validator.NS).set("type", "body")
        prompt.find(".//p:ph", validator.NS).set("idx", "99")
        prompt.find(".//a:defRPr", validator.NS).set("sz", "3300")
        prompt.find(".//a:latin", validator.NS).set("typeface", "Calibri")
        prompt.find(".//a:t", validator.NS).text = "Click to edit master text styles"
        layout.find("p:cSld/p:spTree", validator.NS).append(prompt)
        entries["ppt/slideLayouts/slideLayout1.xml"] = ET.tostring(layout)
        result = validator.validate_deck(self.archive(entries))
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["slides"][0]["sizes"], [12, 20, 40])
        self.furniture(entries, kind="dt", size=16)
        capped = validator.validate_deck(self.archive(entries))
        self.assertIn("FONT_SIZE_CAP", {item["code"] for item in capped["errors"]}, capped)

    def test_empty_live_footer_inherits_visible_field(self):
        entries = self.fixture()
        self.furniture(entries)
        footer = copy.deepcopy(validator.shapes(ET.fromstring(entries["ppt/slideLayouts/slideLayout1.xml"]))[0])
        footer.find(".//a:t", validator.NS).text = ""
        footer.find(".//a:lstStyle", validator.NS).clear()
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.find("p:cSld/p:spTree", validator.NS).append(footer))
        result = validator.validate_deck(self.archive(entries))
        self.assertEqual(result["slides"][0]["sizes"], [12, 20, 40], result)

    def test_theme_fallback_scheme_color_and_alpha(self):
        entries = self.fixture()
        def fonts_and_color(root):
            for properties in root.findall(".//a:rPr", validator.NS):
                properties.remove(properties.find("a:latin", validator.NS))
                fill = properties.find("a:solidFill", validator.NS)
                fill.clear()
                ET.SubElement(fill, validator.q("a:schemeClr"), {"val": "accent1"})
        self.change_xml(entries, "ppt/slides/slide1.xml", fonts_and_color)
        def scheme(root):
            palette = ET.SubElement(root.find("a:themeElements", validator.NS), validator.q("a:clrScheme"))
            accent = ET.SubElement(palette, validator.q("a:accent1"))
            ET.SubElement(accent, validator.q("a:srgbClr"), {"val": "00529C"})
        self.change_xml(entries, "ppt/theme/theme1.xml", scheme)
        passed = validator.validate_deck(self.archive(entries))
        self.assertEqual(passed["status"], "pass", passed)
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: ET.SubElement(root.find(".//a:schemeClr", validator.NS), validator.q("a:alpha"), {"val": "20000"}))
        failed = validator.validate_deck(self.archive(entries))
        self.assertIn("TEXT_CONTRAST", {item["code"] for item in failed["errors"]})

    def test_contrast_uses_nearest_flat_backing(self):
        entries = self.fixture()
        def panel(root):
            body = validator.shapes(root)[1]
            backing = copy.deepcopy(body)
            backing.find(".//p:cNvPr", validator.NS).set("id", "5")
            backing.find(".//p:cNvPr", validator.NS).set("name", "bri.panel")
            backing.remove(backing.find("p:txBody", validator.NS))
            properties = backing.find("p:spPr", validator.NS)
            properties.remove(properties.find("a:noFill", validator.NS))
            fill = ET.SubElement(properties, validator.q("a:solidFill"))
            ET.SubElement(fill, validator.q("a:srgbClr"), {"val": "091525"})
            body.find(".//a:srgbClr", validator.NS).set("val", "FFFFFF")
            root.find("p:cSld/p:spTree", validator.NS).insert(2, backing)
        self.change_xml(entries, "ppt/slides/slide1.xml", panel)
        result = validator.validate_deck(self.archive(entries))
        self.assertEqual(result["status"], "pass", result)

    def test_unsupported_visuals_are_manual_not_pass(self):
        for kind in ("gradient", "rotation", "group", "chart", "image"):
            with self.subTest(kind=kind):
                entries = self.fixture()
                def unsupported(root):
                    body = validator.shapes(root)[1]
                    if kind == "gradient":
                        properties = body.find("p:spPr", validator.NS)
                        properties.remove(properties.find("a:noFill", validator.NS))
                        ET.SubElement(properties, validator.q("a:gradFill"))
                    elif kind == "rotation":
                        body.find(".//a:xfrm", validator.NS).set("rot", "60000")
                    else:
                        body.tag = validator.q("p:" + {"group": "grpSp", "chart": "graphicFrame", "image": "pic"}[kind])
                self.change_xml(entries, "ppt/slides/slide1.xml", unsupported)
                result = validator.validate_deck(self.archive(entries))
                self.assertEqual(result["status"], "manual_review", result)

    def test_toolkit_relative_links_when_ready(self):
        documents = [ROOT / "SKILL.md", ROOT / "references/brand-guide.md", ROOT / "references/powerpoint-workflow.md", ROOT / "references/rich-layout-patterns.md", ROOT / "references/slide-catalog.md"]
        if not all(path.is_file() for path in documents):
            self.skipTest("Concurrent documentation authoring is not complete")
        for document in documents:
            for target in re.findall(r"\[[^\]]+\]\(([^)\n]+)\)", document.read_text(encoding="utf-8")):
                target = target.split("#", 1)[0].strip("<>")
                if target and ":" not in target and not target.startswith("/"):
                    self.assertTrue((document.parent / target).is_file(), str(document) + ": " + target)

    def test_relationship_tags_are_scoped_to_their_owner(self):
        entries = self.fixture()
        def tag_owner(root):
            slide_data = ET.SubElement(root.find("p:cSld", validator.NS), validator.q("p:custDataLst"))
            ET.SubElement(slide_data, validator.q("p:tags"), {validator.q("r:id"): "slideTags"})
            shape_data = ET.SubElement(validator.shapes(root)[1].find(".//p:nvPr", validator.NS), validator.q("p:custDataLst"))
            ET.SubElement(shape_data, validator.q("p:tags"), {validator.q("r:id"): "shapeTags"})
        self.change_xml(entries, "ppt/slides/slide1.xml", tag_owner)
        def tag_relationships(root):
            for identifier, target in (("slideTags", "../tags/slide.xml"), ("shapeTags", "../tags/shape.xml")):
                ET.SubElement(root, validator.q("rel:Relationship"), {"Id": identifier, "Target": target, "Type": validator.NS["r"] + "/tags"})
        self.change_xml(entries, "ppt/slides/_rels/slide1.xml.rels", tag_relationships)
        entries["ppt/tags/slide.xml"] = '<p:tagLst xmlns:p="' + validator.NS["p"] + '"><p:tag name="BRI_ROLE" val="content"/><p:tag name="BRI_MODE" val="brand-safe-rich"/></p:tagLst>'
        entries["ppt/tags/shape.xml"] = '<p:tagLst xmlns:p="' + validator.NS["p"] + '"><p:tag name="BRI_ROLE" val="body.text"/></p:tagLst>'
        self.change_xml(entries, "ppt/slideLayouts/slideLayout1.xml", lambda root: root.find(".//a:srgbClr", validator.NS).set("val", "F0F4F8"))
        result = validator.validate_deck(self.archive(entries))
        self.assertIn("CONTENT_NOT_WHITE", {item["code"] for item in result["errors"]}, result)
        entries["ppt/tags/slide.xml"] = '<p:tagLst xmlns:p="' + validator.NS["p"] + '"><p:tag name="BRI_MODE" val="strict-faithful"/></p:tagLst>'
        faithful = validator.validate_deck(self.archive(entries))
        self.assertNotIn("CONTENT_NOT_WHITE", {item["code"] for item in faithful["errors"]}, faithful)

    def test_known_repair_is_property_scoped(self):
        entries = self.fixture(font="Calibri")
        before = self.archive(entries, "original.pptx")
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.findall(".//a:latin", validator.NS)[1].set("typeface", "Inter"))
        after = self.archive(entries, "repaired.pptx")
        changes = self.folder / "changes.json"
        changes.write_text(json.dumps({"Repairs": [{"SlideId": 256, "ShapeId": 3, "Kind": "font_name"}]}), encoding="utf-8")
        result = validator.validate_deck(after, baseline=before, changes=changes)
        self.assertEqual(result["status"], "pass", result)
        changes.write_text('{"edits":[{"kind":"allow_everything"}]}', encoding="utf-8")
        rejected = validator.validate_deck(after, baseline=before, changes=changes)
        self.assertIn("CHANGES_INVALID", {item["code"] for item in rejected["errors"]})

    def test_faithful_contract_enforces_exact_replacement(self):
        entries = self.fixture()
        before = self.archive(entries, "before.pptx")
        changes = {"mode": "strict-faithful", "edits": [{"slide_id": 256, "shape_id": 3, "find": "Synthetic", "replace": "Updated"}]}
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[1], "text", "Updated body"))
        result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before, changes=changes)
        self.assertEqual(result["status"], "pass", result)
        for unauthorized in ("Updated unauthorized", "Different body", "Synthetic body"):
            with self.subTest(unauthorized=unauthorized):
                self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[1], "text", unauthorized))
                result = validator.validate_deck(self.archive(entries, "wrong.pptx"), baseline=before, changes=changes)
                self.assertIn("PRESERVE_SHAPE", {item["code"] for item in result["errors"]}, result)

    def test_faithful_replacements_preserve_other_runs_and_styles(self):
        entries = self.fixture()
        def extra_run(root):
            paragraph = validator.shapes(root)[1].find("p:txBody/a:p", validator.NS)
            run = copy.deepcopy(paragraph.find("a:r", validator.NS))
            run.find("a:t", validator.NS).text = " untouched text"
            paragraph.append(run)
        self.change_xml(entries, "ppt/slides/slide1.xml", extra_run)
        before = self.archive(entries, "before.pptx")
        changes = {"edits": [{"slide_id": 256, "shape_id": 3, "kind": "text", "find": "Synthetic", "replace": "Updated"},
                             {"slide_id": 256, "shape_id": 3, "kind": "text"}]}
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[1], "text", "Updated body"))
        after = self.archive(entries, "after.pptx")
        self.assertEqual(validator.validate_deck(after, baseline=before, changes=changes)["status"], "pass")
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[2], "text", " unauthorized text"))
        result = validator.validate_deck(self.archive(entries, "wrong.pptx"), baseline=before, changes=changes)
        self.assertIn("PRESERVE_SHAPE", {item["code"] for item in result["errors"]}, result)

    def test_faithful_find_must_be_unique_in_one_existing_run(self):
        for content, needle in (("Synthetic body", "absent"), ("unique unique", "unique"), ("aaa", "aa"), ("Synthetic body", "Synthetic body split")):
            with self.subTest(content=content, needle=needle):
                entries = self.fixture()
                self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: setattr(root.findall(".//a:t", validator.NS)[1], "text", content))
                if needle.endswith("split"):
                    def split(root):
                        paragraph = validator.shapes(root)[1].find("p:txBody/a:p", validator.NS)
                        run = copy.deepcopy(paragraph.find("a:r", validator.NS))
                        run.find("a:t", validator.NS).text = " split"
                        paragraph.append(run)
                    self.change_xml(entries, "ppt/slides/slide1.xml", split)
                before = self.archive(entries, "before.pptx")
                changes = {"mode": "strict-faithful", "edits": [{"slide_id": 256, "shape_id": 3, "find": needle, "replace": "x"}]}
                result = validator.validate_deck(before, baseline=before, changes=changes)
                self.assertIn("CHANGE_TEXT_CONFLICT", {item["code"] for item in result["errors"]}, result)

    def test_strict_mode_rejects_broad_text_or_style_changes(self):
        before = self.archive(self.fixture())
        for properties in ({"kind": "text"}, {"kind": "font_size"}, {"operation": "set_fill", "color": "FFFFFF"}):
            with self.subTest(properties=properties):
                changes = {"mode": "strict-faithful", "edits": [dict(slide_id=256, shape_id=3, **properties)]}
                result = validator.validate_deck(before, baseline=before, changes=changes)
                self.assertIn("CHANGES_INVALID", {item["code"] for item in result["errors"]}, result)

    def test_repair_operations_only_allow_target_properties(self):
        for operation in ("set_text_color", "set_fill", "set_geometry"):
            with self.subTest(operation=operation):
                entries = self.fixture()
                before = self.archive(entries, "before.pptx")
                def repair(root):
                    body = validator.shapes(root)[1]
                    if operation == "set_geometry":
                        body.find("p:spPr/a:xfrm/a:off", validator.NS).set("x", "622300")
                    elif operation == "set_fill":
                        properties = body.find("p:spPr", validator.NS)
                        properties.remove(properties.find("a:noFill", validator.NS))
                        fill = ET.SubElement(properties, validator.q("a:solidFill"))
                        ET.SubElement(fill, validator.q("a:srgbClr"), {"val": "FFFFFF"})
                    else:
                        body.find(".//a:rPr/a:solidFill/a:srgbClr", validator.NS).set("val", "0D1F35")
                self.change_xml(entries, "ppt/slides/slide1.xml", repair)
                action = dict(slide_id=256, shape_id=3, operation=operation)
                action.update(dict(x=49, y=170, w=6000000 / 12700, h=600000 / 12700) if operation == "set_geometry"
                              else dict(color="FFFFFF" if operation == "set_fill" else "0D1F35"))
                changes = {"mode": "repair", "edits": [action]}
                result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before, changes=changes)
                self.assertEqual(result["status"], "pass", result)
                self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.findall(".//a:rPr", validator.NS)[1].set("b", "1"))
                denied = validator.validate_deck(self.archive(entries, "wrong.pptx"), baseline=before, changes=changes)
                self.assertIn("PRESERVE_SHAPE", {item["code"] for item in denied["errors"]}, denied)

    def test_fill_and_text_color_permissions_do_not_cover_line_fill(self):
        entries = self.fixture()
        def outline(root):
            properties = validator.shapes(root)[1].find("p:spPr", validator.NS)
            line = ET.SubElement(properties, validator.q("a:ln"))
            fill = ET.SubElement(line, validator.q("a:solidFill"))
            ET.SubElement(fill, validator.q("a:srgbClr"), {"val": "00529C"})
        self.change_xml(entries, "ppt/slides/slide1.xml", outline)
        before = self.archive(entries, "before.pptx")
        self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.find(".//a:ln/a:solidFill/a:srgbClr", validator.NS).set("val", "F37021"))
        after = self.archive(entries, "after.pptx")
        for kind in ("fill", "text_color", "geometry"):
            with self.subTest(kind=kind):
                changes = {"edits": [{"slide_id": 256, "shape_id": 3, "kind": kind}]}
                result = validator.validate_deck(after, baseline=before, changes=changes)
                self.assertIn("PRESERVE_SHAPE", {item["code"] for item in result["errors"]}, result)

    def delete_shape(self, entries, shape_id):
        def remove(root):
            shape = next(item for item in validator.shapes(root) if validator.identity(item)[0] == str(shape_id))
            root.find("p:cSld/p:spTree", validator.NS).remove(shape)
        self.change_xml(entries, "ppt/slides/slide1.xml", remove)

    def test_deletion_requires_explicit_edit_and_exact_allowlist(self):
        entries = self.fixture()
        before = self.archive(entries, "before.pptx")
        self.delete_shape(entries, 3)
        after = self.archive(entries, "after.pptx")
        for allowlist in ([], ["256:*"], ["257:3"], ["256:30"], ["256:3"]):
            with self.subTest(allowlist=allowlist):
                changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "delete_shape"}], "allow_delete_shape_ids": allowlist}
                result = validator.validate_deck(after, baseline=before, changes=changes)
                if allowlist == ["256:3"]:
                    self.assertEqual(result["status"], "pass", result)
                    self.assertEqual(result["checks"]["preservation"]["status"], "pass")
                else:
                    self.assertIn("CHANGES_INVALID", {item["code"] for item in result["errors"]}, result)
        changes = {"mode": "repair", "edits": [], "allow_delete_shape_ids": ["256:3"]}
        result = validator.validate_deck(after, baseline=before, changes=changes)
        self.assertIn("PRESERVE_SHAPES", {item["code"] for item in result["errors"]}, result)

    def test_deleted_selector_must_exist_in_original(self):
        before = self.archive(self.fixture())
        changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 99, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:99"]}
        result = validator.validate_deck(before, baseline=before, changes=changes)
        self.assertIn("CHANGE_SELECTOR_MISSING", {item["code"] for item in result["errors"]}, result)

    def test_approved_delete_does_not_allow_reorder_add_or_other_missing_shape(self):
        entries = self.fixture()
        def extra(root):
            shape = copy.deepcopy(validator.shapes(root)[1])
            shape.find(".//p:cNvPr", validator.NS).set("id", "4")
            root.find("p:cSld/p:spTree", validator.NS).append(shape)
        self.change_xml(entries, "ppt/slides/slide1.xml", extra)
        before = self.archive(entries, "before.pptx")
        changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:3"]}
        self.delete_shape(entries, 3)
        self.assertEqual(validator.validate_deck(self.archive(entries, "good.pptx"), baseline=before, changes=changes)["status"], "pass")
        for mutation in ("reorder", "add", "missing"):
            with self.subTest(mutation=mutation):
                modified = entries.copy()
                def unauthorized(root):
                    tree = root.find("p:cSld/p:spTree", validator.NS)
                    shape = validator.shapes(root)[1]
                    if mutation == "reorder":
                        tree.remove(shape)
                        tree.insert(2, shape)
                    elif mutation == "add":
                        added = copy.deepcopy(shape)
                        added.find(".//p:cNvPr", validator.NS).set("id", "5")
                        tree.append(added)
                    else:
                        tree.remove(shape)
                self.change_xml(modified, "ppt/slides/slide1.xml", unauthorized)
                result = validator.validate_deck(self.archive(modified, "wrong.pptx"), baseline=before, changes=changes)
                self.assertIn("PRESERVE_SHAPES", {item["code"] for item in result["errors"]}, result)

    def test_protected_originals_cannot_be_deleted_even_when_blank_and_allowlisted(self):
        for role in ("title", "ctrTitle", "subTitle", "dt", "ftr", "sldNum", "source_note", "logo", "artwork.detail", "tagged_source"):
            with self.subTest(role=role):
                entries = self.fixture()
                shape_id = 2 if role in ("title", "ctrTitle") else 3
                def protect(root):
                    shape = next(item for item in validator.shapes(root) if validator.identity(item)[0] == str(shape_id))
                    if role in ("title", "ctrTitle"):
                        shape.find(".//p:ph", validator.NS).set("type", role)
                    elif role in ("subTitle", "dt", "ftr", "sldNum"):
                        ET.SubElement(shape.find(".//p:nvPr", validator.NS), validator.q("p:ph"), {"type": role, "idx": "20"})
                    elif role != "tagged_source":
                        shape.find(".//p:cNvPr", validator.NS).set("name", "bri." + role)
                    if shape_id != 2:
                        shape.find(".//a:t", validator.NS).text = ""
                self.change_xml(entries, "ppt/slides/slide1.xml", protect)
                if role == "tagged_source":
                    self.shape_tags(entries, {"BRI_ROLE": "source_note"})
                before = self.archive(entries, "before.pptx")
                self.delete_shape(entries, shape_id)
                changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": shape_id, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:" + str(shape_id)]}
                result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before, changes=changes)
                self.assertIn("CHANGE_PROTECTED_SHAPE", {item["code"] for item in result["errors"]}, result)
                self.assertEqual(result["checks"]["preservation"]["status"], "fail")

    def test_logo_and_artwork_permissions_do_not_allow_recoloring(self):
        for role in ("logo", "artwork.detail", "tagged_logo"):
            with self.subTest(role=role):
                entries = self.fixture()
                if role == "tagged_logo":
                    self.shape_tags(entries, {"BRI_ROLE": "logo"})
                else:
                    self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: validator.shapes(root)[1].find(".//p:cNvPr", validator.NS).set("name", "bri." + role))
                before = self.archive(entries, "before.pptx")
                self.change_xml(entries, "ppt/slides/slide1.xml", lambda root: root.findall(".//a:rPr/a:solidFill/a:srgbClr", validator.NS)[1].set("val", "0D1F35"))
                changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "set_text_color", "color": "0D1F35"}]}
                result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before, changes=changes)
                self.assertIn("CHANGE_PROTECTED_SHAPE", {item["code"] for item in result["errors"]}, result)
                self.assertIn("PRESERVE_SHAPE", {item["code"] for item in result["errors"]}, result)

    def rename_tag_parts(self, entries, mapping=None):
        if mapping is None:
            mapping = {part: "ppt/tags/renamed" + str(index) + ".xml"
                       for index, part in enumerate(part for part in entries if part.startswith("ppt/tags/"))}
        moved = {target: entries[source] for source, target in mapping.items()}
        for source in mapping:
            del entries[source]
        entries.update(moved)
        for part in list(entries):
            if part.endswith(".rels"):
                owner = "" if part == "_rels/.rels" else posixpath.join(
                    posixpath.dirname(posixpath.dirname(part)), posixpath.basename(part)[:-5])
                def remap(root):
                    for relation in root:
                        if relation.get("TargetMode") == "External":
                            continue
                        target = posixpath.normpath(posixpath.join(posixpath.dirname(owner), relation.get("Target", ""))).lstrip("/")
                        if target in mapping:
                            relation.set("Target", "/" + mapping[target])
                self.change_xml(entries, part, remap)
            elif part == "[Content_Types].xml":
                def remap_types(root):
                    for entry in root:
                        target = entry.get("PartName", "").lstrip("/")
                        if target in mapping:
                            entry.set("PartName", "/" + mapping[target])
                self.change_xml(entries, part, remap_types)
        return mapping

    def test_consistent_tag_part_renaming_preserves_payloads(self):
        entries = self.fixture()
        self.shape_tags(entries, {"BRI_ROLE": "title", "BRI_PROTECTED": "TRUE"}, shape_id=2)
        self.shape_tags(entries, {"BRI_ROLE": "body.text"})
        self.shape_tags(entries, {"BRI_ROLE": "notes"}, shape_id=2, part="ppt/notesSlides/notesSlide1.xml")
        def slide_tags(root):
            custom = ET.SubElement(root.find("p:cSld", validator.NS), validator.q("p:custDataLst"))
            ET.SubElement(custom, validator.q("p:tags"), {validator.q("r:id"): "shapeTags2"})
        self.change_xml(entries, "ppt/slides/slide1.xml", slide_tags)
        before = self.archive(entries, "before.pptx")
        original_hash = hashlib.sha256(before.read_bytes()).digest()
        mapping = self.rename_tag_parts(entries)
        self.assertFalse(set(mapping) & set(entries))
        for part in mapping.values():
            self.change_xml(entries, part, lambda root: None)
        result = validator.validate_deck(self.archive(entries, "renamed.pptx"), baseline=before)
        self.assertEqual(result["status"], "pass", result)
        self.assertEqual(result["checks"]["preservation"]["status"], "pass")
        self.assertEqual(hashlib.sha256(before.read_bytes()).digest(), original_hash)

    def test_renamed_tag_changes_and_reassignment_are_rejected(self):
        entries = self.fixture()
        self.shape_tags(entries, {"BRI_ROLE": "date", "BRI_PROTECTED": "TRUE"}, shape_id=2)
        self.shape_tags(entries, {"BRI_ROLE": "body.text"})
        def slide_tags(root):
            custom = ET.SubElement(root.find("p:cSld", validator.NS), validator.q("p:custDataLst"))
            ET.SubElement(custom, validator.q("p:tags"), {validator.q("r:id"): "shapeTags2"})
        self.change_xml(entries, "ppt/slides/slide1.xml", slide_tags)
        before = self.archive(entries, "before.pptx")
        mapping = self.rename_tag_parts(entries)
        tag_part = mapping["ppt/tags/ppt_slides_slide1.xml_2.xml"]
        for mutation in ("role", "protection", "attribute", "reassignment", "relationship_kind", "duplicate"):
            with self.subTest(mutation=mutation):
                modified = entries.copy()
                if mutation in ("role", "protection"):
                    def alter_tag(root):
                        name = "BRI_ROLE" if mutation == "role" else "BRI_PROTECTED"
                        next(tag for tag in root if tag.get("name") == name).set("val", "body.changed" if mutation == "role" else "FALSE")
                    self.change_xml(modified, tag_part, alter_tag)
                elif mutation == "attribute":
                    self.change_xml(modified, tag_part, lambda root: root.set("unexpected", "value"))
                elif mutation == "duplicate":
                    modified["ppt/tags/duplicate.xml"] = modified[tag_part]
                else:
                    def alter_relation(root):
                        first = next(relation for relation in root if relation.get("Id") == "shapeTags2")
                        second = next(relation for relation in root if relation.get("Id") == "shapeTags3")
                        if mutation == "reassignment":
                            first_target, second_target = first.get("Target"), second.get("Target")
                            first.set("Target", second_target)
                            second.set("Target", first_target)
                        else:
                            first.set("Type", validator.NS["r"] + "/customXml")
                    self.change_xml(modified, "ppt/slides/_rels/slide1.xml.rels", alter_relation)
                result = validator.validate_deck(self.archive(modified, "wrong.pptx"), baseline=before)
                codes = {item["code"] for item in result["errors"]}
                if mutation != "duplicate":
                    self.assertTrue({"PRESERVE_SHAPE", "PRESERVE_SLIDE_STYLE"} <= codes, result)
                if mutation in ("role", "protection", "attribute", "duplicate"):
                    self.assertIn("PRESERVE_DESIGN", codes, result)
                else:
                    self.assertNotIn("PRESERVE_DESIGN", codes, result)

    def test_deleted_tag_payload_can_be_removed_when_filename_is_reused(self):
        entries = self.fixture()
        self.shape_tags(entries, {"BRI_ROLE": "title"}, shape_id=2)
        self.shape_tags(entries, {"BRI_ROLE": "body.text"})
        deleted_part = "ppt/tags/ppt_slides_slide1.xml_3.xml"
        entries["ppt/tags/independent.xml"] = entries[deleted_part]
        before = self.archive(entries, "before.pptx")
        changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:3"]}
        self.delete_shape(entries, 3)
        retained = validator.validate_deck(self.archive(entries, "retained.pptx"), baseline=before, changes=changes)
        self.assertEqual(retained["status"], "pass", retained)
        del entries[deleted_part]
        self.change_xml(entries, "ppt/slides/_rels/slide1.xml.rels", lambda root: root.remove(next(item for item in root if item.get("Id") == "shapeTags3")))
        self.rename_tag_parts(entries, {"ppt/tags/ppt_slides_slide1.xml_2.xml": deleted_part})
        result = validator.validate_deck(self.archive(entries, "reused.pptx"), baseline=before, changes=changes)
        self.assertEqual(result["status"], "pass", result)
        del entries["ppt/tags/independent.xml"]
        denied = validator.validate_deck(self.archive(entries, "wrong.pptx"), baseline=before, changes=changes)
        self.assertIn("PRESERVE_DESIGN", {item["code"] for item in denied["errors"]}, denied)

    def test_shared_tag_payload_cannot_be_removed_after_authorized_deletion(self):
        for sharing in ("same_relationship", "other_relationship", "other_owner"):
            with self.subTest(sharing=sharing):
                entries = self.fixture()
                self.shape_tags(entries, {"CUSTOM_SHARED": "unchanged"})
                shared_part = "ppt/tags/ppt_slides_slide1.xml_3.xml"
                independent_part = "ppt/tags/independent.xml"
                entries[independent_part] = entries[shared_part]
                owner = "ppt/notesSlides/notesSlide1.xml" if sharing == "other_owner" else "ppt/slides/slide1.xml"
                identifier = "shapeTags3" if sharing == "same_relationship" else "sharedTags"
                def attach(root):
                    shape = next(item for item in validator.shapes(root) if validator.identity(item)[0] == "2")
                    custom = ET.SubElement(shape.find("*/p:nvPr", validator.NS), validator.q("p:custDataLst"))
                    ET.SubElement(custom, validator.q("p:tags"), {validator.q("r:id"): identifier})
                self.change_xml(entries, owner, attach)
                if sharing != "same_relationship":
                    folder, filename = owner.rsplit("/", 1)
                    self.change_xml(entries, folder + "/_rels/" + filename + ".rels", lambda root: ET.SubElement(
                        root, validator.q("rel:Relationship"), {"Id": identifier, "Target": "/" + shared_part, "Type": validator.NS["r"] + "/tags"}))
                before = self.archive(entries, "before.pptx")
                self.delete_shape(entries, 3)
                if sharing != "same_relationship":
                    self.change_xml(entries, "ppt/slides/_rels/slide1.xml.rels", lambda root: root.remove(next(item for item in root if item.get("Id") == "shapeTags3")))
                changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:3"]}
                renamed_part = "ppt/tags/shared-renamed.xml"
                self.rename_tag_parts(entries, {shared_part: renamed_part})
                result = validator.validate_deck(self.archive(entries, "shared.pptx"), baseline=before, changes=changes)
                self.assertEqual(result["status"], "pass", result)
                self.rename_tag_parts(entries, {renamed_part: independent_part})
                denied = validator.validate_deck(self.archive(entries, "wrong.pptx"), baseline=before, changes=changes)
                codes = {item["code"] for item in denied["errors"]}
                self.assertIn("PRESERVE_DESIGN", codes, denied)
                self.assertFalse(codes & {"RELATIONSHIP_MISSING", "PRESERVE_SHAPE", "PRESERVE_NOTES"}, denied)

    def test_approved_deletion_can_remove_only_its_tag_part(self):
        entries = self.fixture()
        self.shape_tags(entries, {"BRI_ROLE": "body.text"})
        before = self.archive(entries, "before.pptx")
        self.delete_shape(entries, 3)
        del entries["ppt/tags/ppt_slides_slide1.xml_3.xml"]
        self.change_xml(entries, "ppt/slides/_rels/slide1.xml.rels", lambda root: root.remove(next(item for item in root if item.get("Id") == "shapeTags3")))
        changes = {"mode": "repair", "edits": [{"slide_id": 256, "shape_id": 3, "operation": "delete_shape"}], "allow_delete_shape_ids": ["256:3"]}
        result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before, changes=changes)
        self.assertEqual(result["status"], "pass", result)

    def test_preservation_rejects_notes_formatting_and_table_style_changes(self):
        for part in ("ppt/notesSlides/notesSlide1.xml", "ppt/tableStyles.xml"):
            with self.subTest(part=part):
                entries = self.fixture()
                entries["ppt/tableStyles.xml"] = '<a:tblStyleLst xmlns:a="' + validator.NS["a"] + '" def="original"/>'
                before = self.archive(entries, "before.pptx")
                def modify(root):
                    if part.endswith("tableStyles.xml"):
                        root.set("def", "changed")
                    else:
                        root.find(".//a:rPr", validator.NS).set("b", "1")
                self.change_xml(entries, part, modify)
                result = validator.validate_deck(self.archive(entries, "after.pptx"), baseline=before)
                self.assertIn("PRESERVE_DESIGN" if part.endswith("tableStyles.xml") else "PRESERVE_NOTES", {item["code"] for item in result["errors"]}, result)

    def test_baseline_ignores_zip_metadata_and_xml_attribute_order(self):
        entries = self.fixture()
        before = self.archive(entries, "original.pptx")
        def reverse_attributes(root):
            for node in root.iter():
                attributes = list(node.attrib.items())[::-1]
                node.attrib.clear()
                node.attrib.update(attributes)
        for part in list(entries):
            self.change_xml(entries, part, reverse_attributes)
        after = self.archive(entries, "normalized.pptx")
        with ZipFile(after, "a") as archive:
            archive.comment = b"Different Office package metadata"
        self.assertNotEqual(before.read_bytes(), after.read_bytes())
        result = validator.validate_deck(after, baseline=before)
        self.assertEqual(result["status"], "pass", result)

    def test_baseline_preserves_slide_attributes_and_run_format(self):
        for kind in ("visibility", "timing", "format"):
            with self.subTest(kind=kind):
                entries = self.fixture()
                before = self.archive(entries, "original.pptx")
                def alter(root):
                    if kind == "visibility":
                        root.set("show", "0")
                    elif kind == "timing":
                        ET.SubElement(root, validator.q("p:timing"))
                    else:
                        root.findall(".//a:rPr", validator.NS)[1].set("b", "1")
                self.change_xml(entries, "ppt/slides/slide1.xml", alter)
                after = self.archive(entries, "altered.pptx")
                changes = {"edits": [{"slide_id": 256, "shape_id": 3, "kind": "text"}]}
                result = validator.validate_deck(after, baseline=before, changes=changes)
                self.assertIn("PRESERVE_SHAPE" if kind == "format" else "PRESERVE_SLIDE_STYLE", {item["code"] for item in result["errors"]})


if __name__ == "__main__":
    unittest.main()
