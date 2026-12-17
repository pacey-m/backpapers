# Short-Term Reversal Within Low-Comovement (Distress-Proxy) Stocks (`lowr2-reversal-ls-cheng-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Financial distress and stock comovement (Zhuo June Cheng, Jing Fang, Shiqi Huang, 2026). https://doi.org/10.1080/23270012.2026.2738149
- Found by: openalex (`doi:10.1080/23270012.2026.2738149`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and its distress measure needs accounting data. Its main finding is that distressed stocks have low comovement with the market and are more mispriced, and a price-based proxy for that exists. I implemented a proxy: short-term reversal restricted to low-R² stocks, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Skip stocks with missing returns in the 250-session window. Use simple daily returns. R² equals the squared correlation with SPY. If fewer than 60 stocks qualify, hold the previous weights or stay flat on the first decision. Round the bucket and quintile sizes so each leg has at least 5 names.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowr2-reversal-ls-cheng-2026 --match yes` (or `--match no --note "..."`)
