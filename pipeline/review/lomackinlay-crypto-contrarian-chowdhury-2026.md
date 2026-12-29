# Weekly Cross-Sectional Contrarian on Large Cryptocurrencies (Weighted Relative Strength) (`lomackinlay-crypto-contrarian-chowdhury-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Momentum and Contrarian Returns in Cryptocurrency Investments (Shah Saeed Hassan Chowdhury, Rashida Sharmin, 2026). https://doi.org/10.26710/jafee.v12i4.4193
- Found by: openalex (`doi:10.26710/jafee.v12i4.4193`); text used: full text (https://publishing.globalcsrc.org/ojs/index.php/jafee/article/download/4193/2285), read in memory, references and proofs removed (4,148 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's zero-cost weighted relative strength portfolio needs only weekly cryptocurrency prices, and 18 of its 19 coins can be taken from Yahoo pairs. Its finding is that the reverse (contrarian) side earns money, and the one-week version is the first one it defines.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and Methodology, Data, p. 907); our own choice: Sunday as the weekly observation day; omission of EDS
- Rule 2: found in the paper (Data and Methodology, Data, p. 907)
- Rule 3: found in the paper (Formation of Portfolios, p. 907)
- Rule 4: found in the paper (Analysis of Results, p. 913)
- Rule 5: our own choice: Multiplier of 10 and gross exposure cap of 2
- Rule 6: found in the paper (Formation of Portfolios, p. 908)

## Notes from extraction to coding
Use the daily crypto session index: the formation return is log(close[-1] / close[-8]). Do not forward-fill a coin whose series has stopped; a coin with NaN at either end is excluded and gets weight 0, and Q counts only valid coins. If Q < 2, return all zeros. Compute the average over the valid coins only, so weights sum to zero. Apply the multiplier of 10 first, then the gross cap of 2. The first decision is the first week end with 8 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review lomackinlay-crypto-contrarian-chowdhury-2026 --match yes` (or `--match no --note "..."`)
