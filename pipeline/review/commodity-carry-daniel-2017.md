# Commodity Futures Carry (Above vs Below Median Roll Yield) (`commodity-carry-daniel-2017`)

- Outcome: **published** on 2027-01-01 (AI-generated, unverified)
- Paper: The Carry Trade: Risks and Drawdowns (Kent Daniel, Robert J. Hodrick, Zhongjin Lu, 2017). https://doi.org/10.1561/104.00000051
- Found by: openalex (`doi:10.1561/104.00000051#cross-sectional-futures-carry`); text used: full text (https://doi.org/10.3386/w20433), read in memory, references and proofs removed (7,371 characters)
- One of several strategies in this paper: Cross-sectional futures carry: The same high-minus-low carry rule applied to commodity futures (energy, metals, grains, softs, livestock): each month-end, go long the third of markets with the highest annualised roll yield and short the third with the lowest, in equal weights.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper has no commodity strategy of its own (it trades only G10 currencies), but its dollar-neutral carry rule (long above the median carry, short below it, equal sizes) can be applied unchanged to commodity futures. The roll yield is the futures counterpart of the forward discount that the paper uses to define the carry position.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Unconditional Results); our own choice: The commodity futures universe and front contract; the paper uses G10 currencies only.
- Rule 2: found in the paper (Section 1, Introduction); our own choice: Roll yield as the commodity counterpart of the forward discount; the paper applies this to currencies only.
- Rule 3: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades); our own choice: Median taken over commodity roll yields.
- Rule 4: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades); our own choice: Applied to all commodity markets above and below the median.
- Rule 5: found in the paper (Section 6, Dollar Neutral and Pure Dollar Carry Trades)
- Rule 6: found in the paper (Section 8, Drawdown Analysis)

## What a second reading of the paper found
Sent back for correction before the code was written.

- The paper contains no commodity futures carry strategy, by median or by thirds. It trades only G10 currencies; other asset markets appear only in a footnote citing Koijen et al. Since G10 pairs and interest rates are available, the rules should implement the paper's currency carry (interest differential versus USD, monthly), not commodity roll yield.

## Notes from extraction to coding
Rebalance monthly. Drop markets whose roll yield is NaN on the decision date (or that have no price), and compute N and the median over the remaining ones only. If fewer than 2 markets remain, return zero weights. With an odd N the median market has weight 0, and ties at the median also get 0. Use the roll yield as given by the engine, without smoothing or seasonal adjustment. Never use back-adjusted price levels in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review commodity-carry-daniel-2017 --match yes` (or `--match no --note "..."`)
