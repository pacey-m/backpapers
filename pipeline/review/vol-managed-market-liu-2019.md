# Volatility-Managed Stock Market without Look-Ahead Bias (`vol-managed-market-liu-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility-Managed Portfolio: Does It Really Work? (Fang Liu, Xiaoxiao Tang, Guofu Zhou, 2019). https://doi.org/10.3905/jpm.2019.1.107
- Found by: openalex (`doi:10.3905/jpm.2019.1.107`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a volatility-timing rule on the aggregate stock market with the look-ahead bias removed, which needs only daily prices of a broad index ETF. The details are filled in with the standard inverse-variance specification.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Daily returns come from pct_change of the closes; drop the first NaN. The first month in the window is usually partial and is dropped if it has fewer than 15 returns. Pairs must be truly consecutive calendar months. Use the sample standard deviation (ddof=1) for both series. If V(t) is zero or not finite, or the standard deviation of the raw managed returns is zero, hold no position. The month just ended is complete because the decision is made on its last session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-managed-market-liu-2019 --match yes` (or `--match no --note "..."`)
