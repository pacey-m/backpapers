# G10 Currency Carry Terciles (interest-rate sorted) (`g10-carry-tercile-stathopoulos-2016`)

- Outcome: **failed** on 2026-12-19 (AI-generated, unverified)
- Paper: Nominal Exchange Rate Stationarity and Long-Term Bond Returns (Andreas Stathopoulos, Adrien Verdelhan, Hanno N. Lustig, 2016). https://red-files-public.s3.amazonaws.com/meetpapers/2017/paper_1633.pdf
- Found by: openalex (`title:nominal exchange rate stationarity and long term bond returns`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2017/paper_1633.pdf), read in memory, cut to the first 200,000 of 234,053 characters
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's bond-return-parity test is not itself a trading rule, and its foreign bond indices are not available in free data. Its benchmark strategy, a G10 currency carry trade sorted by short-term interest rate (long high-rate currencies, short low-rate ones), can be built directly with the engine's forex data and rate differentials.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.39, annual return: 0.031, annual vol: 0.0797
- Where: Table 1 Panel A (12/1950-12/2012), portfolio 3-1 rxFX: mean 3.10%, std 7.97%, SR 0.39, interest-rate-sorted, 3-month holding.

## Notes from extraction to coding
Check the sign convention of the engine's interest-rate difference (assumed base minus quote). Use the value on the decision date only. If fewer than 9 pairs have data, skip the rebalance and keep the current positions. The top-3 and bottom-3 buckets never overlap with nine currencies.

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
      `python -m pipeline review g10-carry-tercile-stathopoulos-2016 --match yes` (or `--match no --note "..."`)
