"""Resume Studio CLI v1.0: init, import-job-radar, and Auto-Fit multi-style PDF/DOCX builder."""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from interview_prep import generate_interview_card, render_card_html
from lint_resume import inspect_pdf
from resume_data import PALETTES, assemble_resume, resolve_palette

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
EXAMPLES_DIR = SKILL_ROOT / "examples"

STYLE_LABELS = {
    "na_serif": "北美黑白衬线风",
    "jp_shokumu": "日式职务经历书风",
    "kr_toss": "韩系Toss科技风",
    "tech_minimal": "科技极简风",
    "data_dashboard": "数据看板风",
}


def find_browser() -> Path:
    env_browser = os.environ.get("RESUME_STUDIO_BROWSER")
    if env_browser:
        path = Path(env_browser.strip('"')).expanduser()
        if not path.is_file():
            raise FileNotFoundError("Invalid RESUME_STUDIO_BROWSER executable")
        return path.resolve()

    sys_name = platform.system().lower()
    candidates: list[Path] = []
    if sys_name == "windows":
        candidates = [
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
            Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        ]
        if os.environ.get("LOCALAPPDATA"):
            candidates.append(Path(os.environ["LOCALAPPDATA"]) / "Google/Chrome/Application/chrome.exe")
    elif sys_name == "darwin":
        candidates = [
            Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
            Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"),
            Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        ]
    else:
        for cmd in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            found = shutil.which(cmd)
            if found:
                candidates.append(Path(found))

    for p in candidates:
        if p.is_file():
            return p
    raise FileNotFoundError(
        "No Chromium/Edge/Chrome binary found for headless PDF printing. "
        "Set RESUME_STUDIO_BROWSER=/path/to/chrome or install Edge/Chrome."
    )


def build_font_face_css() -> str:
    """Detect best available local CJK + Latin fonts across Windows/macOS/Linux."""
    rules: list[str] = []
    sys_name = platform.system().lower()

    if sys_name == "windows":
        fonts_dir = Path(r"C:\Windows\Fonts")
        cjk_vf = fonts_dir / "NotoSansSC-VF.ttf"
        if cjk_vf.exists():
            rules.append(
                f'@font-face {{ font-family: "ResumeSans"; src: url("{cjk_vf.as_uri()}") format("truetype"); font-weight: 100 900; font-style: normal; }}'
            )
        else:
            for fname, weight in (("msyh.ttc", 400), ("msyhbd.ttc", 700)):
                fp = fonts_dir / fname
                if fp.exists():
                    rules.append(
                        f'@font-face {{ font-family: "ResumeSans"; src: url("{fp.as_uri()}"); font-weight: {weight}; font-style: normal; }}'
                    )
        for fname, weight in (("NotoSans-Regular.ttf", 400), ("NotoSans-Bold.ttf", 700)):
            fp = fonts_dir / fname
            if fp.exists():
                rules.append(
                    f'@font-face {{ font-family: "ResumeLatin"; src: url("{fp.as_uri()}") format("truetype"); font-weight: {weight}; font-style: normal; }}'
                )
        serif_vf = fonts_dir / "NotoSerifSC-VF.ttf"
        if serif_vf.exists():
            rules.append(
                f'@font-face {{ font-family: "ResumeSerif"; src: url("{serif_vf.as_uri()}") format("truetype"); font-weight: 100 900; font-style: normal; }}'
            )
        for fname, weight, fstyle in (
            ("NotoSerif-Regular.ttf", 400, "normal"),
            ("NotoSerif-Bold.ttf", 700, "normal"),
            ("NotoSerif-Italic.ttf", 400, "italic"),
        ):
            fp = fonts_dir / fname
            if fp.exists():
                rules.append(
                    f'@font-face {{ font-family: "ResumeSerifLatin"; src: url("{fp.as_uri()}") format("truetype"); font-weight: {weight}; font-style: {fstyle}; }}'
                )
    elif sys_name == "linux":
        for p in (
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc"),
        ):
            if p.exists():
                rules.append(
                    f'@font-face {{ font-family: "ResumeSans"; src: url("{p.as_uri()}"); font-weight: 100 900; font-style: normal; }}'
                )
                break
    # macOS uses system PingFang SC cleanly via CSS fallback without needing explicit @font-face
    return "\n  ".join(rules)


def render_html(
    payload: dict[str, Any],
    style: str,
    palette_name: str,
    density: float,
    font_face_css: str,
    html_out: Path,
) -> Path:
    from jinja2 import Environment, FileSystemLoader
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR / style)),
        autoescape=True,
    )
    env.policies["json.dumps_kwargs"] = {"ensure_ascii": False}
    tpl = env.get_template("resume.html.j2")
    palette = resolve_palette(style, palette_name)
    rendered = tpl.render(
        **payload,
        palette=palette,
        density=round(density, 4),
        font_face_css=font_face_css,
    )
    html_out.parent.mkdir(parents=True, exist_ok=True)
    html_out.write_text(rendered, encoding="utf-8")
    return html_out


def html_to_pdf(browser: Path, html_path: Path, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    import pymupdf as fitz

    # Use an isolated browser profile and a unique file for each print attempt.
    with tempfile.TemporaryDirectory(prefix="resume-print-", dir=pdf_path.parent,
                                     ignore_cleanup_errors=True) as temp:
        raw = Path(temp).resolve() / "print.pdf"
        cmd = [
            str(browser), "--headless=new", "--disable-gpu", "--no-first-run",
            "--disable-background-networking", "--no-default-browser-check",
            f"--user-data-dir={raw.parent / 'browser'}", "--no-pdf-header-footer",
            f"--print-to-pdf={raw}", html_path.resolve().as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, timeout=60)
        if proc.returncode or not raw.is_file() or not raw.stat().st_size:
            detail = proc.stderr.decode("utf-8", "replace")[-500:]
            raise RuntimeError(f"Browser PDF print failed ({proc.returncode}): {detail}")
        result = raw.with_name("result.pdf")
        with fitz.open(raw) as doc:
            doc.subset_fonts()
            doc.save(result, garbage=4, deflate=True)
        result.replace(pdf_path)


def render_previews(pdf_path: Path, preview_dir: Path, dpi: int = 150) -> list[Path]:
    import pymupdf as fitz
    preview_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale preview pages from earlier runs (e.g. if an earlier build spilled to p3)
    prefix = pdf_path.stem + "_p"
    for old in preview_dir.glob("*.png"):
        if old.stem.startswith(prefix) and old.stem[len(prefix):].isdigit():
            old.unlink(missing_ok=True)
    doc = fitz.open(str(pdf_path))
    outs: list[Path] = []
    for idx, page in enumerate(doc, 1):
        pix = page.get_pixmap(dpi=dpi)
        out_png = preview_dir / f"{pdf_path.stem}_p{idx}.png"
        out_png.write_bytes(pix.tobytes("png"))
        outs.append(out_png)
    doc.close()
    return outs


def render_pdf_with_autofit(
    browser: Path,
    payload: dict[str, Any],
    style: str,
    palette_name: str,
    font_face_css: str,
    html_path: Path,
    pdf_path: Path,
    ats_txt_path: Path,
    auto_fit: bool,
    max_iters: int = 6,
) -> tuple[dict[str, Any], float]:
    density = 1.0
    if auto_fit:
        if payload["length"] == "2page":
            density = 1.14 if style == "jp_shokumu" else 1.15
        elif style == "jp_shokumu":
            density = 1.14
        else:
            density = 1.08
    expected_pages = 2 if payload["length"] == "2page" else 1
    qa: dict[str, Any] = {}
    best_valid: tuple[float, float, dict[str, Any]] | None = None  # (score, density, qa)

    attempted = set()
    lower, upper = 0.86, 1.22
    for step in range(max_iters if auto_fit else 1):
        if density in attempted:
            density = last_density
            break
        attempted.add(density)
        last_density = density
        render_html(payload, style, palette_name, density, font_face_css, html_path)
        html_to_pdf(browser, html_path, pdf_path)
        qa = inspect_pdf(pdf_path, payload, ats_txt_path=ats_txt_path)

        actual_pages = qa["pages"]
        fills = qa["fills_pct"]
        min_fill = min(fills) if fills else 0.0
        max_fill = max(fills) if fills else 0.0

        if actual_pages == expected_pages:
            # Prefer higher min_fill as long as max_fill stays <= 97.5
            score = min_fill - max(0.0, max_fill - 96.8) * 3.0 - len(qa["orphans"]) * 2 - 200 * len(qa["errors"])
            if best_valid is None or score > best_valid[0]:
                best_valid = (score, density, qa)

        if not auto_fit:
            break

        # Convergence condition: exact page count AND well-balanced fills
        if actual_pages == expected_pages and min_fill >= 84 and max_fill <= 96.8 and not qa["errors"]:
            break

        if step == max_iters - 1:
            break

        if actual_pages > expected_pages or (actual_pages == expected_pages and max_fill > 96.8):
            upper = density
        else:
            lower = density
        density = round((lower + upper) / 2, 4)

    # Keep the best measured layout, including when several densities fit.
    if auto_fit and best_valid is not None and best_valid[1] != density:
        _, best_d, _ = best_valid
        density = best_d
        render_html(payload, style, palette_name, density, font_face_css, html_path)
        html_to_pdf(browser, html_path, pdf_path)
        qa = inspect_pdf(pdf_path, payload, ats_txt_path=ats_txt_path)

    return qa, density


def cmd_init(args: argparse.Namespace) -> int:
    data_dir = Path(args.data_dir).resolve()
    for sub in ("profiles", "variants", "output"):
        (data_dir / sub).mkdir(parents=True, exist_ok=True)
    if args.with_demo:
        for example in sorted(EXAMPLES_DIR.glob("*_*.yaml")):
            filename = example.name
            folder = "profiles" if filename.endswith("_profile.yaml") else "variants"
            dest = data_dir / folder / filename
            if not dest.exists():
                shutil.copy2(EXAMPLES_DIR / filename, dest)
        print(f"Initialized {data_dir} with fictional profiles and variants.")
    else:
        print(f"Initialized empty resume-studio data directory at {data_dir}.")
    return 0


def check_version(bundle):
    # Legacy lists and unversioned dictionaries remain valid.
    if isinstance(bundle, dict) and "schema_version" in bundle:
        version = bundle["schema_version"]
        if type(version) is not int or version != 1:
            raise ValueError("Unsupported job-radar schema_version")


def cmd_import_job_radar(args: argparse.Namespace) -> int:
    nom_path = Path(args.nominations).resolve()
    nominations = json.loads(nom_path.read_text(encoding="utf-8-sig"))
    check_version(nominations)
    if isinstance(nominations, dict):
        nominations = nominations.get("candidates", nominations.get("items", nominations.get("nominations")))
    if not isinstance(nominations, list):
        raise ValueError("Expected a nominations list or candidates array")

    def job_key(item):
        return item.get("job_key") or item.get("key") or f"{item.get('company', '')}::{item.get('source_job_id', '')}"

    judgments_map: dict[str, dict[str, Any]] = {}
    if args.judgments:
        jud_path = Path(args.judgments).resolve()
        j_data = json.loads(jud_path.read_text(encoding="utf-8-sig"))
        check_version(j_data)
        if isinstance(j_data, dict):
            j_data = j_data.get("judgments", j_data)
        if isinstance(j_data, list):
            judgments_map = {job_key(item): item for item in j_data}
        elif isinstance(j_data, dict):
            judgments_map = j_data
        else:
            raise ValueError("Invalid judgments format")

    q = (args.query or "").casefold()
    matches = []
    for item in nominations:
        key = job_key(item)
        hay = f"{key} {item.get('source_job_id', '')} {item.get('company', '')} {item.get('title', '')}".casefold()
        if not q or q in hay:
            entry = dict(item)
            if key in judgments_map:
                entry["judgment"] = judgments_map[key]
            matches.append(entry)

    out = matches[: args.limit]
    print(json.dumps({"matched_count": len(matches), "showing": len(out), "jobs": out}, ensure_ascii=False, indent=2))
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    data_dir = Path(args.data_dir).resolve()
    variant_arg = Path(args.variant)
    variant_path = variant_arg if variant_arg.is_absolute() else (data_dir / variant_arg)
    if not variant_path.is_file():
        raise FileNotFoundError(f"Variant file not found: {args.variant}")

    out_dir = Path(args.out).resolve() if args.out else (data_dir / "output")
    html_dir = out_dir / "_html"
    preview_dir = out_dir / "_preview"
    browser = find_browser() if "pdf" in args.formats or args.card_pdf else None
    font_face_css = build_font_face_css() if "pdf" in args.formats else ""

    reports: list[dict[str, Any]] = []
    interview_payload: dict[str, Any] | None = None

    for length in args.lengths:
        payload = assemble_resume(variant_path, length=length, data_dir=data_dir)
        if length == "2page" or interview_payload is None:
            interview_payload = payload
        len_tag = "2页标准版" if length == "2page" else "1页精简版"

        for style in args.styles:
            style_cn = STYLE_LABELS.get(style, style)
            pal_suffix = "" if args.palette == "auto" else f"_{args.palette}"
            stem = f"{payload['output_basename']}_{style_cn}{pal_suffix}_{len_tag}"

            if "html" in args.formats and "pdf" not in args.formats:
                render_html(payload, style, args.palette, 1.0, "", html_dir / f"{stem}.html")

            if "pdf" in args.formats:
                html_path = html_dir / f"{stem}.html"
                pdf_path = out_dir / f"{stem}.pdf"
                ats_txt_path = preview_dir / f"{stem}_ats.txt"
                qa, used_density = render_pdf_with_autofit(
                    browser=browser,
                    payload=payload,
                    style=style,
                    palette_name=args.palette,
                    font_face_css=font_face_css,
                    html_path=html_path,
                    pdf_path=pdf_path,
                    ats_txt_path=ats_txt_path,
                    auto_fit=args.auto_fit,
                )
                previews = render_previews(pdf_path, preview_dir)
                qa["style"] = style
                qa["palette"] = resolve_palette(style, args.palette)["name"]
                qa["length"] = length
                qa["format"] = "pdf"
                qa["density"] = used_density
                qa["ats_txt"] = str(ats_txt_path)
                qa["previews"] = [str(p) for p in previews]
                reports.append(qa)

                status = "PASS" if qa["passed"] else "FAIL"
                warn_str = f" | warns={len(qa['warnings'])}" if qa["warnings"] else ""
                print(
                    f"[{status}] PDF  | {pdf_path.name} | pages={qa['pages']}/{qa['expected_pages']} "
                    f"| fills={qa['fills_pct']} | d={used_density} | {qa['size_kb']}KB{warn_str}"
                )
                for err in qa["errors"]:
                    print(f"       ERROR: {err}")
                for warn in qa["warnings"]:
                    print(f"       WARN : {warn}")

            if "html" in args.formats:
                reports.append({"file": f"_html/{stem}.html", "style": style,
                                "length": length, "format": "html", "passed": True})

            if "docx" in args.formats:
                from export_docx import export_docx
                docx_path = out_dir / f"{stem}.docx"
                export_docx(payload, style=style, palette_name=args.palette, out_path=docx_path)
                size_kb = round(docx_path.stat().st_size / 1024.0, 1)
                print(f"[PASS] DOCX | {docx_path.name} | {size_kb}KB")
                reports.append({
                    "file": docx_path.name,
                    "style": style,
                    "palette": resolve_palette(style, args.palette)["name"],
                    "length": length,
                    "format": "docx",
                    "size_kb": size_kb,
                    "passed": True,
                })

    if args.card_pdf:
        import pymupdf as fitz
        stem = f"{interview_payload['output_basename']}_interview"
        card_html = html_dir / f"{stem}.html"
        card_pdf = out_dir / f"{stem}.pdf"
        render_card_html(interview_payload, TEMPLATES_DIR, card_html)
        html_to_pdf(browser, card_html, card_pdf)
        with fitz.open(card_pdf) as doc:
            count = len(doc)
        pages = render_previews(card_pdf, preview_dir)
        reports.append({"file": card_pdf.name, "format": "card_pdf", "pages": count,
                        "passed": count == 1, "previews": [str(p) for p in pages]})
        print(f"[{'PASS' if count == 1 else 'FAIL'}] CARD | {card_pdf.name} | pages={count}/1")

    if args.interview_card and interview_payload is not None:
        suffix = "面试防坑卡" if interview_payload["locale"] == "zh-CN" else "interview"
        card_path = out_dir / f"{interview_payload['output_basename']}_{suffix}.md"
        generate_interview_card(interview_payload, card_path)
        print(f"[PASS] PREP | {card_path.name}")
        reports.append({
            "file": card_path.name,
            "format": "interview_card",
            "passed": True,
        })

    out_dir.mkdir(parents=True, exist_ok=True)
    # Keep the original latest-build path and an independent per-variant copy.
    import hashlib
    identity = str(variant_path.resolve()).encode("utf-8")
    tag = hashlib.sha256(identity).hexdigest()[:16]
    serialized = json.dumps(reports, ensure_ascii=False, indent=2)
    for name in (f"qa_report.{tag}.json", "qa_report.json"):
        pending = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=out_dir,
                                             delete=False) as stream:
                pending = Path(stream.name)
                stream.write(serialized)
            pending.replace(out_dir / name)
        finally:
            if pending:
                pending.unlink(missing_ok=True)

    failed = [r for r in reports if not r.get("passed", True)]
    return 1 if failed else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Resume Studio Skill CLI v1.0")
    parser.add_argument("--data-dir", required=True, help="External workspace data directory (outside skill folder)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize external data directory")
    p_init.add_argument("--with-demo", action="store_true", help="Seed with fictional profiles and variants")
    p_init.set_defaults(func=cmd_init)

    p_imp = sub.add_parser("import-job-radar", help="Read job-radar nominations & judgments JSON")
    p_imp.add_argument("--nominations", required=True, help="Path to job-radar nominations.json")
    p_imp.add_argument("--judgments", default=None, help="Optional path to job-radar judgments.json")
    p_imp.add_argument("--query", default="", help="Filter by company, title, or source_job_id")
    p_imp.add_argument("--limit", type=int, default=5, help="Max matched jobs to display")
    p_imp.set_defaults(func=cmd_import_job_radar)

    p_build = sub.add_parser("build", help="Render PDF/DOCX resumes with Auto-Fit, QA & Interview Card")
    p_build.add_argument("--variant", required=True, help="Variant YAML path (absolute or relative to --data-dir)")
    p_build.add_argument(
        "--styles",
        nargs="+",
        default=["na_serif", "jp_shokumu", "kr_toss"],
        choices=["na_serif", "jp_shokumu", "kr_toss", "tech_minimal", "data_dashboard"],
    )
    p_build.add_argument(
        "--lengths",
        nargs="+",
        default=["2page", "1page"],
        choices=["2page", "1page"],
    )
    p_build.add_argument(
        "--formats",
        nargs="+",
        default=["pdf", "docx"],
        choices=["html", "pdf", "docx"],
    )
    p_build.add_argument(
        "--palette",
        default="auto",
        choices=["auto", *PALETTES.keys()],
        help="Color palette override ('auto' uses style default)",
    )
    p_build.add_argument("--auto-fit", dest="auto_fit", action="store_true", default=True)
    p_build.add_argument("--no-auto-fit", dest="auto_fit", action="store_false")
    p_build.add_argument("--interview-card", dest="interview_card", action="store_true", default=True)
    p_build.add_argument("--no-interview-card", dest="interview_card", action="store_false")
    p_build.add_argument("--card-pdf", action="store_true", help="Also print a one-page rehearsal sheet and PNG")
    p_build.add_argument("--out", default=None, help="Optional custom output directory")
    p_build.set_defaults(func=cmd_build)

    args = parser.parse_args()
    if args.command in ("init", "build"):
        root = Path(args.data_dir).resolve()
        out = Path(args.out).resolve() if getattr(args, "out", None) else root / "output"
        for folder in (root, root / "profiles", root / "variants", out, out / "_html", out / "_preview"):
            if folder.resolve().is_relative_to(SKILL_ROOT):
                parser.error("Choose a workspace and output outside the skill directory")
    try:
        return args.func(args)
    except ImportError as exc:
        parser.error(f"Missing build dependency ({exc.name}). Run python -m pip install -r {SKILL_ROOT / 'requirements.txt'}")
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
