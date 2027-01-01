# Delta-Neutral Pair: Long ETF, Short 2x Leveraged ETF, Rebalanced Weekly (`letf-decay-harvest-avellaneda-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Path-Dependence of Leveraged ETF Returns (Marco Avellaneda, Stanley Zhang, 2010). https://doi.org/10.1137/090760805
- Found by: openalex (`doi:10.1137/090760805`); text used: full text (https://www.math.nyu.edu/faculty/avellane/SIAMLETFS.pdf.pdf), read in memory, references and proofs removed (1,788 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper gives a market-neutral hedge between a leveraged ETF and its underlying ETF and tests rebalancing frequencies for the related dynamic replication, all of which needs only daily ETF prices. It is a hedging result rather than a claimed source of profit, and it does not support the earlier idea that this hedged pair harvests variance drag.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, Table 1 caption, p. 593); our own choice: Dropping the six Russell style pairs whose funds no longer trade
- Rule 2: found in the paper (Section 4.2, p. 597)
- Rule 3: found in the paper (Abstract, p. 586); our own choice: Taking the weekly fixed step rather than a delta band, on the last session of the week
- Rule 4: our own choice: Equal weights across pairs, 100% long and 50% short, always invested

## Notes from extraction to coding
Use rebalance W and return the full target weights every week; no state is needed. A pair counts towards N only if both tickers have a price on the decision date; otherwise give both zero weight. Gross exposure is 1.5. The paper's printed hedge ratio omits the factor 1/beta, but its own return equation and its dollar formula (1/beta times the underlying-equivalent notional) imply it, so use a short of half the long.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review letf-decay-harvest-avellaneda-2010 --match yes` (or `--match no --note "..."`)
