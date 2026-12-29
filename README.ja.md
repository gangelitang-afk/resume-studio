[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**応募先が変わっても、在籍期間や実績の数字は一か所で管理。** 職務経歴の原本を YAML にまとめ、求人ごとに取り上げる実績と職務要約を選びます。PDF、編集用の Word ファイル、面接用メモを手元の PC で作成できます。

## 5か国の記載例

中国・顧客支援 | ブラジル・物流 | 日本・職務経歴書
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

韓国・プロダクトデザイン | 米国・データ分析 | 面接用メモ
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

人物も勤務先も架空です。画像をクリックすると拡大できます。[出力手順](docs/previews/README.md)では各言語で用意した原稿を使います。テンプレートを切り替えても本文の言語は変わりません。

## 職務経歴書を試しに出力する

Python 3.10～3.12、Edge・Chrome・Chromium のいずれかと日本語フォントを用意し、リポジトリ直下で実行します。Windows の PowerShell では先に `$env:PYTHONUTF8 = "1"` を設定してください。

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/jp_variant.yaml --styles jp_shokumu --lengths 1page --formats html pdf docx
```

`../studio-demo/output/` に出力されます。まず `qa_report.json` でページ数を確認し、`_preview/` の画像で表の折り返しや改ページを確認します。下書きだけなら `--formats html` でブラウザーは不要です。日本語の見本は1ページ用です。経歴が長い場合は原稿を増やして `--lengths 2page` を指定します。

## 原本から面接準備までの4段階

1. **職歴を棚卸しする。** 在籍期間、役職、担当範囲、実績の集計期間を[原本](examples/jp_profile.yaml)に記載します。目標値と達成値は分けておきます。
2. **求人票を読み解く。** 必須要件と歓迎要件を切り分け、[応募先別の設定](examples/jp_variant.yaml)で職務要約と実績の優先順位を決めます。
3. **書類を仕上げる。** Auto-Fit で余白や文字の詰まり具合を調整し、課題・取り組み・成果が同じ行で読めるかを確認します。
4. **成果の再現性を伝える。** 夜間処理を90分から35分に短縮できた理由を、計測条件、自分の判断、他部署の協力に分けて説明します。`interview_notes` は手元に残し、応募書類には添付しません。

## [job-radar](https://github.com/gangelitang-afk/job-radar) で絞り込んだ求人を確認する

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

評価データがなければ `--judgments` は省略できます。該当求人が JSON で表示されます。原本は書き換わりません。応募先ごとに外部フォルダーで設定ファイルを複製し、`output_basename` を変更します。

## 提出前の確認

レイアウトを保つなら PDF、エージェントによる加筆や企業の指定がある場合は DOCX を選びます。Word ではフォントによって改ページが変わります。ATS（採用管理システム）対策として `*_ats.txt` で社名や職種の抽出順を確認できますが、各社の読み取り結果を保証するものではありません。

個人の職歴はリポジトリの外で管理してください。[項目一覧](references/schema-reference.md) · [Skill](SKILL.md) · [開発への参加](CONTRIBUTING.md) · [MIT](LICENSE)
