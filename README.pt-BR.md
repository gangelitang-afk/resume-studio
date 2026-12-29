[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**Um currículo para cada vaga, com o mesmo histórico profissional.** Guarde cargos, datas e resultados em um arquivo YAML. Para cada processo seletivo, escolha quais entregas destacar em outro arquivo. O Resume Studio gera o PDF, a versão editável em Word e um roteiro para a entrevista no seu computador.

## Cinco exemplos de candidatura

China · Sucesso do cliente | Brasil · Operações | Japão · Sistemas
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

Coreia · Design de produto | EUA · Dados | Roteiro de entrevista
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

Os perfis e as empresas são fictícios. Clique para ampliar ou [gere os exemplos](docs/previews/README.md). Cada texto foi escrito no idioma da vaga. A troca de modelo mantém o idioma original.

## Gere seu primeiro currículo

Use Python 3.10 a 3.12 e rode os comandos na raiz do projeto. Para imprimir em PDF, instale Edge, Chrome ou Chromium e as fontes do idioma escolhido. No PowerShell do Windows, execute `$env:PYTHONUTF8 = "1"` antes de começar.

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/br_variant.yaml --styles data_dashboard --lengths 1page --formats html pdf docx
```

Abra `../studio-demo/output/qa_report.json`. Confira a quantidade de páginas e veja a imagem em `_preview/`. Para revisar só o texto e o layout, use `--formats html` sem instalar um navegador. O exemplo brasileiro cabe em uma página. Para um histórico mais extenso, use `--lengths 2page`.

## Da vaga à entrevista em quatro etapas

1. **Organize o histórico.** No [perfil principal](examples/br_profile.yaml), registre o período de cada resultado. Separe o que já foi entregue das metas em andamento.
2. **Leia a descrição da vaga.** Diferencie requisitos obrigatórios de diferenciais. Se a prioridade é logística, destaque prazo, custo e cobertura na [versão da vaga](examples/br_variant.yaml).
3. **Gere e revise.** O Auto-Fit ajusta a densidade da página. Confira se os indicadores continuam legíveis e se os cargos aparecem em ordem.
4. **Prepare as respostas.** Se o custo por pedido caiu 18%, em relação a qual período? Houve mudança na cobertura? Anote a base de comparação em `interview_notes`. Guarde o roteiro para o ensaio.

## Aproveite a seleção do [job-radar](https://github.com/gangelitang-afk/job-radar)

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

Sem arquivo de avaliações, retire `--judgments`. A consulta exibe as vagas em JSON e mantém o perfil intacto. Duplique o arquivo da vaga na pasta externa e troque `output_basename` para preservar as versões anteriores.

## PDF ou Word?

O PDF preserva o layout. Confira em `*_ats.txt` a ordem do texto extraído antes de preencher o cadastro na plataforma de recrutamento (ATS). A leitura varia de uma plataforma para outra. Se a consultoria pedir um arquivo editável, envie o DOCX depois de conferir as quebras de página no Word.

Mantenha seus dados fora do repositório. [Guia de campos](references/schema-reference.md) · [Skill](SKILL.md) · [Como contribuir](CONTRIBUTING.md) · [MIT](LICENSE)
