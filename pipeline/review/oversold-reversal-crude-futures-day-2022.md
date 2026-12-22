# Oversold Stochastic/RSI Reversal on WTI and Brent Futures (`oversold-reversal-crude-futures-day-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Do Investment Strategies Matter for Trading Global Clean Energy and Global Energy ETFs? (Min-Yuh Day, Yensen Ni, Chinning Hsu, Paoyu Huang, 2022). https://doi.org/10.3390/en15093328
- Found by: openalex (`doi:10.3390/en15093328#oversold-stochastic-reversal-on-crude-and-energy-futures`); text used: open-access PDF (https://www.mdpi.com/1996-1073/15/9/3328/pdf?version=1651572259), read in memory
- One of several strategies in this paper: Oversold stochastic reversal on crude and energy futures: Buy CL=F (WTI crude) and BZ=F (Brent) when the 9-day stochastic K <= 20 or RSI14 <= 30 on daily closes, hold 100 sessions then exit; equal weights, daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's contrarian oversold buy signals (stochastic K<=20, RSI14<=30) can be computed from daily closes. Applied to WTI and Brent futures with a 100-session hold, this is distinct from the main clean-energy momentum entry because it uses a different signal family and different instruments.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track entry date per instrument and count sessions held. Use only closes for the stochastic. Compute the K and D recursion over the full available history window each call. Use explicit 'no change' on days without an entry or exit. The two instruments are managed independently, each at weight 0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review oversold-reversal-crude-futures-day-2022 --match yes` (or `--match no --note "..."`)
