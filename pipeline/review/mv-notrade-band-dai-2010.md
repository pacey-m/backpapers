# Mean-Variance Target Investing with a No-Trade Band (`mv-notrade-band-dai-2010`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Continuous-Time Markowitz's Model with Transaction Costs (Min Dai, Zuo Quan Xu, Xun Yu Zhou, 2010). https://doi.org/10.1137/080742889
- Found by: openalex (`doi:10.1137/080742889`); text used: open-access PDF (https://arxiv.org/pdf/0906.0678), read in memory, references and proofs removed (7,320 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives an explicit trading rule for one stock and one bond: keep a target-adjusted bond-to-stock ratio inside a time-varying no-trade band. The band can be computed numerically with numpy and tested on a daily equity ETF, using the parameters of the paper's numerical example.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the boundaries once, cache x_s and x_b at every time step, and look them up (nearest step or linear interpolation) at t. Store them indexed by calendar time t, not by time to maturity.

Sanity checks: x_b(0) should be about -1.78 (the paper's example implies this). x_s just before T should be near (1 - mu) * (-(alpha - r + sigma^2)/(alpha - r)) = -1.372. Both boundaries decrease as t rises, and x_b goes to minus infinity near t = 1.6. At t = 0, s_low is about 1.47.

The explicit step is stable for this grid (dt = 0.0005).

The cycle start is the first session in the price window dated in the latest even year that is not after the current year. It is at most about 505 sessions back, so the history limit is enough. Confirm that the window holds at least one session before that date, so that it really is the first session of the year. The first backtest decision in early 2018 falls in the first cycle. If the strategy holds no position when first called mid-cycle, return the replayed weights instead of 'no change'.

Return both SPY and BIL weights together whenever trading. The sum of absolute weights is max(s, 1), which is at most 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review mv-notrade-band-dai-2010 --match yes` (or `--match no --note "..."`)
