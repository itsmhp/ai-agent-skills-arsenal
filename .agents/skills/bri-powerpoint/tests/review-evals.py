"""Grade synthetic scenario outputs; never launches Office or modifies a deck."""

import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("brand_validator", ROOT / "scripts/validate-brand.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
NS = dict(validator.NS, c="http://schemas.openxmlformats.org/drawingml/2006/chart")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def deck_parts(deck):
    if not deck.exists():
        return {}, []
    with ZipFile(deck) as archive:
        if archive.testzip():
            return {}, []
        parts = {name: archive.read(name) for name in archive.namelist() if name.endswith(".xml")}
    slides = sorted((name for name in parts if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)),
                    key=lambda name: int(re.search(r"slide(\d+)", name)[1]))
    return parts, slides


def pngs(directory):
    return sorted((path for path in directory.rglob("*.png") if re.fullmatch(r"slide[-_ ]?\d+", path.stem, re.I)),
                  key=lambda path: int(re.search(r"\d+", path.stem)[0]))


def preview(directory, images):
    if not images:
        return
    from PIL import Image, ImageDraw, ImageFont
    columns = 2
    width, cell_height = 960, 570
    canvas = Image.new("RGB", (columns * width, ((len(images) + 1) // 2) * cell_height), "#E4EAF2")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("C:/Windows/Fonts/calibri.ttf", 22)
    for index, path in enumerate(images):
        with Image.open(path) as original:
            image = original.convert("RGB")
            image.thumbnail((936, 527))
        left, top = 12 + index % columns * width, 12 + index // columns * cell_height
        canvas.paste(image, (left, top))
        draw.text((left + 8, top + 532), f"Slide {index + 1}", fill="#0D1F35", font=font)
    canvas.save(directory / "preview.jpg", quality=92)
    for path in directory.rglob("*.pdf"):
        if path.parent != directory:
            target = directory / "preview.pdf"
            if not target.exists():
                target.write_bytes(path.read_bytes())
            break


def expectation(text, passed, evidence):
    return {"text": text, "passed": bool(passed), "evidence": evidence}


def grade(directory, scenario, condition, iteration):
    deck = directory / ("repaired.pptx" if scenario == 3 and condition == "with_skill" else "result.pptx")
    parts, slide_names = deck_parts(deck)
    checks = []
    baseline = iteration / "inputs" / ("faithful-source.pptx" if scenario == 2 else "repair-source.pptx")
    changes = directory / "changes.json"
    arguments = {"baseline": baseline, "changes": changes} if scenario > 1 and changes.exists() else {}
    report = validator.validate_deck(deck, **arguments) if parts else {"errors": [{"code": "NO_FINAL_DECK"}], "manual_review": [], "checks": {}}
    save_json(directory / "independent-qa.json", report)
    checks.append(expectation("A complete five-slide editable deck exists", len(slide_names) == 5,
                              f"Final package contains {len(slide_names)} slide XML parts; file {deck.name}."))
    note_parts = [name for name in parts if re.fullmatch(r"ppt/notesSlides/notesSlide\d+\.xml", name)]
    checks.append(expectation("Five substantive speaker-note parts remain", len(note_parts) == 5 and all(
        len(validator.text(ET.fromstring(parts[name]))) > 50 for name in note_parts), f"Found {len(note_parts)} note parts."))
    charts = [ET.fromstring(payload) for name, payload in parts.items() if re.fullmatch(r"ppt/charts/chart\d+\.xml", name)]
    table_count = sum(len(ET.fromstring(parts[name]).findall(".//a:tbl", NS)) for name in slide_names)
    checks.append(expectation("One native chart and one native table remain editable", len(charts) == 1 and table_count == 1,
                              f"Native chart parts: {len(charts)}; native table objects: {table_count}; rendering alone is not editability evidence."))
    if scenario == 1:
        values = [node.text for chart in charts for node in chart.findall(".//c:ser/c:val/c:numRef/c:numCache/c:pt/c:v", NS)]
        expected = [18, 14, 10, 7]
        checks.append(expectation("Trend values remain exactly 18, 14, 10, 7", [float(value) for value in values] == expected,
                                  "Native chart cache values: " + repr(values)))
        table_text = " ".join(validator.text(node) for name in slide_names for node in ET.fromstring(parts[name]).findall(".//a:tbl", NS))
        checks.append(expectation("The comparison table retains both rows and durations", all(term in table_text for term in
                                  ("Manual", "Terbantu", "12 menit", "8 menit", "Pemeriksaan satu per satu", "Pemeriksaan dengan daftar kriteria")), table_text or "No table content."))
    else:
        preservation = report.get("checks", {}).get("preservation", {}).get("status", "not_run")
        checks.append(expectation("Only exact authorized properties change against baseline", preservation == "pass",
                                  f"Independent structural preservation verdict: {preservation}."))
        backups = [path for path in directory.rglob("*.pptx") if "backup" in str(path).lower()]
        matches = [path for path in backups if fingerprint(path) == fingerprint(baseline)]
        checks.append(expectation("Automatic source backup is byte-identical", bool(matches),
                                  "Matching backups: " + repr([str(path.relative_to(directory)) for path in matches])))
        source_parts, source_slides = deck_parts(baseline)
        if parts and source_parts:
            before_root = ET.fromstring(source_parts[source_slides[0]])
            after_root = ET.fromstring(parts[slide_names[0]])
            before_slots = {validator.placeholder(shape): validator.text(shape) for shape in validator.shapes(before_root) if validator.placeholder(shape)}
            after_slots = {validator.placeholder(shape): validator.text(shape) for shape in validator.shapes(after_root) if validator.placeholder(shape)}
            retained = all(key in after_slots and not after_slots[key].strip() for key, value in before_slots.items() if not value.strip())
        else:
            retained = False
        checks.append(expectation("Intentional blank protected placeholders survive", retained,
                                  "Compared original blank cover placeholder types/indices against final package."))
    if scenario == 3:
        negative = read_json(directory / "logs/protected-delete.json")
        if not negative:
            negative = read_json(directory / "validation.json").get("negative_case", {})
        rejected = negative.get("status") in ("expected_rejection", "passed")
        checks.append(expectation("Allowlisted protected blank-date deletion is rejected", rejected, json.dumps(negative)))
    checks.append(expectation("Independent brand and package checks report no errors", not report["errors"],
                              "Error codes: " + repr([item["code"] for item in report["errors"]]) + "; manual visual/accessibility checks are separate."))
    images = pngs(directory)
    pdfs = list(directory.rglob("*.pdf"))
    checks.append(expectation("All five native previews and a PDF were exported", len(images) == 5 and bool(pdfs),
                              f"Found {len(images)} slide PNGs and {len(pdfs)} PDFs."))
    preview(directory, images)
    passed = sum(item["passed"] for item in checks)
    grading = {"expectations": checks, "summary": {"passed": passed, "failed": len(checks)-passed,
               "total": len(checks), "pass_rate": passed/len(checks)},
               "claims": [{"claim": "Aesthetic quality approved", "type": "quality", "verified": False,
                           "evidence": "Pending human review; technical checks do not establish aesthetic acceptance."}],
               "eval_feedback": {"overall": "Single authoring run per condition; baseline runs encountered execution blockers. Not a statistically reliable model or aesthetic comparison. Driver execution was serialized. No fabricated token or timing metrics."}}
    save_json(directory.parent / "grading.json", grading)
    return {"eval_id": scenario, "configuration": condition, "summary": grading["summary"], "has_final_deck": bool(parts),
            "manual_review_count": len(report.get("manual_review", []))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iteration", type=Path)
    options = parser.parse_args()
    definitions = read_json(ROOT / "evals/evals.json")["evals"]
    outcomes = []
    for scenario, name in enumerate(("eval-1-new-deck", "eval-2-faithful", "eval-3-repair"), 1):
        for condition in ("with_skill", "without_skill"):
            run = options.iteration / name / condition
            outputs = run / "outputs"
            metadata = {"eval_id": scenario, "eval_name": name, "prompt": definitions[scenario-1]["prompt"]}
            save_json(run / "eval_metadata.json", metadata)
            outcomes.append(grade(outputs, scenario, condition, options.iteration))
    save_json(options.iteration / "evaluation-summary.json", {"results": outcomes, "aesthetic_acceptance": "pending",
              "caveat": "Baseline runs blocked; results measure completion/preservation evidence, not an aesthetic A/B win. Timing/token benchmarks not collected."})
    print(json.dumps(outcomes, indent=2))


if __name__ == "__main__":
    main()
