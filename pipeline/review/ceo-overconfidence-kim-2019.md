# Stocks of Firms Led by Overconfident CEOs (`ceo-overconfidence-kim-2019`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Managerial overconfidence and firm profitability (Hyun Ah Kim, Seung Uk Choi, Wooseok Choi, 2019). https://doi.org/10.1080/16081625.2019.1673190
- Found by: openalex (`doi:10.1080/16081625.2019.1673190`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The abstract implies a stock-selection idea (firms with overconfident CEOs earn higher abnormal returns), but identifying those CEOs needs executive compensation or corporate accounting data. Daily prices cannot stand in for it.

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
      `python -m pipeline review ceo-overconfidence-kim-2019 --match yes` (or `--match no --note "..."`)
