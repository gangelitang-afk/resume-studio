# Resume Studio YAML Schema Reference (v1.0)

The optional `locale` on a profile or variant selects section labels. The variant wins.
Use `zh-CN` (default), `ja`, `ko`, `pt-BR` or `en-US`. The Japanese grid has dedicated Japanese and Chinese headings.
The CLI does not translate prose. See [five working examples](../docs/previews/README.md).
Optional contact fields are `person.phone`, `person.email` and `person.website`. Keep them in a private workspace.
Quote identifiers and dates. Duplicate mapping keys and unknown bullet references fail validation.

## 1. Master Profile (`profiles/<name>_master.yaml`)

```yaml
schema_version: "2.0"

person:
  name: "示例候选人"
  age: ""
  location: "City"
  experience_years: "8年互联网与企业级实战经验"
  website: "" # optional
  education:
    school: "University"
    major: "Major"
    degree: "学士 / 硕士"
    period: "2014.09 - 2018.06"
    summary: "University · Major Degree (2014.09 - 2018.06)"

# Optional layout defaults (can be overridden per variant)
layout:
  show_kpis: true          # true | false
  education_position: "header"  # header | bottom

kpi_bank:
  <kpi_key>:
    value: "10亿+"
    unit: "/年"
    label: "Metric Title"
    sublabel: "Concise single-line footnote (<=18 CJK chars)"
    code: "MICRO LABEL"    # uppercase English code for data_dashboard

roles:
  - id: "role_unique_id"
    company: "Company Name"
    title: "Canonical Job Title"
    period: "2023.01 - 至今"
    scope_tag: "Optional 1-line span/scope metadata shown in 2-page mode"
    bullets:
      - id: "bullet_id"
        head: "Bold Lead-In"
        body: "Detailed 2-page text. Wrap key numbers in **bold**."
        one_page_body: "Optional concise 1-page version."

# Generic pluggable highlight section (replaces hardcoded AI box)
# Examples: AI 个人实践 / 代表项目 / 技术栈与开源 / 专利与方法论
spotlight:
  enabled: true
  title: "代表专题与工具实践"
  en_title: "Spotlight & Practice"
  common_items:
    - head: "Reusable Lead-In"
      body: "2-page text"
      one_page_body: "1-page text"

honors:
  enabled: true
  title: "荣誉与认可"
  en_title: "Honors & Recognition"
  items_default:
    - head: "Category"
      body: "Verified honors"
  one_page_line_default: "Single crisp line for 1-page mode"
  # Optional named profiles (e.g., items_tech / one_page_line_tech)

guardrails:
  forbidden_terms: []
  required_terms_2page: []
  required_terms_1page: []
```

> Backward compatibility: Legacy master profiles using `ai_section:` instead of `spotlight:` are automatically normalized by `resume_data.py`.

## 2. Job Variant (`variants/<variant_id>.yaml`)

```yaml
variant_id: "01_company_role"
output_basename: "Demo_示例岗位"
profile: "name_master.yaml"

target_role: "Target Job Title"
target_company: "Target Company"
honors_profile: "default"      # selects items_<profile> in master
show_kpis: true                # optional override
education_position: "header"   # header | bottom
spotlight_enabled: true        # optional override

kpis:
  - "kpi_key_1"
  - "kpi_key_2"
  - "kpi_key_3"
  - "kpi_key_4"

summary:
  - head: "Pillar 1"
    body: "2-page summary (<=2.5 lines)"
    one_page: "1-page condensed summary"  # if any are set, only those items appear

role_overrides:
  role_unique_id:
    scope_tag: "Optional tailored scope line"
    bullets:
      - id: "custom_bullet"
        head: "Tailored Lead-In"
        body: "Tailored 2-page text"
        one_page_body: "Tailored 1-page text"

one_page_role_bullets:
  role_unique_id: ["bullet_id_1", "bullet_id_2"]

spotlight_title: "Optional custom spotlight section title"
spotlight_items:
  - head: "Role-Specific Spotlight Case"
    body: "2-page case"
    one_page_body: "1-page case"

# Optional metadata used to enrich《本版面试防坑卡》
interview_notes:
  source_job_id: ""
  jd_focus: ["Focus area 1", "Focus area 2"]
  known_gaps: ["Honest gap 1 + how to frame in interview"]
  questions:  # optional printable rehearsal prompts for --card-pdf
    - question: "What did you own?"
      cue: "Describe the decision you made."
  metric_audit:
    - metric: "Headline metric"
      source: "Exact year, baseline, and verification note"
```
