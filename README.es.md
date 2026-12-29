[English](README.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md)

# Resume Studio

[![CI](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/gangelitang-afk/resume-studio/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-3.10–3.12-28557a) [![MIT](https://img.shields.io/badge/license-MIT-0f766e)](LICENSE)

**Adapta el CV a cada oferta sin perder el hilo de tu trayectoria.** Guarda las fechas, los puestos y los resultados en un perfil YAML. En otro archivo eliges los logros que mejor encajan con la vacante. Genera en tu equipo el PDF, el documento de Word y un guion para preparar la entrevista.

## Cinco mercados, cinco ejemplos

China · Éxito del cliente | Brasil · Logística | Japón · Sistemas
:---: | :---: | :---:
[![tech_minimal](docs/previews/tech_minimal.png)](docs/previews/tech_minimal.png) | [![data_dashboard](docs/previews/data_dashboard.png)](docs/previews/data_dashboard.png) | [![jp_shokumu](docs/previews/jp_shokumu.png)](docs/previews/jp_shokumu.png)
`tech_minimal` | `data_dashboard` | `jp_shokumu`

Corea · Diseño de producto | EE. UU. · Analítica | Guion de entrevista
:---: | :---: | :---:
[![kr_toss](docs/previews/kr_toss.png)](docs/previews/kr_toss.png) | [![na_serif](docs/previews/na_serif.png)](docs/previews/na_serif.png) | [![interview_card](docs/previews/interview_card.png)](docs/previews/interview_card.png)
`kr_toss` | `na_serif` | `interview_card`

Los perfiles y las empresas son ficticios. Pulsa en una imagen para ampliarla o [reproduce los ejemplos](docs/previews/README.md). La plantilla conserva el idioma del texto. El ejemplo de analítica está en inglés y puedes sustituir su contenido por el tuyo en español.

## Genera el primer CV

Desde la carpeta raíz del proyecto, usa Python 3.10–3.12. Para imprimir el PDF necesitas Edge, Chrome o Chromium y fuentes compatibles con el idioma del CV. Si usas PowerShell en Windows, ejecuta primero `$env:PYTHONUTF8 = "1"`.

```sh
python -m pip install -r requirements.txt
python scripts/resume_studio_cli.py --data-dir ../studio-demo init --with-demo
python scripts/resume_studio_cli.py --data-dir ../studio-demo build --variant variants/us_variant.yaml --styles na_serif --lengths 1page --formats html pdf docx --card-pdf
```

Consulta `../studio-demo/output/qa_report.json` y abre las imágenes de `_preview/`. Para trabajar sin navegador, cambia los formatos por `--formats html` y quita `--card-pdf`. Si necesitas una versión más extensa, amplía el contenido y usa `--lengths 2page`.

## Del historial a la entrevista en cuatro pasos

1. **Reúne los datos.** Registra responsabilidades y resultados en el [perfil maestro](examples/us_profile.yaml). Distingue las cifras cerradas de los objetivos pendientes.
2. **Desglosa la oferta.** Identifica los requisitos imprescindibles y los méritos que se valoran. En la [versión para esa vacante](examples/us_variant.yaml), da prioridad a los proyectos que los acreditan.
3. **Genera y comprueba.** Auto-Fit ajusta la densidad del texto. Revisa los saltos de página y comprueba que las fechas sigan junto a cada puesto.
4. **Ensaya las repreguntas.** Pasar del 41 % al 49 % supone ocho puntos porcentuales. Anota en `interview_notes` a quién se midió, durante cuánto tiempo y qué parte del trabajo asumiste. El guion es de uso privado.

## Recupera ofertas de [job-radar](https://github.com/gangelitang-afk/job-radar)

```sh
python scripts/resume_studio_cli.py --data-dir ../studio-demo import-job-radar --nominations ../radar/nominations.json --judgments ../radar/judgments.json --query "Analyst"
```

Si solo tienes la lista de ofertas, omite `--judgments`. La consulta devuelve las coincidencias en JSON y deja intacto el perfil. Duplica la configuración en tu carpeta externa y cambia `output_basename` para conservar cada candidatura.

## Qué archivo enviar

El PDF conserva la maquetación. Revisa el texto extraído en `*_ats.txt` para detectar omisiones o cambios de orden. Cada sistema de seguimiento de candidaturas (ATS) puede interpretarlo de forma distinta. Si la empresa solicita un documento editable, comprueba la paginación del DOCX en Word antes de enviarlo.

Guarda tus datos personales fuera del repositorio. [Referencia de campos](references/schema-reference.md) · [Skill](SKILL.md) · [Cómo contribuir](CONTRIBUTING.md) · [MIT](LICENSE)
