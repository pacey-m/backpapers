# Double Short of Leveraged Gold ETFs (UGL and GLL) (`gold-letf-double-short-guo-2015`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Understanding the Tracking Errors of Commodity Leveraged ETFs (Kevin Guo, Tim Leung, 2016). https://arxiv.org/abs/1610.09404
- Found by: arxiv (`arxiv:1610.09404#double-short-of-gold-etfs-ugl-and-gll`); text used: full text (https://arxiv.org/pdf/1610.09404), read in memory, references and proofs removed (1,893 characters)
- One of several strategies in this paper: Double short of gold ETFs (UGL and GLL): Short UGL (2x gold) and GLL (-2x gold) at weight -0.5 each, hold 5 sessions and reset weekly.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors define and backtest a static double short of the 2x and -2x gold ETFs, which our data can copy with the same two funds. It uses the same rule as the energy and oil entries, but on gold, a different underlying whose returns should move differently.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 1 (outline of the paper) and Section 4)
- Rule 2: found in the paper (Section 4, backtest of the strategy)
- Rule 3: found in the paper (Section 4, discussion of Figure 9); our own choice: Resetting on consecutive calendar weeks instead of overlapping rolling 5-day periods
- Rule 4: found in the paper (Section 4, opening paragraph); our own choice: Holding cash when a price is missing

## Notes from extraction to coding
On every weekly call return {UGL: -0.5, GLL: -0.5}, even if the target is unchanged, so that drifted weights are reset. If either ticker has a missing price on the decision date, return zero weights for both. No lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review gold-letf-double-short-guo-2015 --match yes` (or `--match no --note "..."`)
