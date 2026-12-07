# SEC filing risk-factor extractor
Triage public-company disclosure review with source-linked passages. Download three real 10-K filings from EDGAR (Apple FY2024, Microsoft FY2024, Alphabet FY2024), separate Item 1A from contents references using HTML structure, and extract six overlapping keyword theme groups. Input example: `apple supply`.

Compare a literal first-match baseline against HTML heading boundaries and inspect extracted word/paragraph counts for each issuer. These are sanity checks, **not clause-level precision/recall**. The model does not infer obligations or verify materiality; topic tags may be false positives. This is extractive rather than a generated financial summary and is not investment advice. Lock filing accession and validate sections at ingestion; alert on missing section boundaries, empty extraction, layout shift and changes to reviewer yield. Do not count boilerplate frequency as issuer risk.

### Run locally (Python 3.12)

```sh
python -m pip install -r requirements.txt
python run.py train
python run.py predict
python run.py serve --port 8000
```

The report is `outputs/report.html`; its JSON includes source URLs, file sizes and SHA-256 hashes. Training downloads source data into an untracked cache. `GET /health` checks whether a local model artifact exists. `POST /predict` takes JSON `{"input":"your query"}`; for image projects use `"base64:"` followed by base64-encoded PNG/JPEG bytes, or pass a local image path to the CLI only. The local service is an educational demo, not an authenticated production endpoint.

After training, run `python smoke.py` for a local HTTP/CLI integration check. For vision projects training writes a local benchmark image to `example.png` only for the smoke test, excluded from version control.
