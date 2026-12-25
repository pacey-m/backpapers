# OSINT-Driven Buy-Low, Sell-High Investing (`osint-investing-landry-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Buy Low, Sell High: An OSINT-Driven Approach to Strategic Investment and Market Intelligence (Marie-Soleil Seshat Landry (Marie Landry Spy Shop), 2026). https://doi.org/10.5281/zenodo.22298992
- Found by: openalex (`doi:10.5281/zenodo.22298992`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The framework picks and times investments from SEC filings, earnings-call transcripts, fundamental valuation and judgement about sentiment, none of which daily prices can supply. The abstract states no concrete, mechanical trading rule.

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
      `python -m pipeline review osint-investing-landry-2026 --match yes` (or `--match no --note "..."`)
