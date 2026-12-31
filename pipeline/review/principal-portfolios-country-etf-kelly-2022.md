# Principal Portfolios: Momentum Cross-Predictability across US Size and Value (`principal-portfolios-country-etf-kelly-2022`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Principal Portfolios (Bryan Kelly, Semyon Malamud, Lasse Heje Pedersen, 2023). https://doi.org/10.1111/jofi.13199
- Found by: openalex (`doi:10.1111/jofi.13199#principal-portfolios-on-us-size-and-value-etfs`); text used: full text (https://research-api.cbs.dk/ws/files/86261459/kelly_et_al_principal_portfolios_publishersversion.pdf), read in memory, references and proofs removed (4,063 characters)
- One of several strategies in this paper: Principal portfolios on US size and value ETFs: The paper's main equity setting on proxies: the top three principal portfolios from 20-day momentum ranks, monthly, on nine US size-by-style ETFs (IVE, IVV, IVW, IJJ, IJH, IJK, IJS, IJR, IJT), with returns measured relative to their equal-weighted average.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's first empirical application (Section V.A) builds principal portfolios on the 25 Fama-French size and value portfolios from a 20-day momentum rank, which needs only prices. Size and value ETFs can stand in for those portfolios, although the training window must be much shorter.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section V.A, p. 373); our own choice: The nine ETF proxies
- Rule 2: found in the paper (Section V.A, p. 373); our own choice: Rebalancing at month-end
- Rule 3: found in the paper (Section V.A, p. 373); our own choice: Average rank for ties
- Rule 4: found in the paper (Footnote 20, p. 373)
- Rule 5: found in the paper (Section V.A, p. 373); our own choice: Fewer blocks because of the history limit, and the minimum of 12
- Rule 6: found in the paper (Introduction, p. 350)
- Rule 7: found in the paper (Section I.F, p. 356)
- Rule 8: found in the paper (Figure 3 caption, p. 377); our own choice: No rescaling of the average
- Rule 9: found in the paper (Section V.A, p. 374)

## Notes from extraction to coding
Use positional session offsets in the price window, with t as the last row (index n-1). The pair k needs rows n-1-20k, n-1-20k-20 (return block and signal date) and n-1-20k-40 (signal lookback), so K = min(120, the number of k >= 0 with n-1-20k-40 >= 0). Use only rows where all nine prices exist. The product u_k (v_k' S) does not depend on the SVD sign convention, so no sign fixing is needed. Use numpy.linalg.svd, whose V' rows are v_k. S[t] is computed with the same ranking function as the training signals. Gross exposure stays below 1, so no cap is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review principal-portfolios-country-etf-kelly-2022 --match yes` (or `--match no --note "..."`)
