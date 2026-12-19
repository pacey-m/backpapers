# Value and Momentum Combination across Futures Asset Classes (`value-mom-futures-combo-cooper-2016`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: A Global Macroeconomic Risk Model for Value, Momentum, and Other Asset Classes (Ilan Cooper, Andreea Mitrache, Richard Priestley, 2020). https://doi.org/10.1017/s0022109020000824
- Found by: openalex (`doi:10.1017/s0022109020000824`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its tradable content is a combination of value and momentum across countries and asset classes, which can be approximated with a cross-sectional long-short rule on CME futures, using price-based proxies for value.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use back-adjusted futures prices as log ratios only. Within each group, long and short counts are max(1, round(n/3)). Eligibility is judged per decision date based on available history. Equal-weight the group sleeves (each 25% gross) even if a group has fewer than 2 eligible markets, in which case that group stays flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review value-mom-futures-combo-cooper-2016 --match yes` (or `--match no --note "..."`)
