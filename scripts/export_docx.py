"""Generate clean, ATS-friendly editable Word (.docx) resumes with shared content and palette accents."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor

from resume_data import resolve_palette, split_bold_runs


def hex_to_rgb(hex_str: str) -> RGBColor:
    h = hex_str.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def set_run_font(run, size_pt: float, color: RGBColor, bold: bool = False, font_name: str = "微软雅黑"):
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.name = "Segoe UI"
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.rFonts
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font_name)
    rFonts.set(qn("w:ascii"), "Segoe UI")
    rFonts.set(qn("w:hAnsi"), "Segoe UI")


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex.lstrip("#")}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, **edges):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        if side in edges:
            val, sz, color = edges[side]
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color.lstrip("#"))
            tcBorders.append(el)
    tcPr.append(tcBorders)


def set_para_bottom_border(para, color_hex: str, sz: str = "8"):
    pPr = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), color_hex.lstrip("#"))
    pBdr.append(bottom)
    pPr.append(pBdr)


def set_para_left_border_and_bg(para, border_hex: str, bg_hex: str):
    pPr = para._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:space"), "6")
    left.set(qn("w:color"), border_hex.lstrip("#"))
    pBdr.append(left)
    pPr.append(pBdr)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex.lstrip("#")}"/>')
    pPr.append(shd)


def clear_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def add_section_heading(doc: Document, title: str, en_title: str, theme: dict, compact: bool):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6.5 if compact else 10.5)
    p.paragraph_format.space_after = Pt(3.0 if compact else 5.0)
    p.paragraph_format.keep_with_next = True
    bdr_color = theme["hero_bg"] if theme["dark_hero"] else "CBD5E1"
    set_para_bottom_border(p, bdr_color, sz="10" if theme["dark_hero"] else "6")

    if not theme["dark_hero"]:
        r_bar = p.add_run("▎ ")
        set_run_font(r_bar, 9.2 if compact else 10.5, theme["accent_rgb"], bold=True)
    r_cn = p.add_run(title + "  ")
    set_run_font(r_cn, 9.5 if compact else 10.8, theme["ink_rgb"], bold=True)
    if theme["locale"] not in ("zh-CN", "ko"):
        return
    r_en = p.add_run(en_title.upper())
    set_run_font(r_en, 7.2 if compact else 7.8, theme["accent_rgb"] if theme["dark_hero"] else theme["muted_rgb"], bold=theme["dark_hero"])


def add_bullet(doc: Document, head: str, raw_body: str, theme: dict, compact: bool, shaded: bool = False):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Mm(3.8)
    p.paragraph_format.first_line_indent = Mm(-3.8)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.6 if compact else 4.5)
    p.paragraph_format.line_spacing = 1.32 if compact else 1.48
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    if shaded:
        set_para_left_border_and_bg(p, theme["accent_hex"], theme["spotlight_bg"])

    sz = 8.4 if compact else 9.5
    r_dot = p.add_run("▪ " if theme["dark_hero"] else "• ")
    set_run_font(r_dot, sz, theme["accent_rgb"], bold=True)

    r_head = p.add_run(head + theme["labels"]["separator"])
    set_run_font(r_head, sz, theme["ink_rgb"], bold=True)

    for seg, is_bold in split_bold_runs(raw_body):
        r = p.add_run(seg)
        set_run_font(r, sz, theme["ink_rgb"] if is_bold else theme["body_rgb"], bold=is_bold)


def export_docx(payload: dict[str, Any], style: str, palette_name: str, out_path: Path) -> Path:
    pal = resolve_palette(style, palette_name)
    theme = {
        "locale": payload["locale"],
        "labels": payload["labels"],
        "accent_hex": pal["accent"].lstrip("#"),
        "accent_rgb": hex_to_rgb(pal["accent"]),
        "hero_bg": pal["hero_bg"].lstrip("#"),
        "hero_role_rgb": hex_to_rgb(pal["hero_role"]),
        "surface_hex": pal["surface"].lstrip("#"),
        "spotlight_bg": pal["spotlight_bg"].lstrip("#"),
        "ink_rgb": RGBColor(0x0F, 0x17, 0x2A),
        "body_rgb": RGBColor(0x33, 0x41, 0x55) if style == "data_dashboard" else RGBColor(0x27, 0x27, 0x2A),
        "muted_rgb": RGBColor(0x64, 0x74, 0x8B),
        "dark_hero": style == "data_dashboard",
    }

    compact = payload["length"] == "1page"
    person = payload["person"]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(9.5 if compact else 13.0)
    sec.bottom_margin = Mm(9.5 if compact else 13.0)
    sec.left_margin = Mm(12.5 if compact else 14.5)
    sec.right_margin = Mm(12.5 if compact else 14.5)

    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    clear_table_borders(htbl)
    c_left, c_right = htbl.rows[0].cells
    c_left.width = Mm(104)
    c_right.width = Mm(78)

    if theme["dark_hero"]:
        set_cell_shading(c_left, theme["hero_bg"])
        set_cell_shading(c_right, theme["hero_bg"])
        set_cell_margins(c_left, top=110 if compact else 150, bottom=100 if compact else 140, left=160, right=60)
        set_cell_margins(c_right, top=110 if compact else 150, bottom=100 if compact else 140, left=60, right=160)
        name_color = RGBColor(0xFF, 0xFF, 0xFF)
        role_color = theme["hero_role_rgb"]
        meta_color = RGBColor(0xE2, 0xE8, 0xF0)
    else:
        set_cell_margins(c_left, top=0, bottom=90, left=0, right=60)
        set_cell_margins(c_right, top=0, bottom=90, left=60, right=0)
        set_cell_borders(c_left, bottom=("single", "14", theme["accent_hex"]))
        set_cell_borders(c_right, bottom=("single", "14", theme["accent_hex"]))
        name_color = theme["ink_rgb"]
        role_color = theme["accent_rgb"]
        meta_color = theme["muted_rgb"]

    p_name = c_left.paragraphs[0]
    p_name.paragraph_format.space_after = Pt(2)
    r_n = p_name.add_run(person["name"])
    set_run_font(r_n, 17 if compact else 20, name_color, bold=True)

    p_tgt = c_left.add_paragraph()
    p_tgt.paragraph_format.space_after = Pt(0)
    r_t = p_tgt.add_run(payload["target_role"])
    set_run_font(r_t, 9.2 if compact else 10.4, role_color, bold=True)

    meta1_parts = [str(person[k]) for k in ("phone", "email") if person.get(k)]
    meta1_parts.extend(str(person[k]) for k in ("location", "website") if person.get(k))
    p_m1 = c_right.paragraphs[0]
    p_m1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_m1.paragraph_format.space_after = Pt(1.5)
    set_run_font(p_m1.add_run("  |  ".join(meta1_parts)), 7.6 if compact else 8.2, meta_color)

    meta2_parts = []
    if person.get("age"):
        meta2_parts.append(str(person["age"]))
    if person.get("experience_years"):
        meta2_parts.append(str(person["experience_years"]))
    if meta2_parts:
        p_m2 = c_right.add_paragraph()
        p_m2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_m2.paragraph_format.space_after = Pt(1.5)
        set_run_font(p_m2.add_run("  |  ".join(meta2_parts)), 7.6 if compact else 8.2, meta_color)

    if payload.get("education_position", "header") == "header" and person.get("education"):
        p_m3 = c_right.add_paragraph()
        p_m3.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_m3.paragraph_format.space_after = Pt(0)
        set_run_font(p_m3.add_run(person["education"]["summary"]), 7.5 if compact else 8.0, meta_color)

    if not theme["dark_hero"]:
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(2)
        sp.paragraph_format.space_after = Pt(2)

    # Contextual Lead Intro (for kr_toss or when lead_intro is set & KPI cards are off)
    if payload.get("lead_intro_raw") and (style == "kr_toss" or not payload.get("show_kpis")):
        p_lead = doc.add_paragraph()
        p_lead.paragraph_format.space_before = Pt(2)
        p_lead.paragraph_format.space_after = Pt(4 if compact else 6)
        p_lead.paragraph_format.line_spacing = 1.32 if compact else 1.46
        p_lead.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        set_para_left_border_and_bg(p_lead, theme["accent_hex"], theme["surface_hex"])
        for seg, is_bold in split_bold_runs(payload["lead_intro_raw"]):
            set_run_font(p_lead.add_run(seg), 8.4 if compact else 9.3, theme["accent_rgb"] if is_bold else theme["body_rgb"], bold=is_bold)

    # Optional KPI Strip
    kpis = payload.get("kpis", [])
    if payload.get("show_kpis") and kpis:
        ktbl = doc.add_table(rows=1, cols=len(kpis))
        ktbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        clear_table_borders(ktbl)
        for idx, k in enumerate(kpis):
            cell = ktbl.rows[0].cells[idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_shading(cell, theme["surface_hex"])
            set_cell_margins(cell, top=60 if compact else 90, bottom=60 if compact else 90, left=85, right=85)
            set_cell_borders(
                cell,
                top=("none" if theme["dark_hero"] else "single", "4", "E2E8F0"),
                bottom=("single", "6", "CBD5E1"),
                left=("single", "4", "E2E8F0") if idx > 0 or theme["dark_hero"] else ("none", "0", "FFFFFF"),
                right=("single", "4", "E2E8F0") if idx < len(kpis) - 1 or theme["dark_hero"] else ("none", "0", "FFFFFF"),
            )
            p_v = cell.paragraphs[0]
            p_v.paragraph_format.space_after = Pt(1)
            val_color = theme["accent_rgb"] if (not theme["dark_hero"] or idx < 2) else theme["ink_rgb"]
            set_run_font(p_v.add_run(str(k["value"])), 10.6 if compact else 11.8, val_color, bold=True)
            if k.get("unit"):
                set_run_font(p_v.add_run(k["unit"]), 7.2 if compact else 7.8, theme["muted_rgb"])

            p_l = cell.add_paragraph()
            p_l.paragraph_format.space_after = Pt(0 if compact else 1.5)
            set_run_font(p_l.add_run(k["label"]), 7.4 if compact else 8.0, theme["ink_rgb"], bold=True)

            if not compact and k.get("sublabel"):
                p_s = cell.add_paragraph()
                p_s.paragraph_format.space_after = Pt(0)
                set_run_font(p_s.add_run(k["sublabel"]), 6.6, theme["muted_rgb"])

    # Summary
    if payload.get("summary"):
        add_section_heading(doc, payload["labels"]["summary"], "Core Pillars" if theme["dark_hero"] else "Executive Summary", theme, compact)
        if theme["dark_hero"]:
            items = payload["summary"]
            rows_cnt = (len(items) + 1) // 2
            ptbl = doc.add_table(rows=rows_cnt, cols=2)
            ptbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            clear_table_borders(ptbl)
            for idx, item in enumerate(items):
                r_i, c_i = divmod(idx, 2)
                cell = ptbl.rows[r_i].cells[c_i]
                cell.width = Mm(91)
                set_cell_margins(cell, top=40, bottom=65 if not compact else 40, left=100, right=100)
                set_cell_borders(cell, left=("single", "14", theme["accent_hex"]))
                p_h = cell.paragraphs[0]
                p_h.paragraph_format.space_after = Pt(2)
                set_run_font(p_h.add_run(f"0{idx + 1}  "), 8.2 if compact else 8.8, theme["accent_rgb"], bold=True)
                set_run_font(p_h.add_run(item["head"]), 8.6 if compact else 9.4, theme["ink_rgb"], bold=True)

                p_b = cell.add_paragraph()
                p_b.paragraph_format.space_after = Pt(0)
                p_b.paragraph_format.line_spacing = 1.28 if compact else 1.42
                p_b.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                for seg, is_bold in split_bold_runs(item["raw_body"]):
                    set_run_font(p_b.add_run(seg), 8.1 if compact else 8.9, theme["ink_rgb"] if is_bold else theme["body_rgb"], bold=is_bold)
        else:
            for item in payload["summary"]:
                add_bullet(doc, item["head"], item["raw_body"], theme, compact)

    # Experience
    add_section_heading(doc, payload["labels"]["experience"], "Experience Track" if theme["dark_hero"] else "Professional Experience", theme, compact)
    for r_idx, role in enumerate(payload["roles"]):
        rtbl = doc.add_table(rows=1, cols=2)
        rtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        clear_table_borders(rtbl)
        rc_l, rc_r = rtbl.rows[0].cells
        rc_l.width = Mm(138)
        rc_r.width = Mm(44)
        set_cell_margins(rc_l, top=20, bottom=35, left=0, right=40)
        set_cell_margins(rc_r, top=20, bottom=35, left=40, right=0)
        set_cell_borders(rc_l, bottom=("single", "4", "E2E8F0"))
        set_cell_borders(rc_r, bottom=("single", "4", "E2E8F0"))

        p_rl = rc_l.paragraphs[0]
        p_rl.paragraph_format.space_after = Pt(1 if (not compact and role.get("scope_tag")) else 0)
        p_rl.paragraph_format.keep_with_next = True
        set_run_font(p_rl.add_run(f"{role['company']}  |  {role['title']}"), 8.8 if compact else 10.0, theme["ink_rgb"], bold=True)

        if not compact and role.get("scope_tag"):
            p_sc = rc_l.add_paragraph()
            p_sc.paragraph_format.space_after = Pt(0)
            p_sc.paragraph_format.keep_with_next = True
            set_run_font(p_sc.add_run(role["scope_tag"]), 7.4, theme["accent_rgb"] if theme["dark_hero"] else theme["muted_rgb"])

        p_rr = rc_r.paragraphs[0]
        p_rr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_rr.paragraph_format.space_after = Pt(0)
        p_rr.paragraph_format.keep_with_next = True
        set_run_font(p_rr.add_run(role["period"]), 7.8 if compact else 8.6, theme["muted_rgb"], bold=theme["dark_hero"])

        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_before = Pt(0)
        p_sp.paragraph_format.space_after = Pt(2 if compact else 3.5)

        for b in role["bullets"]:
            add_bullet(doc, b["head"], b["raw_body"], theme, compact)

        if r_idx < len(payload["roles"]) - 1:
            p_gap = doc.add_paragraph()
            p_gap.paragraph_format.space_before = Pt(0)
            p_gap.paragraph_format.space_after = Pt(3 if compact else 5.5)

    # Pluggable Spotlight Section
    spot = payload.get("spotlight", {})
    if spot.get("enabled") and spot.get("bullets"):
        add_section_heading(doc, spot["title"], spot["en_title"], theme, compact)
        for item in spot["bullets"]:
            add_bullet(doc, item["head"], item["raw_body"], theme, compact, shaded=True)

    # Optional bottom education
    if payload.get("education_position") == "bottom" and person.get("education"):
        add_section_heading(doc, payload["labels"]["education"], "Education", theme, compact)
        p_ed = doc.add_paragraph()
        p_ed.paragraph_format.space_after = Pt(2)
        edu = person["education"]
        set_run_font(p_ed.add_run(edu["summary"]), 8.5 if compact else 9.3, theme["body_rgb"])

    # Honors
    honors = payload.get("honors", {})
    if honors.get("enabled"):
        add_section_heading(doc, honors["title"], honors["en_title"], theme, compact)
        if compact:
            p_h = doc.add_paragraph()
            p_h.paragraph_format.space_after = Pt(0)
            p_h.paragraph_format.line_spacing = 1.35
            set_run_font(p_h.add_run(honors["one_page_line"]), 8.2, theme["body_rgb"])
        else:
            for item in honors["items"]:
                add_bullet(doc, item["head"], item["raw_body"], theme, compact)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    east_asia = {"ko": "Malgun Gothic", "ja": "Yu Gothic"}.get(payload["locale"])
    if east_asia or style == "na_serif":
        for fonts in doc.element.xpath("//w:rFonts"):
            if east_asia:
                fonts.set(qn("w:eastAsia"), east_asia)
            if style == "na_serif":
                for attr in ("w:ascii", "w:hAnsi"):
                    fonts.set(qn(attr), "Times New Roman")
    doc.save(str(out_path))
    return out_path
