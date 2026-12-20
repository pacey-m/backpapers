# Dollar-Neutral G10 Carry (Top 3 minus Bottom 3) (`dollar-neutral-g10-carry-daniel-2017`)

- Outcome: **failed** on 2026-12-20 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051#dollar-neutral-g10-carry`); text used: abstract only (no open full text)
- One of several strategies in this paper: Dollar-neutral G10 carry: At each month-end, sort the G10 currencies by interest rate, go long the top three and short the bottom three versus USD in equal weights (dollar-neutral), using the G10 USD pairs.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The dollar-neutral G10 carry rule (long top 3 and short bottom 3 currencies by interest rate versus USD, monthly) can be built directly from the engine's G10 currency pairs and interest-rate differences.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Convert pair rate differences to per-currency rates as described (USD = 0). Ties broken alphabetically. Weights are per pair: BASE_USD pairs get +w for a long currency; USD_QUOTE pairs get the opposite sign (long currency means short USD_QUOTE pair).

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dollar-neutral-g10-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
