"""Load canonical master profile + variant YAML and assemble normalized resume payloads."""
from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path
from typing import Any


BOLD_RE = re.compile(r"\*\*(.+?)\*\*")

PALETTES: dict[str, dict[str, str]] = {
    "slate": {
        "name": "slate",
        "accent": "#1E3A5F",
        "accent_soft": "#3B5984",
        "hero_bg": "#0F172A",
        "hero_role": "#93C5FD",
        "surface": "#F8FAFC",
        "spotlight_bg": "#F8FAFC",
    },
    "teal": {
        "name": "teal",
        "accent": "#0F766E",
        "accent_soft": "#14B8A6",
        "hero_bg": "#0F172A",
        "hero_role": "#5EEAD4",
        "surface": "#F8FAFC",
        "spotlight_bg": "#F0FDFA",
    },
    "cobalt": {
        "name": "cobalt",
        "accent": "#2563EB",
        "accent_soft": "#3B82F6",
        "hero_bg": "#191F28",
        "hero_role": "#93C5FD",
        "surface": "#F9FAFB",
        "spotlight_bg": "#EFF6FF",
    },
    "mono": {
        "name": "mono",
        "accent": "#18181B",
        "accent_soft": "#52525B",
        "hero_bg": "#18181B",
        "hero_role": "#E4E4E7",
        "surface": "#FAFAFA",
        "spotlight_bg": "#F4F4F5",
    },
    "burgundy": {
        "name": "burgundy",
        "accent": "#881337",
        "accent_soft": "#BE123C",
        "hero_bg": "#1F1218",
        "hero_role": "#FECDD3",
        "surface": "#FAF8F7",
        "spotlight_bg": "#FFF1F2",
    },
}

DEFAULT_STYLE_PALETTE = {
    "na_serif": "mono",
    "jp_shokumu": "mono",
    "kr_toss": "cobalt",
    "tech_minimal": "slate",
    "data_dashboard": "teal",
}


# Short section labels only. Narrative and achievements always come from YAML.
LABELS = {
    "zh-CN": ("核心优势", "核心工作经历", "教育背景", "："),
    "en-US": ("Summary", "Experience", "Education", ". "),
    "pt-BR": ("Perfil profissional", "Experiência profissional", "Formação acadêmica", ". "),
    "ja": ("職務要約", "職務経歴", "学歴", "："),
    "ko": ("핵심 역량", "경력 사항", "학력", " · "),
}


def resolve_palette(style: str, palette_name: str = "auto") -> dict[str, str]:
    key = DEFAULT_STYLE_PALETTE.get(style, "slate") if palette_name == "auto" else palette_name
    if key not in PALETTES:
        raise ValueError(f"Unknown palette '{key}'. Expected one of: {', '.join(PALETTES)}")
    return PALETTES[key]


def md_to_html(text: str) -> str:
    escaped = html.escape(text, quote=False)
    return BOLD_RE.sub(r'<strong class="metric">\1</strong>', escaped)


def strip_md(text: str) -> str:
    return BOLD_RE.sub(r"\1", text)


def split_bold_runs(text: str) -> list[tuple[str, bool]]:
    runs: list[tuple[str, bool]] = []
    pos = 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            runs.append((text[pos : m.start()], False))
        runs.append((m.group(1), True))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], False))
    return runs


def _resolve_profile_path(variant_path: Path, profile_ref: str, data_dir: Path | None) -> Path:
    ref = Path(profile_ref)
    if ref.is_absolute():
        return ref
    candidates = []
    if data_dir:
        candidates.append(data_dir / "profiles" / ref)
        candidates.append(data_dir / ref)
    candidates.append(variant_path.parent.parent / "profiles" / ref)
    candidates.append(variant_path.parent / ref)
    for c in candidates:
        if c.exists():
            return c.resolve()
    raise FileNotFoundError(f"Master profile '{profile_ref}' not found in: {[str(c) for c in candidates]}")


def read_yaml(path: Path):
    """Reject ambiguous mappings instead of losing the earlier entry."""
    import yaml

    class UniqueLoader(yaml.SafeLoader):
        def construct_mapping(self, node, deep=False):
            seen = set()
            for key, _ in node.value:
                if key.tag == "tag:yaml.org,2002:merge":
                    continue
                name = self.construct_object(key, deep=deep)
                if not isinstance(name, (str, int, float)) or name in seen:
                    raise ValueError(f"Invalid or duplicate key at line {key.start_mark.line + 1}")
                seen.add(name)
            return super().construct_mapping(node, deep=deep)

    try:
        return yaml.load(path.read_text(encoding="utf-8-sig"), Loader=UniqueLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"Invalid YAML in {path.name}") from exc


def assemble_resume(
    variant_path: Path,
    length: str = "2page",
    data_dir: Path | None = None,
) -> dict[str, Any]:
    if length not in ("2page", "1page"):
        raise ValueError(f"Unsupported length: {length}. Expected '2page' or '1page'.")

    variant_path = variant_path.resolve()
    variant = read_yaml(variant_path)
    if not isinstance(variant, dict) or not isinstance(variant.get("profile"), str) or not variant["profile"].strip():
        raise ValueError("Variant must specify a profile")
    for field in ("variant_id", "target_role"):
        if not isinstance(variant.get(field), str) or not variant[field].strip():
            raise ValueError(f"Variant must specify {field}")
    stem = variant.get("output_basename")
    if (not isinstance(stem, str) or not stem.strip() or stem.endswith((" ", "."))
            or re.search(r'[<>:"/\\|?*\x00-\x1f]', stem)
            or re.match(r"(?i)^(con|nul|prn|aux|com[1-9]|lpt[1-9])(\.|$)", stem)):
        raise ValueError("output_basename must be a valid file stem without a directory")
    profile_path = _resolve_profile_path(variant_path, variant["profile"], data_dir)
    master = read_yaml(profile_path)

    person = master.get("person") if isinstance(master, dict) else None
    if not isinstance(person, dict) or not isinstance(person.get("name"), str) or not person["name"].strip():
        raise ValueError("Profile must specify person.name")
    locale = variant.get("locale", master.get("locale", "zh-CN"))
    if locale not in LABELS:
        raise ValueError(f"Unsupported locale: {locale}")
    labels = dict(zip(("summary", "experience", "education", "separator"), LABELS[locale]))
    if person.get("education"):
        edu = person["education"]
        edu["summary"] = edu.get("summary") or " · ".join(
            str(edu[k]) for k in ("school", "major", "degree", "period") if edu.get(k)
        )
    layout_cfg = master.get("layout", {})
    # Default False: never force context-free header KPI cards unless explicitly opted in
    show_kpis = variant.get("show_kpis", layout_cfg.get("show_kpis", False))
    education_position = variant.get("education_position", layout_cfg.get("education_position", "header"))

    # 1. KPIs
    kpi_bank = master.get("kpi_bank", {})
    kpi_keys = variant.get("kpis", list(kpi_bank.keys())[:4])
    if not isinstance(show_kpis, bool) or education_position not in ("header", "bottom"):
        raise ValueError("Expected boolean show_kpis and header or bottom education_position")
    if show_kpis and (not isinstance(kpi_keys, list) or any(k not in kpi_bank for k in kpi_keys)):
        raise ValueError("kpis must list existing kpi_bank keys")
    kpis = [kpi_bank[k] for k in kpi_keys] if show_kpis else []

    # 2. Summary
    raw_summary = variant.get("summary", [])
    summary_items = []
    if length == "1page":
        for item in raw_summary:
            if "one_page" in item:
                summary_items.append({
                    "head": item["head"],
                    "body": md_to_html(item["one_page"]),
                    "raw_body": item["one_page"],
                })
        if not summary_items:
            for item in raw_summary[:2]:
                summary_items.append({
                    "head": item["head"],
                    "body": md_to_html(item["body"]),
                    "raw_body": item["body"],
                })
    else:
        for item in raw_summary:
            summary_items.append({
                "head": item["head"],
                "body": md_to_html(item["body"]),
                "raw_body": item["body"],
            })

    # 3. Roles
    overrides = variant.get("role_overrides", {})
    one_page_filter = variant.get("one_page_role_bullets", {})
    role_ids = [r["id"] for r in master.get("roles", [])]
    if len(role_ids) != len(set(role_ids)) or (overrides.keys() | one_page_filter.keys()) - set(role_ids):
        raise ValueError("Duplicate or unknown role id")
    roles = []
    for base_role in master.get("roles", []):
        rid = base_role["id"]
        ov = overrides.get(rid, {})
        role_bullets_src = ov.get("bullets", base_role.get("bullets", []))

        if length == "1page":
            allowed_ids = one_page_filter.get(rid)
            if allowed_ids is not None:
                by_id = {b["id"]: b for b in role_bullets_src}
                if (not isinstance(allowed_ids, list) or len(by_id) != len(role_bullets_src)
                        or any(bid not in by_id for bid in allowed_ids)):
                    raise ValueError(f"Duplicate or unknown bullet id for {rid}")
                chosen = [by_id[bid] for bid in allowed_ids]
            else:
                chosen = role_bullets_src[:2]
            bullets = []
            for b in chosen:
                txt = b.get("one_page_body", b["body"])
                bullets.append({
                    "head": b["head"],
                    "body": md_to_html(txt),
                    "raw_body": txt,
                })
        else:
            bullets = [
                {
                    "head": b["head"],
                    "body": md_to_html(b["body"]),
                    "raw_body": b["body"],
                }
                for b in role_bullets_src
            ]

        raw_outcomes = ov.get("outcomes", base_role.get("outcomes"))
        if raw_outcomes:
            outcomes_html = [md_to_html(o) for o in (raw_outcomes[:3] if length == "1page" else raw_outcomes)]
        else:
            outcomes_html = [md_to_html(b["head"]) for b in bullets]

        roles.append({
            "id": rid,
            "company": ov.get("company", base_role["company"]),
            "title": ov.get("title", base_role["title"]),
            "period": ov.get("period", base_role["period"]),
            "scope_tag": ov.get("scope_tag", base_role.get("scope_tag", "")),
            "overview_summary": " · ".join(b["head"] for b in bullets[:2]),
            "bullets": bullets,
            "outcomes": outcomes_html,
        })

    # 4. Generic Spotlight Section (backward compatible with legacy ai_section / ai_case)
    spot_master = master.get("spotlight") or master.get("ai_section") or {}
    spot_enabled = variant.get("spotlight_enabled", spot_master.get("enabled", True))
    spot_bullets = []
    if spot_enabled:
        common_items = spot_master.get("common_items")
        if common_items is None and spot_master.get("personal_common"):
            common_items = [spot_master["personal_common"]]
        for item in common_items or []:
            txt = item.get("one_page_body", item["body"]) if length == "1page" else item["body"]
            spot_bullets.append({
                "head": item["head"],
                "body": md_to_html(txt),
                "raw_body": txt,
            })

        variant_spot = variant.get("spotlight_items")
        if variant_spot is None and variant.get("ai_case"):
            variant_spot = [variant["ai_case"]]
        for item in variant_spot or []:
            txt = item.get("one_page_body", item["body"]) if length == "1page" else item["body"]
            spot_bullets.append({
                "head": item["head"],
                "body": md_to_html(txt),
                "raw_body": txt,
            })

    spotlight = {
        "enabled": bool(spot_enabled and spot_bullets),
        "title": variant.get("spotlight_title", variant.get("ai_section_title", spot_master.get("title", "代表专题与工具实践"))),
        "en_title": variant.get("spotlight_en_title", spot_master.get("en_title", "Spotlight & Practice")),
        "bullets": spot_bullets,
    }

    # 5. Honors
    honors_master = master.get("honors", {})
    honors_enabled = variant.get("honors_enabled", honors_master.get("enabled", True))
    h_prof = variant.get("honors_profile", "default")
    raw_h_items = (
        honors_master.get(f"items_{h_prof}")
        or honors_master.get("items_default")
        or honors_master.get("items_tech")
        or honors_master.get("items")
        or []
    )
    one_page_h = (
        honors_master.get(f"one_page_line_{h_prof}")
        or honors_master.get("one_page_line_default")
        or honors_master.get("one_page_line_tech")
        or honors_master.get("one_page_line")
        or ""
    )
    if honors_enabled and not one_page_h:
        one_page_h = " · ".join(strip_md(it["body"]) for it in raw_h_items)
    if honors_enabled and not raw_h_items and one_page_h:
        raw_h_items = [{"head": honors_master.get("title", "Honors"), "body": one_page_h}]
    honors = {
        "enabled": bool(honors_enabled and (raw_h_items or one_page_h)),
        "title": honors_master.get("title", "荣誉与认可"),
        "en_title": honors_master.get("en_title", "Honors & Recognition"),
        "items": [
            {
                "head": it["head"],
                "body": md_to_html(it["body"]),
                "raw_body": it["body"],
            }
            for it in raw_h_items
        ],
        "one_page_line": one_page_h,
    }

    raw_lead = variant.get("lead_intro", "")
    lead_intro_html = md_to_html(raw_lead) if raw_lead else ""

    return {
        "locale": locale,
        "labels": labels,
        "variant_id": variant["variant_id"],
        "output_basename": variant["output_basename"],
        "target_role": variant["target_role"],
        "target_company": variant.get("target_company", ""),
        "length": length,
        "generated_month": datetime.now().strftime("%Y年%m月"),
        "show_kpis": bool(show_kpis and kpis),
        "education_position": education_position,
        "lead_intro": lead_intro_html,
        "lead_intro_raw": raw_lead,
        "person": master["person"],
        "kpis": kpis,
        "summary": summary_items,
        "roles": roles,
        "spotlight": spotlight,
        "honors": honors,
        "guardrails": master.get("guardrails", {}),
        "interview_notes": variant.get("interview_notes") or {},
    }
