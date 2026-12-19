# CNN Price-Chart Image Return Prediction (`cnn-chart-images-jiang-2023`)

- Outcome: **not_replicable** on 2026-12-19 (AI-generated, unverified)
- Paper: (Re‐)Imag(in)ing Price Trends (Jingwen Jiang, Bryan Kelly, Dacheng Xiu, 2023). https://doi.org/10.1111/jofi.13268
- Found by: openalex (`doi:10.1111/jofi.13268`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13268)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's core signal is the output of a convolutional neural network trained on millions of stock-chart images (OHLC bars plus volume) over decades of CRSP data. The engine cannot supply that training set, and it allows no trained model from outside the price window. A simple price-trend proxy would not test the paper's idea.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cnn-chart-images-jiang-2023 --match yes` (or `--match no --note "..."`)
