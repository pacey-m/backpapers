# Minimum-Variance Allocation with Noise-Robust Intraday Covariances (`hf-covariance-allaj-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: On asset-allocation and high-frequency data: are there financial gains from using different covariance estimators? (Erindi Allaj, Maria Elvira Mancino, 2019). https://doi.org/10.1080/03610918.2019.1643882
- Found by: openalex (`doi:10.1080/03610918.2019.1643882`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a tactical allocation driven by covariance matrices estimated from high-frequency returns, which can be approximated with free 1-minute ETF bars. The assets, objective and estimator details are not available, so this is a loose test built on stated assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 1-minute bars. The history must cover 22 sessions of them; if the intraday interface only exposes the current session, store each session's 3x3 covariance matrix in the strategy state at the decision time. A missing minute bar for one ETF needs no filling: its next return spans the gap and is stamped at the later bar's end, which the Fourier estimator handles. Do not forward-fill to a common grid. On early-close days M is smaller and 'close-1' follows the early close. Compute d as a (121 x 3) complex matrix and take S = real(d.T @ conj(d)) / 121, which is positive semi-definite. Skip a session in which any ETF has no bars.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review hf-covariance-allaj-2019 --match yes` (or `--match no --note "..."`)
