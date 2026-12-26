# Crypto Selection by Excess Return-to-Beta (Single Index Model) (`crypto-sim-cutoff-lathashree-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Risk-Return Analysis of Selected Indian Banking Stocks and Optimal Portfolio Selection Using Sharpe's Single Index Model (Lathashree B C, Manoj Kumara N V., 2026). https://doi.org/10.5281/zenodo.25597051
- Found by: openalex (`doi:10.5281/zenodo.25597051#single-index-model-selection-on-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Single Index Model selection on crypto: Apply the same excess return-to-beta cut-off and weighting monthly to large crypto pairs (for example ETH-USD, XRP-USD, LTC-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, LINK-USD), with BTC-USD as the market proxy and signal only, using trailing 12 monthly returns and holding cash when nothing qualifies.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The excess return-to-beta cut-off rule needs only monthly closing prices, so it can be applied to large crypto pairs with BTC-USD as the market proxy. It trades different instruments from the Indian-bank main entry and can move fully to cash.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close = last available daily close in each calendar month up to and including the decision date; do not forward-fill a coin across a whole missing month. Returns use 13 month-end closes, about 400 daily sessions, so keep the warm-up within the 700-session window. Before 13 month-ends exist, return all zeros. Use a stable sort, breaking ERB ties by ticker order. Since ERB > 0 for every kept coin, rank 1 always satisfies ERB_1 > C_1; if numerical issues leave no k or the sum of Z is not positive, hold cash. Include BTC-USD in the returned weights as 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-sim-cutoff-lathashree-2026 --match yes` (or `--match no --note "..."`)
