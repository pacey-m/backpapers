# Monthly Relative Inertia Across Futures Pairs (`inertia-futures-pairs-salotra-2026`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Inertia or Reversal? Cost-Aware Optimization of Growth–Value Rotation with Exchange-Traded Funds (Gourav Salotra, Eugene Pinsky, 2026). https://doi.org/10.3390/risks14110262
- Found by: openalex (`doi:10.3390/risks14110262#monthly-relative-inertia-across-futures-pairs`); text used: full text (https://www.mdpi.com/2227-9091/14/11/262/pdf), read in memory, references and proofs removed (12,962 characters)
- One of several strategies in this paper: Monthly relative inertia across futures pairs: Our extension of the paper's rule to other asset classes: each month, in pairs of related futures (GC=F/SI=F, CL=F/BZ=F, ZC=F/ZW=F, LE=F/HE=F, ZF=F/ZB=F, 6A=F/6C=F), go long the contract with the higher return over the month just completed and short the other, with equal notional in each leg and each pair.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's monthly inertia signal (hold whichever of two related assets returned more over the completed month) needs only daily prices and can be applied to other markets, here pairs of related futures. The paper itself tests it only on growth and value equity ETFs, so this entry is an extension and not a result the paper reports.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The choice of all six futures pairs; the paper studies only equity growth and value ETF triplets.
- Rule 2: found in the paper (Section 4.1, Signals and Observation Time, p. 6)
- Rule 3: found in the paper (Section 1, Introduction, p. 1)
- Rule 4: found in the paper (Section 4.1, p. 6); our own choice: Staying flat when there is no previous position.
- Rule 5: found in the paper (Section 5.1, Objective and Assumptions, p. 8); our own choice: Trading the position relative to the 50/50 mix as a long-short spread, and equal capital across the six pairs.
- Rule 6: found in the paper (Section 4.1, p. 6)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The entry trades six futures pairs (metals, energy, grains, livestock, Treasuries, currencies). The paper contains no such strategy: it tests only growth–value ETF rotation in seven equity triplets, which can be computed from the available ETF data. The entry should use those growth/value ETF pairs (e.g. IWF/IWD, IWO/IWN) or be dropped.

## Notes from extraction to coding
Month-end price = last available close in each calendar month within the history passed in; on a rebalance date the current month is complete. Use ratios of the back-adjusted prices only, never price levels. A pair needs both contracts to have prices at the current and previous month-ends; otherwise set both its weights to 0. For an exact tie, walk back through earlier month-ends to the latest non-zero spread and use its sign, which keeps the function stateless; if there is none, the pair is flat. Each of the six pairs always keeps its 1/6 capital share; do not redistribute the share of a flat pair.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review inertia-futures-pairs-salotra-2026 --match yes` (or `--match no --note "..."`)
