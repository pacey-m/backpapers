# Trading on Insider Hedging with Forwards and Collars (`insider-hedging-bettis-2015`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Why Do Insiders Hedge Their Ownership? An Empirical Examination (Carr Bettis, John M. Bizjak, Swaminathan L. Kalpathy, 2015). https://doi.org/10.1111/fima.12083
- Found by: openalex (`doi:10.1111/fima.12083`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The only tradable idea is to treat insiders' forward sales and collars as a warning of weak future returns, and this needs records of individual insider derivative transactions. Daily prices cannot show who hedged or when, and the abstract gives no price-based rule to use as a proxy.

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
      `python -m pipeline review insider-hedging-bettis-2015 --match yes` (or `--match no --note "..."`)
