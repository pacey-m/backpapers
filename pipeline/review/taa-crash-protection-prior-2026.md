# Tactical Asset Allocation with Canary Crash Protection (`taa-crash-protection-prior-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: The long-term efficiency of tactical asset allocation: Evidence from 86 systematic strategies (1995–2025) (Francesc Prior, Emili Vizuete–Luciano, Alexander Cruz-Zayash, Marc Ferrer-Canteli, 2026). https://doi.org/10.1016/j.iref.2026.105748
- Found by: openalex (`doi:10.1016/j.iref.2026.105748`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1059056026008610/pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper compares many tactical allocation rules and concludes that those with strong crash protection do well, and such a rule needs only daily ETF prices. Only the abstract is available, so we test a standard published crash-protection rule (momentum with a canary signal) as a proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are the last available close of each calendar month, with the decision date as p0. At least 13 month-ends are needed; return all-zero weights until every one of the 15 ETFs has that history. VWO is both a canary and a risky asset, and LQD is both risky and defensive, so sum weights by ticker. Break ranking ties by the order the tickers are listed in the rules.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review taa-crash-protection-prior-2026 --match yes` (or `--match no --note "..."`)
