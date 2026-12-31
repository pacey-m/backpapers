# 200-Day Moving Average Long-or-Out Rule on Futures (`ma200-futures-schindler-2010`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Testing the Predictability and Efficiency of Securitized Real Estate Markets (Felix Schindler, Nico B. Rottke, Roland Füss, 2010). https://doi.org/10.1080/10835547.2010.12089867
- Found by: openalex (`doi:10.1080/10835547.2010.12089867#200-day-moving-average-rule-on-futures`); text used: full text (https://madoc.bib.uni-mannheim.de/2477/1/dp09054.pdf), read in memory, references and proofs removed (7,712 characters)
- One of several strategies in this paper: 200-day moving average rule on futures: Apply the same daily long-or-out rule (long while above the 200-day average) in equal slices to futures across asset classes: ES=F, ZN=F, CL=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F and 6J=F.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines a daily moving-average timing rule (Section 4, with the 200-day line as its long-term version): in the market above the average, out below it. It needs only daily prices, so it can be applied unchanged to futures across asset classes.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4.1, Moving Average Trend Indicators); our own choice: The choice of the ten futures markets (the paper uses real estate indices).
- Rule 2: found in the paper (Section 4.1); our own choice: Including today's close in the 200-day window.
- Rule 3: found in the paper (Section 4.1); our own choice: Keeping the previous state on a tie; the estimate of time out of the market.
- Rule 4: our own choice: Equal fixed slices of 10% per market; the paper evaluates each index separately.
- Rule 5: found in the paper (Section 4.1); our own choice: Execution at the next session's close and no rebalancing between signal changes.

## Notes from extraction to coding
A market needs 200 valid closes before it has a state; until then its weight is 0. Drop missing values per market before taking the last 200 closes. The state must be deterministic from the price history. On a tie, find the last earlier session where the close differed from its own 200-day average; if there is none, treat the market as out. To decide whether anything changed, compare today's ten states with the states computed for the previous session, or with the current holdings. Always emit weights on the first decision. When any state changes, return the full set of ten target weights (0.10 or 0). Use only ratios or comparisons of the back-adjusted prices.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review ma200-futures-schindler-2010 --match yes` (or `--match no --note "..."`)
