# Principal Portfolios: Momentum Cross-Predictability across Futures (`principal-portfolios-kelly-2023`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Principal Portfolios (Bryan Kelly, Semyon Malamud, Lasse Heje Pedersen, 2023). https://doi.org/10.1111/jofi.13199
- Found by: openalex (`doi:10.1111/jofi.13199`); text used: full text (https://research-api.cbs.dk/ws/files/86261459/kelly_et_al_principal_portfolios_publishersversion.pdf), read in memory, references and proofs removed (4,063 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The signal and the prediction matrix use only past prices, and the authors also run the method on futures across commodities, equity indices, government bonds and currencies, which our data covers. The training window must be much shorter than theirs, and the details of the futures test are in an appendix that was not available.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section V.A, Extended Momentum Analysis); our own choice: The exact list of markets and the requirement of a full history window.
- Rule 2: found in the paper (Section V.A, estimation description); our own choice: Calendar month-end rebalancing instead of a 20-day grid.
- Rule 3: found in the paper (Section V.A, signal definition); our own choice: Average ranks for ties.
- Rule 4: found in the paper (Footnote 2, Section I.C); our own choice: The 60-session volatility window and its annualisation.
- Rule 5: found in the paper (Section V.A, training window); our own choice: 30 periods instead of 120.
- Rule 6: found in the paper (Section V.A, after equation (48))
- Rule 7: found in the paper (Table II caption and Figure 3 caption)
- Rule 8: found in the paper (Table II caption); our own choice: The constant multiplier 0.10 and the gross exposure cap of 2.

## Notes from extraction to coding
Compute returns from price ratios of the back-adjusted series. With the decision date at index -1, the formation dates are index -1-20*j for j = 1..30. The oldest needs 60 daily returns before it, so 661 prices in total. A market is eligible only if it has valid prices for all 661 sessions (forward-fill isolated gaps of up to 5 sessions first) and a volatility above zero at every formation date and at t. If fewer than 10 markets are eligible or there are fewer than 661 rows, return all-zero weights. The signal ranks use raw (not volatility-scaled) 20-session returns. Use numpy.linalg.svd. The product u_k v_k' does not depend on the sign convention, so the result is deterministic. No extra skip day is needed in the code because the engine already fills at the next close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review principal-portfolios-kelly-2023 --match yes` (or `--match no --note "..."`)
