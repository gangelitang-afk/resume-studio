[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**Tailor a résumé without rewriting your work history.** Keep dates, responsibilities and outcomes in one YAML profile. Choose the evidence for each opening in a separate file, then print the résumé and rehearse the questions behind its numbers.

A local Python CLI and [agent skill](SKILL.md). No account, model API or hosted résumé editor required.

## Five markets, one workflow

China · SaaS delivery | Brazil · Logistics | Japan · Systems engineering
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

Korea · Product design | US · Product analytics | Private · Interview prep
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

Open any image at full resolution. The [gallery recipes](docs/previews/README.md) use fictional applicants and employers. Each example is written in its own language. Changing a style preserves the text you supplied.

## Quickstart

Use Python 3.10–3.12 from the repository root. PDF and card printing need Edge, Chrome or Chromium and fonts for the target language. On Windows PowerShell, set `$env:PYTHONUTF8 = "1"` first. Set `RESUME_STUDIO_BROWSER` to an executable path if browser discovery fails.

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/us_variant.yaml --styles na_serif --lengths 1page --formats html pdf docx --card-pdf
```

Open `../studio-demo/output/qa_report.json`. Compare the PDF with `_preview/*_ats.txt` and its PNG, then open the editable DOCX. The `_interview` files are **private rehearsal notes**. Keep them out of the application.

- For a browser-free draft, use `--formats html` and omit `--card-pdf`.
- Build both lengths with `--lengths 1page 2page`. The Chinese `demo_variant.yaml` exercises both lengths across all styles. Short gallery examples target one page.
- Choose `--palette slate`, `teal`, `mono`, `burgundy` or `cobalt`. Auto-Fit adjusts print density. A page-count failure calls for another edit.
- Use a new folder to refresh examples. `init --with-demo` leaves existing files alone.

## Four stages, one source of truth (SSOT)

1. **Record the facts.** Put dates, scope and measured outcomes in [a master profile](examples/us_profile.yaml). Mark estimates and targets separately. Check the [hiring-manager rubric](references/hr-audit-rubric.md).
2. **Read the opening.** Map each requirement to evidence. Agree on the story and flag gaps before selecting bullets in [the variant](examples/us_variant.yaml).
3. **Render and check.** The CLI combines the two YAML files with a template. Inspect page count, extracted keywords and reading order. Compare line breaks at actual size.
4. **Rehearse.** For a change from 41% to 49%, explain the eight-point lift, which trials counted and who owned the experiment. Record those distinctions under `interview_notes`.

## From job-radar to an application

Export a shortlist from [job-radar](https://github.com/gangelitang-afk/job-radar). Use local files to retrieve a posting and its assessment.

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

Omit `--judgments` if you only have nominations. The command prints matching JSON. Review the requirements, copy a variant in your external workspace and change its `output_basename` before building. Importing a posting never edits your profile.

## PDF, ATS text or DOCX?

| Output | Use it for | Check before sending |
| --- | --- | --- |
| PDF | Fixed typography and pagination | Open the PNG and check for clipping or stray lines. |
| ATS text | Inspecting what the PDF exposes to a parser | Read the sections in order. This check cannot predict a particular screening system. |
| DOCX | Recruiter edits or a portal that requests Word | Open it in the recipient’s editor. Fonts and page breaks can change. |

Keep profiles, variants and outputs outside this checkout. See the [schema](references/schema-reference.md) and [contribution guide](CONTRIBUTING.md). Released under [MIT](LICENSE).

**Suggested GitHub topics** · `resume-builder` `cv-generator` `agent-skills` `job-search` `ats` `interview-preparation` `jinja2` `yaml` `python`
