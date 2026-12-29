"""Automated quality gates & ATS plain-text verification for rendered PDF resumes."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any



ORPHAN_CJK_RE = re.compile(r"^[\u4e00-\u9fff]{1,2}[。；，！？、）]?$")


def lint_text_guardrails(full_text: str, guardrails: dict[str, Any], length: str) -> list[str]:
    errors: list[str] = []
    compact_text = re.sub(r"\s+", "", full_text)
    for bad in guardrails.get("forbidden_terms", []):
        bad = str(bad)
        if not bad.strip():
            continue
        if bad.isascii():
            phrase = r"\s+".join(map(re.escape, bad.split()))
            if re.search(rf"(?<![A-Za-z0-9]){phrase}(?![A-Za-z0-9])", full_text, re.I):
                errors.append(f"FORBIDDEN_TERM: '{bad}' appeared in resume")
        else:
            if bad in full_text or re.sub(r"\s+", "", bad) in compact_text:
                errors.append(f"FORBIDDEN_TERM: '{bad}' appeared in resume")

    req_key = f"required_terms_{length}"
    required = guardrails.get(req_key, guardrails.get("required_terms", []))
    for req in required:
        req = str(req)
        if req not in full_text and re.sub(r"\s+", "", req) not in compact_text:
            errors.append(f"MISSING_REQUIRED: '{req}' missing from {length} resume")
    return errors


def inspect_pdf(
    pdf_path: Path,
    payload: dict[str, Any],
    ats_txt_path: Path | None = None,
) -> dict[str, Any]:
    import pymupdf as fitz
    doc = fitz.open(str(pdf_path))
    expected_pages = 2 if payload["length"] == "2page" else 1
    actual_pages = len(doc)

    page_fills: list[float] = []
    orphans: list[dict[str, Any]] = []
    page_texts: list[str] = []
    person_name = payload["person"]["name"]

    for p_idx, page in enumerate(doc, 1):
        h = page.rect.height
        footer_cutoff = h - 41 if expected_pages == 2 else h
        header_cutoff = 95 if p_idx == 1 else 0
        max_y = 0.0
        text_dict = page.get_text("dict")
        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                y0, y1 = line["bbox"][1], line["bbox"][3]
                if y0 > footer_cutoff:
                    continue
                line_text = "".join(span["text"] for span in line.get("spans", [])).strip()
                if not line_text:
                    continue
                max_y = max(max_y, y1)
                if y0 > header_cutoff and line_text != person_name and ORPHAN_CJK_RE.match(line_text):
                    orphans.append({"page": p_idx, "text": line_text})

        margin_v = 78.0 if payload["length"] == "2page" else 56.0
        usable_h = h - margin_v
        fill_pct = round(max(0.0, (max_y - (margin_v / 2.0)) / usable_h) * 100.0, 1) if max_y > 0 else 0.0
        page_fills.append(min(fill_pct, 100.0))
        page_texts.append(page.get_text("text"))

    full_text = "\n\n--- PAGE BREAK ---\n\n".join(page_texts)
    doc.close()

    if ats_txt_path is not None:
        ats_txt_path.parent.mkdir(parents=True, exist_ok=True)
        ats_txt_path.write_text(full_text, encoding="utf-8")

    errors = lint_text_guardrails(full_text, payload.get("guardrails", {}), payload["length"])
    warnings: list[str] = []

    if actual_pages != expected_pages:
        errors.append(f"PAGE_COUNT_MISMATCH: expected {expected_pages}, got {actual_pages}")

    # ATS reading order sanity check
    target_role = payload["target_role"]
    compact = re.sub(r"\s+", "", full_text)
    idx_name = compact.find(re.sub(r"\s+", "", person_name))
    idx_role = compact.find(re.sub(r"\s+", "", target_role))
    if not compact or idx_name < 0 or idx_role < 0:
        errors.append("ATS_TEXT: missing name or target role")
    if idx_name < 0 or idx_role < 0 or idx_name > idx_role:
        warnings.append("ATS_ORDER: name/target_role reading order unexpected")

    for i, pct in enumerate(page_fills, 1):
        if pct < 76.0:
            warnings.append(f"LOW_FILL_P{i}: page {i} vertical fill is {pct}% (<76%)")
        elif pct > 98.0:
            warnings.append(f"TIGHT_FILL_P{i}: page {i} vertical fill is {pct}% (>98%)")

    for orph in orphans:
        warnings.append(f"ORPHAN_LINE_P{orph['page']}: '{orph['text']}'")

    size_kb = round(pdf_path.stat().st_size / 1024.0, 1)
    if size_kb > 2500:
        warnings.append(f"LARGE_PDF: {size_kb} KB (>2500 KB)")

    return {
        "file": pdf_path.name,
        "pages": actual_pages,
        "expected_pages": expected_pages,
        "fills_pct": page_fills,
        "size_kb": size_kb,
        "chars": len(full_text),
        "orphans": orphans,
        "errors": errors,
        "warnings": warnings,
        "passed": len(errors) == 0,
    }
