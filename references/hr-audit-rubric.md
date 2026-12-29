# Senior HRBP & Hiring Manager Reverse-Audit Rubric

Run this 7-point checklist whenever building a master profile (Stage 0) or reviewing a tailored variant (Stage 1).

## 1. Zero Page-1 Triple Repetition (去复读)
- **Anti-pattern**: Repeating the exact same spend numbers, category lists, and project names verbatim across KPI Strip → Summary → Role 1.
- **Standard**:
  - **KPI Strip**: 3–4 hard headline numbers only (3-second anchor).
  - **Summary / Core Pillars**: Scope, leadership trajectory, cross-industry methodology, and positioning (2–2.5 lines per item, no category laundry lists).
  - **Experience**: Concrete execution mechanics, friction solved, and time-scoped `Before → After` outcomes.

## 2. Explicit Management Span & Authority Trajectory (管理半径)
- **Anti-pattern**: High-sounding titles ("VP", "Head", "Lead") with zero headcount or reporting clarity.
- **Standard**: State real direct reports, functional breakdown, and dotted-line/regional authority changes (e.g., expanding from 3 HQ staff without regional KPI authority to 12 direct reports across HQ + regions).

## 3. Time-Scoped Before → After Proof in Most Recent Role (近期战果归属)
- **Anti-pattern**: Headline savings come from 2–3 years ago while the current/most senior role only lists scale and actions ("managed X, built Y").
- **Standard**: Ensure the most recent role carries its own verified `Before → After` metrics (e.g., process steps reduced `8→2`, committee savings rate, turnaround reduction, cost-structure restructuring). Never misattribute an older year's metric to a newer period.

## 4. Industry Translation & Anti-Stereotype Filtering (去行业黑话翻译)
- **Anti-pattern**: Carrying legacy industry jargon or irrelevant awards (e.g., interior design awards when applying to a tech procurement/compliance role) that reinforce "wrong industry" bias.
- **Standard**:
  - Translate domain-specific projects into transferable capabilities valued by the target company.
  - Elevate the most transferable spend/domain categories out of parenthetical lists into at least one concrete execution bullet.
  - Use `honors_profile` to filter out off-target awards while retaining executive/organizational recognition.

## 5. No Context-Free Headline KPI Cards (严禁脱离语境堆砌孤立指标卡)
- **Anti-pattern**: Extracting non-universal internal metrics (e.g., `8→2 steps`, `13% / 11.3%`) into floating top KPI cards where an outsider from a different company/industry cannot tell what the baseline, denominator, or business context is. Even the candidate finds isolated shorthand metrics jarring.
- **Standard**:
  - **Default `show_kpis: false`** for cross-industry, management, and classic editorial styles (`na_serif`, `jp_shokumu`, `kr_toss`, `tech_minimal`). Keep every metric embedded inside a full sentence or structured table row that states its subject, timeframe, and baseline.
  - Only enable top KPI cards (`show_kpis: true`) when applying within the **same industry/function using universally standardized metrics** (e.g., SaaS `ARR / NDR`, pure backend `TPS / p99`, e-commerce `GMV / ROI`) and when the user explicitly requests a dashboard layout.
  - Never put external BD / revenue metrics into headline summary slots when applying for an internal governance, compliance, or demand-control middle-office role.

## 6. Actual vs. Target & Verification Hygiene (背调安全口径)
- **Anti-pattern**: Presenting mid-term targets or unverified estimates as completed actuals, or using awkward dates like `2026.至今`.
- **Standard**:
  - Explicitly distinguish actuals vs. targets (e.g., `2025实绩 X，2026冲刺 Y`).
  - Use clean canonical dates (`YYYY.MM - 至今` or `YYYY.MM - YYYY.MM`).
  - Keep internal corporate initiatives strictly separated from personal side-projects / AI self-exploration.

## 7. Visual Focus & Noise Discipline (视觉降噪)
- **Anti-pattern**: Putting boxes/pills/borders around every section, or coloring long prose phrases so nothing stands out.
- **Standard**:
  - Limit tinted surfaces to at most 2 intentional zones (e.g., top KPI deck + spotlight box).
  - Keep body prose in calm dark ink; reserve accent colors for KPI numerals, structural markers, and tight quantitative anchors.
  - Enforce 84%–95% balanced vertical page fill with zero orphan single-character lines.
