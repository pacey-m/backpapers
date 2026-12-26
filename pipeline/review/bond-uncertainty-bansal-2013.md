# Treasury Timing on Inflation versus Growth Uncertainty (`bond-uncertainty-bansal-2013`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Long-Run Risks Explanation of Predictability Puzzles in Bond and Currency Markets (Ravi Bansal, Ivan Shaliastovich, 2013). https://doi.org/10.1093/rfs/hhs108
- Found by: openalex (`doi:10.1093/rfs/hhs108`); text used: open-access PDF (https://red-files-public.s3.amazonaws.com/meetpapers/2012/paper_778.pdf), read in memory, references and proofs removed (5,743 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper shows that Treasury excess returns are higher when inflation uncertainty is high and lower when growth uncertainty is high. Its survey-based measures are not available, but both can be roughly proxied with daily ETF prices to give a long/short Treasury timing rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute daily returns with pct_change on the aligned IEF, TIP and SPY closes and drop rows with missing values. Use ddof=1 for all standard deviations. A signal needs at least 63 + 504 returns (about 567 sessions, within the 700-session window); return zero weights if there are fewer or if either standardisation has zero standard deviation. TIP and SPY are signal-only and must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-uncertainty-bansal-2013 --match yes` (or `--match no --note "..."`)
