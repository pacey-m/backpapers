# Relief-Gated Relative Rotation between QQQ and DIA (`relief-gated-rotation-xiong-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Relief-Gated Relative Rotation for QQQ-DIA Allocation: Globally Screened Relative States, Fixed Position Mapping, Incremental Interaction Admission, and Walk-Forward Validation (Zheli Xiong, 2026). https://arxiv.org/abs/2607.06117
- Found by: arxiv (`arxiv:2607.06117`); text used: full text (https://arxiv.org/html/2607.06117), read in memory, references and proofs removed (1,963 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's headline rule, RGRR, can be built from Yahoo ETF, VIX and 10-year yield data. It is a loose copy because the score that picks the group weights is not defined in the paper, and the rate-relief-only ablation row is a diagnostic rather than a separate strategy of the author.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.94, annual return: 0.1833, annual vol: None
- Where: Table 15 (also Table 16), RGRR, rolling 2018 OOS (from 2018-06-28), net of 10 bps one-way cost; Sharpe on raw (not excess) daily returns.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1, Introduction)
- Rule 2: found in the paper (Table 3, rel_reversal); our own choice: Relative momentum as a difference of 126-session returns; drawdown from the running peak over all history.
- Rule 3: found in the paper (Table 3, rate_relief and the other macro states); our own choice: The expanding-rank definition of the VIX percentile.
- Rule 4: found in the paper (Section 3.1, below Table 3); our own choice: The 252 minimum for interactions, group scores and the final score.
- Rule 5: found in the paper (Section 4, with Tables 10, 12 and 22)
- Rule 6: found in the paper (Appendix A.5); our own choice: A group score requires all of its members.
- Rule 7: found in the paper (Section 6, equation 8); our own choice: A raw target of 0.5 before the score exists and a starting weight of 0.5.
- Rule 8: found in the paper (Section 4); our own choice: Numbering the blocks from the first session of the price data.
- Rule 9: found in the paper (Section 4); our own choice: Sharpe ratio as the score, the 0.05 penalty size and the tie-break.
- Rule 10: found in the paper (Section 6, below equation 8); our own choice: Carrying the smoothed weight across test blocks.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade only rate_relief, an ablation row. The main strategy, RGRR, is computable from ETFs, ^TNX and VIX: rate_relief, Table 10's nine pairs and Table 12's two triples, with their HAC signs; group lambdas {0.25, 0.5, 0.75, 1} re-selected every 63 days on 756 training days. Only the selection score needs our choice, e.g. turnover-penalised Sharpe. (the paper: "The final stack contains one main effect, nine second-order interactions,")

## Notes from extraction to coding
Align every series to the QQQ/DIA session index and forward-fill missing ^VIX and ^TNX values. Use expanding(min_periods=252) mean and std (ddof=1) on non-NaN values; a zero or NaN std gives NaN. The history must start at the same first session on every call, because block numbering and expanding statistics depend on it. Set the warm-up to about 1,135 sessions so the backtest starts when the first Z exists (about mid-2019); do not shorten any window to start earlier. Everything is causal, so on each call you can build T x 64 arrays of S, Z, u and w once, score each block from rows before its start, then assemble the live u and smooth it. Combinations that are multiples of each other give identical Z; order the candidates with (1,1,1) first and keep the first maximum. In the training score, skip the first session where returns or lagged weights are missing. The 10 bps in the training score only ranks candidates; do not subtract it from the traded weights or returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review relief-gated-rotation-xiong-2026 --match yes` (or `--match no --note "..."`)
