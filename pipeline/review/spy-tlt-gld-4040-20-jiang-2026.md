# Fixed 40/40/20 Mix of US Equities, Long Treasuries and Gold (`spy-tlt-gld-4040-20-jiang-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Risk-Return Effects of Multi-Asset Diversification: Evidence from US Equity, Treasury, and Gold ETFs (Yutong Jiang, 2026). https://doi.org/10.54254/2754-1169/2026.40293
- Found by: openalex (`doi:10.54254/2754-1169/2026.40293`); text used: full text (https://aemps.ewaoa.com/article/view/40293.pdf), read in memory, references and proofs removed (3,757 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's portfolios are fixed-weight mixes of SPY, TLT and GLD rebalanced daily, which daily adjusted closes cover exactly. It is a pure allocation with no trading signal, built here from the 40/40/20 mix the abstract puts forward.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.953, annual return: 0.0883, annual vol: 0.0934
- Where: Table 2, portfolio P4 (40% SPY, 40% TLT, 20% GLD), full sample 2005-2025, daily rebalancing, gross of costs, zero risk-free rate. Table 6 gives 0.768 using the three-month Treasury rate.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Portfolio construction, and Table 1)
- Rule 2: found in the paper (Section 3.2, Portfolio construction)
- Rule 3: found in the paper (Section 3.2, after Table 1)

## Notes from extraction to coding
On every daily decision date return {SPY: 0.40, TLT: 0.40, GLD: 0.20}. Do not return 'no change', because the paper assumes daily rebalancing to target. No lookback or warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spy-tlt-gld-4040-20-jiang-2026 --match yes` (or `--match no --note "..."`)
