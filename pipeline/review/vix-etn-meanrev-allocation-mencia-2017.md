# Daily Long/Short Allocation between Short- and Mid-Term VIX Futures from a Component VIX Model (`vix-etn-meanrev-allocation-mencia-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Volatility-Related Exchange Traded Assets: An Econometric Investigation (Javier Mencía, Enrique Sentana, 2017). https://doi.org/10.1080/07350015.2016.1216852
- Found by: openalex (`doi:10.1080/07350015.2016.1216852`); text used: full text (https://www.cemfi.es/ftp/wp/1501.pdf), read in memory, references and proofs removed (5,835 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's main strategy is a daily long/short allocation between the short-term and mid-term VIX futures indices that maximises the model's conditional Sharpe ratio. It can be tested with VIXY, VIXM and the VIX index, using the authors' published parameter estimates.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.868, annual return: None, annual vol: None
- Where: Table 2, row GSNP-SR, column SR (annualised ex-post), 1 January 2008 to 27 February 2014, working paper p. 27. Daily re-estimated model; no trading costs mentioned.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, p. 11); our own choice: VIXY and VIXM as the instruments
- Rule 2: found in the paper (Section 3.1, p. 9); our own choice: initial values of the recursion
- Rule 3: found in the paper (Section 4.2, p. 14); our own choice: mean parameters fixed at Table 1; shape estimated on the window with a 100-session burn-in
- Rule 4: found in the paper (Section 3.2, p. 10)
- Rule 5: found in the paper (Section 4.1, p. 11); our own choice: settlement calendar and roll-weight convention
- Rule 6: found in the paper (Section 4.1, p. 12); our own choice: model prices used at d; pricing error measured on ETF returns
- Rule 7: found in the paper (Section 4.2, p. 14)
- Rule 8: found in the paper (Section 4.2, p. 14)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules set the expected pricing error to zero. The paper's expected index return adds 0.990 times yesterday's pricing error (Section 4.1-4.2). This is computable: realised VIXY/VIXM return to d minus model return given V_d. Add 0.990 times that residual to m. (the paper: "we assume that ϵt ∼iid N(ρf ϵt−1, Σf)")

## Notes from extraction to coding
Universe is VIXY, VIXM, ^VIX; ^VIX weight is always 0. Use the sessions where ^VIX has a value. Return no position (all zeros) if fewer than 300 VIX sessions are available, or if VIXY or VIXM lacks a close at d or d-1.

Recursion: mu_t uses only X up to t-1. After processing X_d you have q_(d+1), s_(d+1), mu_(d+1). For prices at d, use (q_(d+1), s_(d+1)) and n = sessions after d up to and including settlement. For prices at d+1, first compute q_(d+2) = 0.025 + 0.998*q_(d+1) + 0.224*mu_(d+1)*(e-1) and s_(d+2) = 0.948*s_(d+1) + 0.666*mu_(d+1)*(e-1), and use n-1 (always at least 1).

Pricing error: write one function that returns g(t, e) for a decision date t, using the state (q_(t+1), s_(t+1), mu_(t+1)) and the holdings and contracts defined at t. Then eps = ETF return (close_d / close_(d-1) - 1) - g(d-1, X_d/mu_d), and m = g(d, 1) + 0.990*eps. Use today's shape estimates (nu, d1, d2, hence k) for both calls. eps is the whole residual of day d, not the innovation, so no recursion on eps is needed.

GSNP: gamma_j are the coefficients of the squared polynomial (1, d1, d2), j = 0..4. Let r_j(n) = Gamma(nu+j+n)/Gamma(nu). Then d = sum gamma_j r_j(0), psi = d / sum gamma_j r_j(1), E[e^2] = psi^2/d * sum gamma_j r_j(2), and Var(e) = E[e^2] - 1. k = psiQ / d(dQ) * sum gamma_j(dQ) r_j(1).

Log density: (nu-1)ln e - e/psi - lgamma(nu) - nu ln psi + 2 ln|P(e/psi)| - ln d. Parametrise d1 = a/nu and d2 = b/nu^2 and optimise over (ln nu, a, b) with a deterministic Nelder-Mead. Try two starts, (ln 115, -2.19, 1.15) and (ln(1/sample var), 0, 0), and keep the higher likelihood. Reject parameters with psi <= 0 and floor |P| at a tiny positive number. The paper's Table 1 angles (0.019, 3.137) imply a of about -2.2 and b of about 1.15, but are very sensitive to rounding.

Futures calendar: compute NYSE holidays by rule, including future ones, using only math, numpy and pandas. Settlement is the third Friday of month M+1 minus 30 calendar days. If that Wednesday or that Friday is a holiday, move to the preceding session. Contracts 2 to 7 are the next monthly settlements after contract 1.

The sessions counted for dr and dt are NYSE sessions. On the Tuesday before a settlement, contract 1 is already the following month and dr/dt = 1.

If |z1| + |z2| is zero or not finite, return all zeros.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: forbidden_calls: line 147: attribute '.__getitem__' is not allowed (no dunder attributes); line 120: attribute '.__getitem__' is not allowed (no dunder attributes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review vix-etn-meanrev-allocation-mencia-2017 --match yes` (or `--match no --note "..."`)
