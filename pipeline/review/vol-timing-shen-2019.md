# GARCH Volatility Timing on Japan, Global and Asian Equities (`vol-timing-shen-2019`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Volatility Timing in CPF Investment Funds in Singapore: Do They Outperform Non-CPF Funds? (Xiaoyi Shen, Albert K. C. Tsui, Zhaoyong Zhang, 2019). https://doi.org/10.3390/risks7040106
- Found by: openalex (`doi:10.3390/risks7040106`); text used: open-access PDF (https://www.mdpi.com/2227-9091/7/4/106/pdf?version=1571981457), read in memory, references and proofs removed (6,602 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper evaluates fund managers, but it sets out a clear volatility-timing rule (cut market exposure when GARCH conditional volatility is above its average) that can be tested on ETFs tracking its four equity benchmarks. This is our trading-rule translation of a performance study, so confidence is low.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the likelihood for all valid (a, b) pairs at once by vectorising the recursion over the grid (one loop over the 500 observations with numpy arrays of the parameter pairs). Minimise sum(log h + e^2 / h). The next-session forecast is h_next = (1-a-b)*V + a*e_last^2 + b*h_last. Drop dates with missing prices before computing returns. A sleeve needs 501 closes; until all sleeves have them, hold no position in the ones that do not. Track the previous in/out state from current positions (or recompute it) and return 'no change' when no sleeve's state differs.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vol-timing-shen-2019 --match yes` (or `--match no --note "..."`)
