# Double Short of Leveraged Silver ETFs (AGQ and ZSL) (`double-short-silver-letf-guo-2016`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the Tracking Errors of Commodity Leveraged ETFs (Kevin Guo, Tim Leung, 2016). https://arxiv.org/abs/1610.09404
- Found by: arxiv (`arxiv:1610.09404#double-short-of-silver-etfs-agq-and-zsl`); text used: full text (https://arxiv.org/pdf/1610.09404), read in memory, references and proofs removed (1,893 characters)
- One of several strategies in this paper: Double short of silver ETFs (AGQ and ZSL): Short AGQ (2x silver) and ZSL (-2x silver) at weight -0.5 each, hold 5 sessions and reset weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper backtests a double short of the 2x and -2x silver ETFs, and both funds have daily prices. It uses the same construction as the gold, oil and energy entries but on another commodity, so it is not a copy on the same instrument.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, caption of Fig. 9)
- Rule 2: found in the paper (Section 4, backtest paragraph)
- Rule 3: found in the paper (Section 4, caption of Fig. 9); our own choice: Resetting on calendar week-ends instead of rolling overlapping 5-day windows.

## Notes from extraction to coding
Weekly rebalance. Return {AGQ: -0.5, ZSL: -0.5} on every rebalance date on which both tickers have a valid close; otherwise hold nothing. Always return the target weights (never 'no change'), so that drift is reset each week. No lookback is needed. Use adjusted closes, since both funds have had splits and reverse splits.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review double-short-silver-letf-guo-2016 --match yes` (or `--match no --note "..."`)
