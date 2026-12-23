# Fading Positive News-Jump Overreaction (Metaverse Disclosure Proxy) (`disclosure-overreaction-fade-aharon-2022`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Real returns from unreal world? Market reaction to Metaverse disclosures (David Y. Aharon, Ender Demir, Smadar Siev, 2022). https://doi.org/10.1016/j.ribaf.2022.101778
- Found by: openalex (`doi:10.1016/j.ribaf.2022.101778`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0275531922001647/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's tradable result is a short-term positive overreaction to disclosure news that fully reverses within 30 days. SEC disclosure data is not available, so I test a price-only proxy: fade large positive abnormal-return jumps in S&P 500 stocks, hedged with SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date per short and exit after 21 sessions. Ignore new triggers for names already held. Compute the SPY hedge weight each day as the sum of absolute short weights, and return 'no change' for the shorts between events. Cap total short exposure at 0.5 by skipping the smallest-jump candidates. Skip stocks with NaNs in the 3-day window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review disclosure-overreaction-fade-aharon-2022 --match yes` (or `--match no --note "..."`)
