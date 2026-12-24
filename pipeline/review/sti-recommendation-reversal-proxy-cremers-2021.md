# Overreaction Reversal Proxy for Short-Term-Institution Recommendation Mispricing (S&P 500) (`sti-recommendation-reversal-proxy-cremers-2021`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Short‐Term Institutions, Analyst Recommendations, and Mispricing: The Role of Higher Order Beliefs (Martijn Cremers, Ankur Pareek, Zacharias Sautner, 2021). https://doi.org/10.1111/1475-679x.12352
- Found by: openalex (`doi:10.1111/1475-679x.12352`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/1475-679X.12352)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The core signal (consensus recommendations crossed with short-term institutional ownership) cannot be built from prices, so I implement a loose price-only proxy: reversal of stocks with extreme past outperformance or underperformance, within the S&P 500.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights must sum to about 0 net (+1 long, -1 short). Skip stocks with NaN prices in the window. If fewer than 50 stocks are eligible, hold no positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sti-recommendation-reversal-proxy-cremers-2021 --match yes` (or `--match no --note "..."`)
