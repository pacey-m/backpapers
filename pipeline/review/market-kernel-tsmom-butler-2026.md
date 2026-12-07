# Market-Level Nonlinear (Kernel Regression) Time Series Momentum (`market-kernel-tsmom-butler-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: Idiosyncratic Market Effects in Global Time Series Momentum (Andrew Butler, Maciej Zawadzki, Adam Butler, 2026). https://arxiv.org/abs/2611.15646
- Found by: arxiv (`arxiv:2611.15646`); text used: arXiv HTML (https://arxiv.org/html/2611.15646)
- Model: claude-opus-5-5
- Decision: replicate. The signals (1-, 6- and 12-month volatility-adjusted momentum and per-market kernel regressions of forward volatility-adjusted returns) need only daily prices. They can be computed for liquid ETF proxies of the paper's futures sectors. The main compromise is that each per-market model is trained on the roughly 700 sessions the engine provides instead of data back to 1950, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.6, annual return: None, annual vol: 0.2
- Where: Section 4.4 text and Figure 8(b): Market Nonlinear model, simple average of the 1-, 6- and 12-month momentum models, net Sharpe 0.60 over the out-of-sample period Jan 1995 - Jun 2026; results scaled to 20% volatility (Section 4). Global Linear gives 0.54 on the same basis.

## Notes from extraction to coding
Compute everything on the price window passed in; drop leading NaNs per ticker. For each market: x_n,s series via rolling sum and rolling std (ddof=1) over n returns; sigma_hat via ewm(span=40, adjust=True).std() of returns. Response y_m,s uses r shifted by -2 (r_{s+2}) divided by sigma_hat_s: build z_s = r_{s+2}/sigma_hat_s, then y_m,s = rolling sum of z over s..s+m-1 (a forward sum) / sqrt(m). Keep only s with all needed values non-NaN and s+m+1 <= last index. Binning: clip to [-10,10], bin width 20/256, centre = -10 + (floor((x+10)/width)+0.5)*width; clip the bin index to [0, 255] so x = 10 maps to the last bin. Nadaraya-Watson: vectorise as w = exp(-0.5*((X_train[:,None]-x_eval[None,:])/0.3)**2); pred = (w*y).sum(0)/w.sum(0); with the mirrored data the denominator is never zero. Evaluate the weekly and monthly models at the last 5 and 21 feature values; if any of those x values are NaN, average the available ones. If the trailing portfolio volatility is zero or NaN (all raw positions zero), return all-zero weights. On the very first decisions, if fewer than 250 rows are available everywhere, weights are zero. Note that warm-up needs 252 + 21 + about 250 sessions; with data from 2015 this is satisfied by 2018. Daily refit cost: 32 x 9 regressions of about 850 points (after mirroring) against at most 21 evaluation points is cheap.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review market-kernel-tsmom-butler-2026 --match yes` (or `--match no --note "..."`)
