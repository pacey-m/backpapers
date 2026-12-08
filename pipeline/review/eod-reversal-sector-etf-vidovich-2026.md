# End-of-Day Reversal Across Sector ETFs (Last Half Hour) (`eod-reversal-sector-etf-vidovich-2026`)

- Outcome: **published** on 2026-12-08 (AI-generated, unverified)
- Paper: The End-of-Day Reversal After 2019: A Pre-Registered Test on S&P 500 Stocks Excluding Heavily Traded Names (Alex Vidovich, Zivana Zerjal, 2026). https://arxiv.org/abs/2611.09286
- Found by: arxiv (`arxiv:2611.09286`); text used: arXiv PDF (https://arxiv.org/pdf/2611.09286), read in memory
- Model: claude-opus-5-5
- Decision: replicate. The paper tests an end-of-day cross-sectional reversal: rank stocks on their return from the prior close to 3:00 p.m., then go long losers and short winners from 3:30 p.m. to the close. The engine supports intraday trading for US-listed ETFs but not for the point-in-time S&P 500 universe, so we test the same rule on a fixed cross-section of Select Sector SPDR ETFs as a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 30-minute bars. P(15:00) is the close of the bar labelled 14:30-15:00, and the prior close is the close of the previous session's 15:30-16:00 bar. On the first session there is no prior close, so return no position. Skip any day without a 15:30-16:00 bar (early closes) or where any of the nine ETFs is missing the 14:30 bar or the prior close. With 9 ETFs, q takes the values -0.5, -0.375, ..., 0.5; mean(q) is 0, so the weights are -q / sum(|q|). The middle ETF gets weight 0. At close-1, return all zeros so the positions are flat at the close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review eod-reversal-sector-etf-vidovich-2026 --match yes` (or `--match no --note "..."`)
