[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**投不同岗位，别让每份简历里的数字都变了样。** 任职时间、职责边界和已核实的业绩只维护一份。换岗投递时，另写一份 YAML 选择要展示的经历。打印、导出 Word 和准备面试都在本机完成。

## 五个市场的虚构样例

中国 · 客户成功 | 巴西 · 物流运营 | 日本 · 系统开发
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

韩国 · 产品设计 | 美国 · 产品分析 | 面试防卫卡
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

点击看高清图。[复现命令](docs/previews/README.md)对应五组独立文案，换模板不会自动翻译简历。

## 快速上手

在仓库根目录运行。建议使用 Python 3.10–3.12，安装 Edge、Chrome 或 Chromium 和对应语种字体。Windows PowerShell 先设 `$env:PYTHONUTF8 = "1"`。自动查找浏览器失败时，用 `RESUME_STUDIO_BROWSER` 指向可执行文件。

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/demo_variant.yaml --styles tech_minimal --lengths 1page --formats html pdf docx
```

打开 `../studio-demo/output/qa_report.json`，核对页数、关键词和告警，再看 `_preview/` 里的 PNG 与 `*_ats.txt`。只打草稿可用 `--formats html`。用 `--lengths 1page 2page` 同时出精简版和标准版。加 `--card-pdf` 可打印英文标题的单页面试卡，中文 Markdown 卡默认生成。

## 一份事实母版，四步完成投递准备

1. **建母版。** 按[核对清单](references/hr-audit-rubric.md)补齐汇报关系、直管人数和指标周期。实绩、估算和目标分开记。
2. **拆岗位。** 对照 JD 选证据。例如客户成功岗先讲续约，再讲增购。缺乏海外交付经验就记作待回应的问题。
3. **装配与校验。** 在岗位文件里选择经历编号，Auto-Fit 调整打印密度。页数超标时优先删掉重复论述。
4. **准备追问。** 净收入留存率和客户续约率的分母不同。把统计范围、年份、个人贡献写进 `interview_notes`。防卫卡只供自己复盘。

## 接入 [job-radar](https://github.com/gangelitang-afk/job-radar)

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

只有候选列表时可省略 `--judgments`。命令只输出匹配岗位的 JSON。选定岗位后，在外部目录复制装配单，修改 `output_basename`，再按[字段说明](references/schema-reference.md)选取事实。

## 交哪份文件

PDF 用来固定版式。ATS 文本能查出漏字和阅读顺序异常，无法保证某个招聘系统的解析结果。猎头要改稿或网申指定 Word 时交 DOCX，交付前在 Word 里复查分页。

真实数据始终放在仓库外。`init --with-demo` 会保留已有文件。详见 [Skill](SKILL.md) · [贡献指南](CONTRIBUTING.md) · [MIT](LICENSE)。
