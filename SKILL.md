---
name: resume-studio
description: >-
  End-to-end, single-source-of-truth (SSOT) resume engineering workflow:
  (1) deconstruct existing resume/work notes into a verified canonical YAML profile with factual guardrails,
  (2) analyze target JDs (or import nominations/judgments from job-radar) and propose a concise tailoring strategy brief before drafting,
  (3) render publication-grade 2-page and 1-page resumes in five styles with five color palettes, Auto-Fit page-fill convergence, ATS plain-text verification, visual PNG inspection, and editable DOCX export, and
  (4) emit matching private interview notes and an optional one-page rehearsal sheet for every tailored variant.
  Use whenever the user wants to build a reusable resume system, tailor a resume to a JD, audit a resume from an HR perspective, export ATS-safe PDF + editable DOCX resumes, or generate interview prep notes grounded in a specific resume version.
---

# Resume Studio (`resume-studio`)

A reusable, data-driven resume engineering Skill that keeps **verified career facts strictly separate from job-specific tailoring and visual templates**, with deterministic quality gates and Auto-Fit pagination.

> **Hard Safety & Integrity Boundaries**
> - **Zero fabrication**: Never invent unverified skills, languages, certifications, headcount, or metrics. Flag missing evidence explicitly and ask the user before finalizing.
> - **Actual vs. Target separation**: Never conflate actual historical results with plans/targets or rough estimates. Preserve explicit time periods for every metric.
> - **No context-free KPI vanity cards**: Default `show_kpis: false`. Never pull non-universal internal metrics out of context into floating header KPI cards for cross-industry applications; embed numbers inside complete sentences or structured tables unless universally standardized metrics fit the target role.
> - **Strict data isolation**: All personal career data (`profiles/`, `variants/`, `output/`) MUST live in an external workspace `--data-dir` (outside this skill directory). Never store real candidate PII inside the skill folder.
> - **Visual verification mandatory**: Never deliver a PDF without inspecting `qa_report.json` AND visually checking the rendered PNG previews (`output/_preview/*.png`).

---

## Core 4-Stage Workflow

All personal files live under the user's `--data-dir` (e.g., `./resume_data/` or a dedicated personal folder). Run the bundled CLI via:

```bash
python <skill-dir>/scripts/resume_studio_cli.py --data-dir <user-data-dir> <command>
```

### Stage 0: Canonical Master Profile (`profiles/<name>_master.yaml`)
1. Initialize `--data-dir` if it does not exist yet:
   ```bash
   python <skill-dir>/scripts/resume_studio_cli.py --data-dir <dir> init
   ```
2. Parse the user's existing resume (PDF/DOCX/Markdown) or work notes into a draft `master_profile.yaml` following [references/schema-reference.md](./references/schema-reference.md).
3. Run the **HR Reverse-Audit Gap Check** ([references/hr-audit-rubric.md](./references/hr-audit-rubric.md)) and ask 3–5 focused questions on real missing evidence before locking the master profile:
   - True management span (direct reports, dotted-line/regional authority, reporting line) for leadership roles.
   - Recent 1–2 year `Before → After` quantified outcomes (avoid leaving the most recent senior role with only scope/actions).
   - Actual vs. Target / Estimate boundaries for any headline metric.
   - Explicit `forbidden_terms` (e.g., unverified language claims or buzzwords) and `required_terms` (canonical titles/dates) for automated lint guardrails.

### Stage 1: JD Analysis & Tailoring Strategy Brief (Human Checkpoint)
Accept EITHER:
- Pasted JD text / target role description, OR
- An optional `job-radar` export (`nominations.json` + optional `judgments.json`) imported via:
  ```bash
  python <skill-dir>/scripts/resume_studio_cli.py --data-dir <dir> import-job-radar \
    --nominations <path/to/nominations.json> [--judgments <path/to/judgments.json>] --query "<company or role>"
  ```

Before generating any final PDF/DOCX, present a **concise 1-screen Tailoring Strategy Brief** to the user for quick approval:
1. **Top 4 KPI Selection** (which 4 metrics match this role's mandate; avoid putting BD/external revenue in headline KPIs for pure governance/middle-office roles).
2. **Industry Translation & Noise Removal** (which domain jargon or irrelevant honors to translate/drop for the target company).
3. **Zero-Repetition Hierarchy** (KPIs = headline anchors; Summary/Pillars = span + methodology; Experience = execution + Before→After proof).
4. **Honest Gaps & Defense Plan** (hard JD requirements not evidenced in the master profile — never fabricate; route to the Interview Defense Card).

### Stage 2: Assemble Variant & Render with Auto-Fit (`build`)
Once the user approves the strategy brief, write `variants/<variant_id>.yaml` and invoke `build`:

```bash
python <skill-dir>/scripts/resume_studio_cli.py --data-dir <dir> build \
  --variant variants/<variant_id>.yaml \
  --styles tech_minimal data_dashboard \
  --lengths 2page 1page \
  --formats pdf docx \
  --palette auto \
  --auto-fit \
  --interview-card
```

Key CLI options:
- `--styles`: Choose from 5 built-in styles:
  - `na_serif` — North American minimalist monochrome serif (monochrome by default, optional KPI strip).
  - `jp_shokumu` — Japanese *Shokumu-Keirekisho* precision grid (executive summary + overview table + 3-column issue/action/outcome matrix).
  - `kr_toss` — Korean modern tech product-doc aesthetic (Toss/Naver style, airy cards, contextual lead intro, cobalt accent, no bullets).
  - `tech_minimal` — Clean sans-serif tech minimalism (default no KPI strip unless enabled).
  - `data_dashboard` — Dark-slate executive deck + 2×2 core pillars (optional KPI deck only when metrics are universally comparable).
- `--palette`: `auto` (style default: `slate` for `tech_minimal`, `teal` for `data_dashboard`), or explicitly choose `slate` | `teal` | `mono` | `burgundy` | `cobalt`.
- `--lengths`: `2page` (full detailed executive resume) and/or `1page` (compact one-pager).
- `--formats`: `html` (standalone), `pdf` (headless Edge/Chrome/Chromium + PyMuPDF compression + PNG preview + `*_ats.txt`) and/or `docx` (matching editable Word file).
- `--auto-fit`: Tests up to six CSS density values within `0.86–1.22`, then restores the best valid layout if needed. Check the resulting page count and fill warnings.
- `--interview-card`: For Chinese profiles, emits `output/<basename>_面试防坑卡.md` with metric source audit, career-arc reminders, and 5 HR follow-ups. Other locales use English headings in `*_interview.md`.
- `--card-pdf`: Also print the private rehearsal PDF and PNG with English headings. Review the page count and shorten notes if the command fails. See [gallery examples](docs/previews/README.md).

### Stage 3: Quality Gate, Visual Inspection & Delivery
1. Inspect console output and `output/qa_report.json`:
   - Zero `errors` (`FORBIDDEN_TERM`, `MISSING_REQUIRED`, `PAGE_COUNT_MISMATCH`).
   - Balanced `fills_pct` (`84%–95%` target), minimal/zero single-char orphan lines, clean `output/_preview/*_ats.txt` reading order.
2. Visually inspect every rendered PNG under `output/_preview/*.png` at reading size to verify alignment, wrapping, and visual focus.
3. Deliver the PDF and DOCX to the user. Label the Interview Defense Card as private and exclude it from applications.

---

## Reference Files

- [references/hr-audit-rubric.md](./references/hr-audit-rubric.md) — 7-point senior HRBP & Hiring Manager reverse-audit checklist.
- [references/schema-reference.md](./references/schema-reference.md) — Full YAML schema for `master_profile.yaml` and `variant.yaml`.
- [examples/demo_profile.yaml](./examples/demo_profile.yaml) & [examples/demo_variant.yaml](./examples/demo_variant.yaml) — fictional test fixtures.
