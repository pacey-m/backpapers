# Conviction Block and Stealth Accumulation Signals (NSE) (`conviction-block-stealth-accumulation-aher-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Conviction Block Signal and Stealth Accumulation Signal: AI-Assisted Multi-Dimensional Market Microstructure Framework for Informed Trading Detection on the NSE (Rohan Rajendra Aher, 2026). https://doi.org/10.5281/zenodo.25301904
- Found by: openalex (`doi:10.5281/zenodo.25301904`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signals (CBS and SAS) need average trade size (traded quantity divided by number of trades) and delivery quantity for NSE stocks. No free daily price series provides these, and the engine has no volume or trade-count data.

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
      `python -m pipeline review conviction-block-stealth-accumulation-aher-2026 --match yes` (or `--match no --note "..."`)
