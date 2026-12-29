[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**지원할 때마다 경력기술서를 처음부터 다시 쓰지 않아도 됩니다.** 재직 기간과 성과 수치는 원본 YAML 한 곳에서 관리하고, 공고마다 강조할 프로젝트를 따로 고릅니다. 직무 맞춤 이력서와 면접 대비 카드를 내 컴퓨터에서 만들 수 있습니다.

## 다섯 나라의 지원서 예시

중국 · 고객 성공 | 브라질 · 물류 운영 | 일본 · 직무경력서
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

한국 · 제품 디자인 | 미국 · 제품 분석 | 면접 대비 카드
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

지원자와 회사는 모두 가상입니다. 한국 예시는 문제와 해결 과정을 프로젝트별로 보여 주는 Toss 스타일입니다. 이미지를 누르면 크게 볼 수 있습니다. [예시를 다시 출력하는 방법](docs/previews/README.md)도 확인하세요. 서식을 바꿔도 본문은 자동으로 번역되지 않습니다.

## 경력기술서 한 장 만들기

Python 3.10–3.12와 한글 글꼴을 준비하고 저장소 최상위 폴더에서 실행하세요. PDF 출력에는 Edge, Chrome 또는 Chromium이 필요합니다. Windows PowerShell에서는 먼저 `$env:PYTHONUTF8 = "1"` 을 설정하세요.

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/kr_variant.yaml --styles kr_toss --lengths 1page --formats html pdf docx
```

결과는 `../studio-demo/output/` 에 저장됩니다. `qa_report.json` 에서 페이지 수와 경고를 확인하고 `_preview/` 의 PNG를 열어 문장이 어색하게 끊기지 않는지 살펴보세요. 브라우저 없이 초안만 만들 때는 `--formats html` 을 쓰면 됩니다.

## 원본 하나로 준비하는 네 단계

1. **경력 정리** — [원본](examples/kr_profile.yaml)에 프로젝트 기간과 담당 범위를 적습니다. 팀 전체의 성과와 내가 직접 내린 결정을 구분합니다.
2. **공고 분석** — 자격 요건과 우대 사항을 나눠 읽고 [직무별 설정](examples/kr_variant.yaml)에 연관성이 큰 사례부터 담습니다.
3. **출력과 검토** — Auto-Fit으로 글자 크기와 간격을 조정합니다. 두 장 분량의 상세 경력기술서에는 `--lengths 2page` 를 사용하세요.
4. **꼬리 질문 준비** — 첫 결제 완료율이 61%에서 73%로 올랐다면 실험 대상, 기간, 본인 기여도를 설명할 수 있어야 합니다. `interview_notes` 에 근거를 남기고 면접 카드는 제출 파일에서 빼세요.

## [job-radar](https://github.com/gangelitang-afk/job-radar)에서 고른 공고 불러오기

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

평가 파일이 없으면 `--judgments` 를 빼세요. 검색 결과는 JSON으로 표시되며 경력 원본은 그대로 유지됩니다. 외부 폴더에 지원처별 설정을 복사하고 `output_basename` 을 바꿔 두면 파일이 덮어써지지 않습니다.

## 제출 형식 고르기

PDF는 서식을 유지하기 좋습니다. ATS가 읽을 수 있는 텍스트의 순서는 `*_ats.txt` 에서 확인하세요. 실제 채용 시스템마다 추출 결과는 다를 수 있습니다. 채용 담당자가 편집본을 요청하면 DOCX를 보내고 Word에서 페이지가 밀리지 않는지 확인하세요.

개인 자료는 저장소 밖에 보관하세요. [항목 설명](references/schema-reference.md) · [Skill](SKILL.md) · [기여 안내](CONTRIBUTING.md) · [MIT](LICENSE)
