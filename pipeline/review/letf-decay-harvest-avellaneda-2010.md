# Delta-Neutral 2x ETF Pairs on Treasuries and Precious Metals (`letf-decay-harvest-avellaneda-2010`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: Path-Dependence of Leveraged ETF Returns (Marco Avellaneda, Stanley Zhang, 2010). https://doi.org/10.1137/090760805
- Found by: openalex (`doi:10.1137/090760805#delta-neutral-2x-etf-pairs-on-bonds-and-metals`); text used: full text (https://www.math.nyu.edu/faculty/avellane/SIAMLETFS.pdf.pdf), read in memory, references and proofs removed (1,788 characters)
- One of several strategies in this paper: Delta-neutral 2x ETF pairs on bonds and metals: The same weekly hedge (long the ETF, short half as many dollars of its 2x fund) applied to Treasuries and precious metals: TLT/UBT, IEF/UST, GLD/UGL and SLV/AGQ, equally weighted.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Section 4.2 defines a delta-neutral position, long an ETF and short its leveraged fund in the ratio 1/β, rebalanced when the net delta leaves a band. Daily ETF prices are enough to apply that rule unchanged to Treasury and precious-metal pairs.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.2, p. 597); our own choice: The choice of bond and metal pairs, equal weighting and the 25% long leg per pair.
- Rule 2: found in the paper (Section 4.2, p. 598); our own choice: The 25% and -12.5% NAV sizes.
- Rule 3: found in the paper (Section 4.2, p. 598); our own choice: Defining notional as the value of the long leg and checking at daily closes.
- Rule 4: found in the paper (Section 4.2, p. 598); our own choice: Checking and resetting each pair independently within one portfolio.

## Notes from extraction to coding
Each pair has its own last-reset date, and the band test uses price ratios from the close at which that reset traded (the session after the decision). If the engine exposes current holdings, compute net exposure directly from them: |1 - 2*|w_L|/w_S|, with w_S the ETF weight and w_L the fund weight. Otherwise keep the last reset date per pair deterministically, without letting it depend on where the 700-session window begins. When only some pairs breach, the others must not be traded: return their current drifted weights (price drift divided by portfolio NAV drift), or use a per-instrument 'no change' if the engine has one. Do not reset the untouched pairs to 25% and -12.5%. While a reset order is still pending (decided today, not yet filled), do not trigger it again. Open all pairs on the first decision date. If a price is missing, leave that pair unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review letf-decay-harvest-avellaneda-2010 --match yes` (or `--match no --note "..."`)
