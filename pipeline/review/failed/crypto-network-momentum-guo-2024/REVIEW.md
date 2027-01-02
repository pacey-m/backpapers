# Inter-Crypto Momentum within Network Communities (`crypto-network-momentum-guo-2024`)

- Outcome: **failed** on 2027-01-02 (AI-generated, unverified)
- Paper: A Time-Varying Network for Cryptocurrencies (Li Guo, Wolfgang Karl Härdle, Yubo Tao, 2024). https://arxiv.org/abs/2108.11921
- Found by: arxiv (`arxiv:2108.11921`); text used: full text (https://arxiv.org/html/2108.11921), read in memory, references and proofs removed (19,138 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a daily long-short crypto strategy: momentum spillover within communities estimated from return predictability and coin technology. It can be built from daily crypto prices plus a small fixed table of each coin's algorithm and proof type, but only loosely: far fewer coins, fills one day later, and several open parameters.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2.1); our own choice: The 30-coin Yahoo list, the eligibility requirement and the 12-coin minimum.
- Rule 2: found in the paper (Section 2.1, equation (1)); our own choice: BIC penalty choice, adaptive exponent of 1 and within-window standardisation.
- Rule 3: found in the paper (Section 3.2, equation (10)); our own choice: The fixed attribute table written into the code.
- Rule 4: found in the paper (Section 3.1, equation (4)); our own choice: Zero matrix when there are no links.
- Rule 5: found in the paper (Appendix F, equation (S19)); our own choice: Using singular values for the asymmetric Laplacian, and zero padding for ineligible coins.
- Rule 6: found in the paper (Section 3.2, Remark 1 and equations (11)-(12)); our own choice: Kernel order 4 for the data and the polynomial form of the weights.
- Rule 7: found in the paper (Section 3.2 and Appendix F, equation (S18)); our own choice: T counted up to the decision date, the observed matrix for the largest element, and the definition of W_max.
- Rule 8: found in the paper (Section 3.5 and Algorithm 1); our own choice: Deterministic initialisation of the k-medians.
- Rule 9: found in the paper (Section 4.2); our own choice: Excluding coins alone in their community.
- Rule 10: found in the paper (Section 4.2); our own choice: 100% of NAV per side and floor(n/4) coins per quartile.
- Rule 11: found in the paper (Section 4.2)

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules fix the smoothing bandwidth at 5 days, a value from the simulations. The paper's empirical method is adaptive (Appendix F, S18): each date, take the largest r ≤ T/2 with ‖Ŝ_r − Ŝ_ρ‖ ≤ 4·W_max·√(N‖S_t‖∞/max(ρ,1)) for every ρ<r. Use that rule, on past matrices only. (the paper: "We employ the same method (see supplement appendix F) and construct the estimator")

## Notes from extraction to coding
Attribute table (algorithm; proof type). Use 'none' to mean no algorithm column is set for that coin.
BTC SHA-256; PoW. ETH Ethash/Keccak-256; PoW. XRP none; RPCA. LTC Scrypt; PoW. XLM none; SCP. XMR CryptoNight; PoW. DASH X11; PoW. ETC Ethash/Keccak-256; PoW. ZEC Equihash; PoW. DOGE Scrypt; PoW. XEM none; PoI. BTS SHA-512; DPoS. DGB Multiple; PoW. SC Blake2b; PoW. DCR BLAKE-256; PoW/PoS. LSK none; DPoS. WAVES none; LPoS. XVG Multiple; PoW. STEEM none; DPoS. SYS SHA-256; PoW. RDD Scrypt; PoS. BCH SHA-256; PoW. ADA none; PoS. VTC Lyra2REv2; PoW. MONA Lyra2REv2; PoW. REP Ethash/Keccak-256; PoW (Ethereum token). NMC SHA-256; PoW. PPC SHA-256; PoW/PoS. BLK Scrypt; PoS. BCN CryptoNight; PoW.

History: this is an expanding window, so the function needs all history so far. Cache S_s per date (with its eligible set), because every later decision day reuses it. Build matrices for any earlier dates not yet in the cache. T counts only dates that have a matrix.

Lasso speed: all regressions of a date share the same lagged design matrix Z (rows = usable pairs in the 360-day window, columns = eligible coins), so run coordinate descent for all targets at once. With G = Z'Z/n and c_i = Z'y_i/n, loop over predictor j, soft-threshold the whole row of coefficients for j across targets with threshold lambda_i * w, and keep the own-lag coefficient at zero. Use a warm-started grid of about 25 log-spaced penalties from each target's lambda_max down to 0.001 x lambda_max. BIC = n*log(RSS/n) + (number of non-zero coefficients)*log(n). The OLS weights also exclude the own lag. Guard against a zero OLS coefficient (infinite weight) and against zero-variance return windows (drop that coin).

Kernel: with j = -i = 0..r and x = j/r, write w = sum_k c_k x^k for k = 0..d, d = min(3, r). Solve G c = (1,0,..,0) with G[m,k] = mean over j of x^(m+k). For r = 0 the weight is 1. Then S_hat_(t,r) = (1/(r+1)) sum_k c_k r^(-k) M_k(r), where M_k(r) = sum over j <= r of j^k S_(t-j), which numpy.cumsum gives for all r at once. The coefficients depend only on r, so cache them. Bandwidths up to 3 all give S_t.

Bandwidth search: test r from floor(T/2) downward and stop at the first r that satisfies the condition against all rho < r. The Frobenius norm is an upper bound on the spectral norm, so compute it vectorised over rho and take exact spectral norms only where it exceeds the threshold. Do not simply hard-code r = floor(T/2).

k-medians: start with the row of the first eligible coin (BTC when present), then add farthest points until there are 4 centres. Assign each row to the nearest centre, update centres as coordinate-wise medians rescaled to unit length, and stop when the labels no longer change or after 100 iterations.

Break ranking ties by ticker order. If a listed ticker has no Yahoo data or stops updating, it simply becomes ineligible; do not forward-fill long gaps into zero returns. The journal name and the 2024 year come from general knowledge, not from the paper text, and should be checked.

## Validation
- Code attempts: 1 (passed on the first try: no)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-network-momentum-guo-2024 --match yes` (or `--match no --note "..."`)
