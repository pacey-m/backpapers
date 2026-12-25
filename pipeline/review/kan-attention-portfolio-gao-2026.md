# Sharpe-Trained Attention and KAN Allocation across ETFs (`kan-attention-portfolio-gao-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Decision-oriented Portfolio Choice: The Economic Role of Functional Architecture (Haiyang Gao, Shivam Sharma, 2026). https://doi.org/10.2139/ssrn.7816878
- Found by: ssrn (`doi:10.2139/ssrn.7816878`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The model learns portfolio weights from financial information by maximising the Sharpe ratio, and a compact version can be trained on a rolling window of daily ETF prices using numpy alone. Only the abstract is available, so the inputs, architecture details and ETF list are our assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Write the forward and backward passes by hand in numpy (vectorised over 504 samples x 12 assets x 20 lags). No random numbers are used.

Gradient of the objective: with portfolio returns p, mean m, population std s (add 1e-12) and N = 504, dSR/dp_t = 1/(N*s) - m*(p_t - m)/(N*s^3). Then dp_t/ds_it = w_it * (R_i,t+1 - p_t). Backpropagate through the KAN, then through the clip on u1 (zero gradient where clipped) and through the attention: du1/dscore_k = sqrt(20) * alpha_k * (x_k - sum_j alpha_j x_j). Subtract 0.002 * parameter for the L2 term.

At zero initialisation the weights are equal and the attention is uniform. The gradients of a and b are zero on the first step, which is expected.

sigma uses the same 564 returns (504 training days plus the 60-day feature history) for both training and the final prediction. Require 565 returns so that the last training sample (t = decision date minus one) and the earliest sample's 60-day feature are both available. Guard against a zero sigma.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review kan-attention-portfolio-gao-2026 --match yes` (or `--match no --note "..."`)
