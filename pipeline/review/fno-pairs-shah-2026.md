# Pair Trading in Indian Single-Stock Futures (`fno-pairs-shah-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Pair Trading in the F&O Segment: A Profitability Analysis (Amit H. Shah, Pratibha A. Jagtap, 2026). https://doi.org/10.5281/zenodo.25823974
- Found by: openalex (`doi:10.5281/zenodo.25823974`); text used: full text (https://zenodo.org/records/25823975/files/pair-trading-in-the-fo-segment-a-profitability-analysis-IJERTV15IS121377.pdf), read in memory, references and proofs removed (1,285 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's strategy is pair trading in single-stock futures on India's National Stock Exchange, a market and instrument not in our data. US stocks would be a different market, and the paper also leaves the entry thresholds and estimation window unclear.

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
      `python -m pipeline review fno-pairs-shah-2026 --match yes` (or `--match no --note "..."`)
