"""Verify local design-companion installation and BRI routing, not aesthetics."""

import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"


class CompanionContracts(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((REFERENCES / "design-companions.json").read_text(encoding="utf-8"))

    def test_companion_names_and_pins(self):
        expected = {
            "guizang-ppt-skill": "c91369c449d34755d320a8b81d0734000d99d1ab",
            "slide-maestro": "87884aa92fa1fffef2389f356d449a122b38fc7f",
        }
        self.assertEqual({item["name"]: item["commit"] for item in self.registry["companions"]}, expected)

    def test_upstream_entrypoints_preserved(self):
        for item in self.registry["companions"]:
            with self.subTest(skill=item["name"]):
                entry = (REFERENCES / item["skill_path"]).resolve()
                original = (REFERENCES / item["upstream_path"]).resolve()
                manifest = json.loads((entry.parent / "installation.json").read_text(encoding="utf-8-sig"))
                self.assertEqual(manifest["commit"], item["commit"])
                self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest().upper(), manifest["upstream_skill_sha256"])
                self.assertNotEqual(entry.read_bytes(), original.read_bytes())
                self.assertFalse((entry.parent / "skill-fuse").exists())

    def test_original_files_match_downloaded_fingerprints(self):
        for item in self.registry["companions"]:
            folder = (REFERENCES / item["skill_path"]).resolve().parent
            manifest = json.loads((folder / "installation.json").read_text(encoding="utf-8-sig"))
            for record in manifest["files"]:
                with self.subTest(skill=item["name"], path=record["path"]):
                    path = folder / record["path"]
                    if record["path"] == "SKILL.md":
                        path = folder / "UPSTREAM_SKILL.md"
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest().upper(), record["sha256"])

    def test_brand_output_and_network_constraints(self):
        constraints = self.registry["constraints"]
        for key in ("bri_tokens_win", "native_editable_pptx_default", "user_aesthetic_approval_required"):
            self.assertTrue(constraints[key])
        for key in ("automatic_network_updates", "internal_uploads_allowed", "preview_cleanup_automatic", "nested_skill_fuse_installed"):
            self.assertFalse(constraints[key])
        self.assertTrue(all(not item["run_scripts_by_default"] for item in self.registry["companions"]))

    def test_bridge_has_real_relative_dependencies(self):
        guide = REFERENCES / "design-companions.md"
        for target in re.findall(r"\[[^\]]+\]\(([^)\n]+)\)", guide.read_text(encoding="utf-8")):
            target = target.split("#", 1)[0]
            if target and ":" not in target:
                self.assertTrue((guide.parent / target).is_file(), target)

    def test_entrypoints_resolve_brand_first(self):
        for item in self.registry["companions"]:
            content = (REFERENCES / item["skill_path"]).read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---\n"))
            self.assertIn("name: " + item["name"], content)
            self.assertIn("../bri-powerpoint/SKILL.md", content)
            self.assertIn("../bri-powerpoint/references/design-companions.md", content)
            self.assertIn("UPSTREAM_SKILL.md", content)
            self.assertIn("ALLOWED and ENCOURAGED", content)
        self.assertIn("references/design-companions.md", (ROOT / "SKILL.md").read_text(encoding="utf-8"))

    def test_license_boundaries_are_disclosed(self):
        guizang = ROOT.parent / "guizang-ppt-skill"
        self.assertIn("GNU AFFERO GENERAL PUBLIC LICENSE", (guizang / "LICENSE").read_text(encoding="utf-8"))
        maestro = self.registry["companions"][1]
        self.assertIn("standalone license absent", maestro["license"])
        bridge = (REFERENCES / "design-companions.md").read_text(encoding="utf-8")
        self.assertIn("Node `vm`", bridge)
        self.assertIn("not a security sandbox", bridge)
        self.assertIn("User aesthetic approval is separate", bridge)


if __name__ == "__main__":
    unittest.main()
