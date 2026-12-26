# Crypto Crash-Linkage Timing (`tail-linkage-crypto-bibi-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: On-Chain Contagion Intelligence for Hybrid Portfolio Construction: A Temporal Heterogeneous Graph Transformer with Decision-Focused, Liquidity-Adjusted CVaR Optimization across Tokenized and Traditional Assets (Faiza Bibi, Muhammad Usman Malik, Muhammad Maroof Ajmal, Noheed Khan, 2026). https://doi.org/10.62270/jimrs.v7i4.16
- Found by: openalex (`doi:10.62270/jimrs.v7i4.16#lower-tail-connectedness-crypto-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Lower-tail connectedness crypto timing: Monthly on BTC-USD, ETH-USD and LTC-USD: measure how strongly the coins move together on their worst days over a trailing window, hold an equal-weight basket when this tail linkage is below its recent median and cash when it is above. It is derived from the paper's suggestion that tail-specific connectedness should set crypto exposure limits.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Lower-tail co-movement among BTC, ETH and LTC can be computed from daily crypto closes, and it gives a distinct monthly in-or-out timing signal. Only the abstract is available, so the exact rule rests on documented assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the crypto month-end (calendar) dates found in the price index. The 12 preceding month-ends are the last index date of each of the 12 calendar months before the decision month. A window is valid only if it has 180 non-missing returns for all three coins (drop rows with any missing price before computing returns). Select tail days with a stable sort (np.argsort with kind='stable') on the returns in date order and take the first 18. The measure takes discrete values (multiples of 1/54), so compare with a small tolerance (current <= median + 1e-12 means invested). Return all-zero weights, not 'no change', when out or during warm-up.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tail-linkage-crypto-bibi-2026 --match yes` (or `--match no --note "..."`)
