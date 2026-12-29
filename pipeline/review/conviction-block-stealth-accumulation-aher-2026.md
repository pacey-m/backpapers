# Conviction Block and Stealth Accumulation Signals on NSE Stocks (`conviction-block-stealth-accumulation-aher-2026`)

- Outcome: **not_replicable** on 2026-12-29 (AI-generated, unverified)
- Paper: Conviction Block Signal and Stealth Accumulation Signal: AI-Assisted Multi-Dimensional Market Microstructure Framework for Informed Trading Detection on the NSE (Rohan Rajendra Aher, 2026). https://doi.org/10.5281/zenodo.25301904
- Found by: openalex (`doi:10.5281/zenodo.25301904`); text used: full text (https://zenodo.org/records/25301905/files/34.%20Conviction%20Block%20Signal%20and%20Stealth%20Accumulation%20Signal.pdf), read in memory, references and proofs removed (3,961 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. Both signals need each stock's daily number of trades, total traded quantity, deliverable quantity and turnover from the NSE Bhavcopy files. Our data holds only adjusted closes for these purposes, with no Indian stock universe, no trade counts and no delivery data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review conviction-block-stealth-accumulation-aher-2026 --match yes` (or `--match no --note "..."`)
