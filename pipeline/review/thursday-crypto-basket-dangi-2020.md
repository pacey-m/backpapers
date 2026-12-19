# Thursday Effect in Altcoin Returns (`thursday-crypto-basket-dangi-2020`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Day of the Week Effect in Cryptocurrencies' Returns and Volatility (Vandana Dangi, 2020). https://doi.org/10.51245/rijbr.v5i1.2020.221
- Found by: openalex (`doi:10.51245/rijbr.v5i1.2020.221`); text used: open-access PDF (https://rijbr.in/index.php/1/article/download/221/192), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper finds a significant positive Thursday return in most altcoins (EOS, Ethereum, Bitcoin Cash, Litecoin, XRP). This can be traded as a long-only Thursday rule on Yahoo crypto pairs with daily data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision on date t sets weights that apply from close t+1 to close t+2. So return 0.2 per coin when the decision date is a Tuesday (UTC weekday==1), and zeros on all other days. Verify weekday by the session date's UTC calendar day. All five coins need history from 2017-11-09; the first valid decision is the first Tuesday after all have data. No lookback needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review thursday-crypto-basket-dangi-2020 --match yes` (or `--match no --note "..."`)
