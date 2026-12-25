# Accrual Reliability: Buy Low-Accrual, Short High-Accrual Stocks (`accrual-reliability-richardson-2005`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Accrual reliability, earnings persistence and stock prices (Scott Anthony Richardson, Richard G. Sloan, Mark T. Soliman, İrem Tuna, 2005). https://doi.org/10.1016/j.jacceco.2005.04.005
- Found by: openalex (`doi:10.1016/j.jacceco.2005.04.005`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is built entirely from annual balance-sheet items (changes in operating assets and liabilities, investments and financial debt). No free daily price series can provide or approximate these.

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
      `python -m pipeline review accrual-reliability-richardson-2005 --match yes` (or `--match no --note "..."`)
