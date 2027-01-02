# Double Short of Leveraged Crude Oil ETFs (UCO and SCO) (`double-short-crude-oil-letf-guo-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the Tracking Errors of Commodity Leveraged ETFs (Kevin Guo, Tim Leung, 2016). https://arxiv.org/abs/1610.09404
- Found by: arxiv (`arxiv:1610.09404#double-short-of-crude-oil-etfs-uco-and-sco`); text used: full text (https://arxiv.org/pdf/1610.09404), read in memory, references and proofs removed (1,893 characters)
- One of several strategies in this paper: Double short of crude oil ETFs (UCO and SCO): Short UCO (2x WTI crude oil) and SCO (-2x WTI crude oil) at weight -0.5 each, hold 5 sessions and reset weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and backtest a static double short of a 2x long and a 2x inverse crude oil ETF, and both funds are available as daily data. It differs from the DIG/DUG entry in its underlying: crude oil futures rather than oil and gas company shares.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, backtest paragraph after Table 5)
- Rule 2: found in the paper (Section 4, discussion of Figure 9); our own choice: Resetting on the last session of each calendar week instead of using overlapping windows that start every day.
- Rule 3: found in the paper (Section 1, outline of the paper)

## Notes from extraction to coding
On every weekly call return {"UCO": -0.5, "SCO": -0.5}; gross exposure is 1.0. No lookback is needed, so the first position is taken on the first weekly decision of the backtest. If either ticker has no price on the decision date, hold nothing in both (never only one leg). Use adjusted closes, which account for the funds' reverse splits.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review double-short-crude-oil-letf-guo-2015 --match yes` (or `--match no --note "..."`)
