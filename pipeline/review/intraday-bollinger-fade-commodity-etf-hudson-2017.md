# Intraday 15-Minute Bollinger Fade on Gold, Silver and Oil ETFs (`intraday-bollinger-fade-commodity-etf-hudson-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Sampling frequency and the performance of different types of technical trading rules (Robert S. Hudson, Frank McGroarty, Andrew Urquhart, 2017). https://doi.org/10.1016/j.frl.2016.12.015
- Found by: openalex (`doi:10.1016/j.frl.2016.12.015#intraday-bollinger-reversion-on-commodity-etfs`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1544612316303026)
- One of several strategies in this paper: Intraday Bollinger reversion on commodity ETFs: On 15-minute bars of GLD, SLV and USO, fade closes more than 2 standard deviations from the 20-bar mean, exit at the mean, and be flat at the close (intraday, I).
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's mean-reversion rules can be tested on 15-minute bars of commodity ETFs. The Bollinger fade with an intraday-only holding horizon is a different signal and horizon from the main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build 15-minute bars from 1-minute data. Use sample std (ddof=1); if s == 0, skip. Keep a per-ETF position state: the long exit is close >= mean, the short exit is close <= mean. Skip entries at 15:45. At 'close-1', output zeros. Return 'no change' otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review intraday-bollinger-fade-commodity-etf-hudson-2017 --match yes` (or `--match no --note "..."`)
