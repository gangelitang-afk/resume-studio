# Contributing

Use Python 3.10–3.12, Chrome or Edge, and fonts for the scripts you print. Run the demo from the [quickstart](README.md#quickstart) in a fresh sibling folder. Keep workspaces outside the checkout.

- Use invented examples only. Omit contact details, employer records, local paths and browser profiles. Never attach private screenshots, reports or logs to issues.
- Add a regression test for each fix. For layout changes, check both lengths, page breaks, extracted text and the actual PDF previews. State the browser and fonts you used.
- Review new release paths before adding them to `scripts/privacy_check.py`. For a gallery change, reproduce the relevant [sample](docs/previews/README.md), inspect every pixel and update its SHA-256 entry after review.
- Keep the six quickstarts aligned when flags change. A useful pull request describes what failed, how to reproduce it and which checks passed.

```sh
python -m pip install -r requirements.txt pytest
python scripts/privacy_check.py
python -m pytest -q tests
```

The scanner checks patterns and approved fixture identities. A human must still read free text and inspect images for personal information.
