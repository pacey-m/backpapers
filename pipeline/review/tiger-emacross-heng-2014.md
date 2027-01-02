# 20/100-Day EMA Crossover on Southeast Asian 'Tiger Cub' Equity Markets (`tiger-emacross-heng-2014`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Trading with Tigers: A Technical Analysis of Southeast Asian Stock Index Futures (Panha Heng, Scott James Niblock, 2014). https://doi.org/10.1080/10168737.2014.928895
- Found by: openalex (`doi:10.1080/10168737.2014.928895`); text used: full text (https://researchportal.scu.edu.au/view/delivery/61SCU_INST/1267275350002368/1367453710002368), read in memory, references and proofs removed (5,342 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and tests a long/short 20/100-day EMA crossover on four Southeast Asian stock index futures and highlights it among its results. The futures are not available, but the signal can be computed on local indices or country ETFs and traded through US-listed country ETFs, which makes it a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data); our own choice: Equal 25% weights across the four markets; country ETFs in place of futures; local cash indices (Indonesia, Malaysia) or the ETF price (Philippines, Thailand) as signal series.
- Rule 2: found in the paper (Section 3.2, equation (4)); our own choice: Seeding each recursion with a simple average of the first n closes.
- Rule 3: found in the paper (Section 3.2, EMA crossovers); our own choice: Taking a position before the first cross, and keeping the previous position on an exact tie.
- Rule 4: found in the paper (Section 3.2, assumptions); our own choice: Execution one session later (engine), and resetting all slices only when a position changes.
- Rule 5: our own choice: The whole rule: cash for a market with too little or stale signal data.

## What a second reading of the paper found
Sent back for correction before the code was written.

- Rules trade price against the 20-day EMA, which never significantly beats buy-and-hold. The authors' successful rule is the EMA(20,100) crossover (significant alpha in Indonesia, Philippines, Thailand). Use: long when the 20-day EMA is above the 100-day EMA, short when below (smoothing 2/20 and 2/100), cash until 100 closes exist. (the paper: "The EMA (20,100) yields the highest net return, whereas MACD produces")

## Notes from extraction to coding
Signal -> traded pairs: ^JKSE->EIDO, ^KLSE->EWM, EPHE->EPHE, THD->THD. The local indices are on the NYSE calendar here and may have NaNs on local holidays or data gaps: drop NaNs per signal series before computing the EMAs. Seed EMA20 with the mean of the first 20 non-NaN closes and recurse with alpha = 0.1; seed EMA100 with the mean of the first 100 non-NaN closes and recurse with alpha = 0.02 (do not use pandas ewm with span, which gives 2/(n+1)). The state is defined only from the 100th close. Derive each market's state from the whole history so ties and the first decision are deterministic (if a tie occurs on the very first comparison, use 0 until the first strict inequality). 'Stale' means the last non-NaN signal value is more than 10 rows before the decision date. To detect a position change, compare today's target vector with the one computed from history up to the previous session, or with the currently held signs. Also send weights on the first decision date. Never give an index ticker a non-zero weight. If an ETF has no price on the date, give it weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tiger-emacross-heng-2014 --match yes` (or `--match no --note "..."`)
