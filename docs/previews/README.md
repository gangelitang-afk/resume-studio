# Gallery sources

These five fictional profiles use different languages. The gallery shows the first page of each one-page PDF. The private rehearsal sheet uses the same US variant as the serif résumé. All six images come from the CLI's PDF rasterizer at 150 dpi.

From the repository root, use a **new** external folder. Initialization preserves existing files. Run each build separately to keep its QA report.

```sh
python scripts/resume_studio_cli.py --data-dir ../gallery init --with-demo
python scripts/resume_studio_cli.py --data-dir ../gallery build --variant variants/demo_variant.yaml --styles tech_minimal --lengths 1page --formats pdf --out ../gallery/tech_minimal --no-interview-card
python scripts/resume_studio_cli.py --data-dir ../gallery build --variant variants/br_variant.yaml --styles data_dashboard --lengths 1page --formats pdf --out ../gallery/data_dashboard --no-interview-card
python scripts/resume_studio_cli.py --data-dir ../gallery build --variant variants/jp_variant.yaml --styles jp_shokumu --lengths 1page --formats pdf --out ../gallery/jp_shokumu --no-interview-card
python scripts/resume_studio_cli.py --data-dir ../gallery build --variant variants/kr_variant.yaml --styles kr_toss --lengths 1page --formats pdf --out ../gallery/kr_toss --no-interview-card
python scripts/resume_studio_cli.py --data-dir ../gallery build --variant variants/us_variant.yaml --styles na_serif --lengths 1page --formats pdf --out ../gallery/na_serif --card-pdf
```

Inspect each `qa_report.json`, PDF and `_preview/*_ats.txt`. Copy only the reviewed `_preview/*_p1.png` images to this folder under the style names. Rename the US file ending in `_interview_p1.png` to `interview_card.png`. Fonts, browser versions and the month printed on the Japanese document can change the resulting pixels. Use `git diff` and a visual review before updating the image digests.
