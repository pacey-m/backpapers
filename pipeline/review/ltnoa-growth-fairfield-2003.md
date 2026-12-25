# Growth in Long-Term Net Operating Assets (`ltnoa-growth-fairfield-2003`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Accrued Earnings and Growth: Implications for Future Profitability and Market Mispricing (Patricia M. Fairfield, J. Scott Whisenant, Teri Lombardi Yohn, 2003). https://doi.org/10.2308/accr.2003.78.1.353
- Found by: openalex (`doi:10.2308/accr.2003.78.1.353`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is the annual change in balance-sheet net operating assets, split into accruals and long-term growth. It is pure accounting data, and no price-based series approximates it in a way that would still test the paper's idea.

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
      `python -m pipeline review ltnoa-growth-fairfield-2003 --match yes` (or `--match no --note "..."`)
