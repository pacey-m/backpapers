# Weekly Cross-Sectional Contrarian Strategy on Futures (`contrarian-futures-chowdhury-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Momentum and Contrarian Returns in Cryptocurrency Investments (Shah Saeed Hassan Chowdhury, Rashida Sharmin, 2026). https://doi.org/10.26710/jafee.v12i4.4193
- Found by: openalex (`doi:10.26710/jafee.v12i4.4193#weekly-cross-sectional-contrarian-on-futures`); text used: full text (https://publishing.globalcsrc.org/ojs/index.php/jafee/article/download/4193/2285), read in memory, references and proofs removed (4,148 characters)
- One of several strategies in this paper: Weekly cross-sectional contrarian on futures: The same one-week weighted relative strength reversal across equity-index, Treasury, energy, metal, grain, livestock and currency futures (ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, ZW=F, LE=F, HE=F, 6E=F, 6J=F and similar). Each week it buys the markets below the cross-sectional average return and shorts those above it, weighted by the gap.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's weighted relative strength reversal (one-week formation, one-week holding) needs only past returns, so it can be applied unchanged to a cross-section of futures.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Data and Methodology, Data, p. 907); our own choice: The list of futures markets; the paper uses 19 cryptocurrencies.
- Rule 2: found in the paper (Data and Methodology, Data, p. 907)
- Rule 3: found in the paper (Formation of Portfolios, p. 907)
- Rule 4: found in the paper (Analysis of Results, p. 913)
- Rule 5: our own choice: The constant multiplier of 50 and the gross exposure cap of 2.
- Rule 6: found in the paper (Formation of Portfolios, p. 908); our own choice: Choosing the one-week version among the six.

## Notes from extraction to coding
Use a decision on the last session of week t: formation return = ln(P_t / P_prev), where P_prev is the close on the last session of the preceding calendar week found in the history. Do not forward-fill across weeks for a market missing either price; give it weight 0 and exclude it from the average and from Q. If fewer than 2 markets are valid, or there is no previous week, hold nothing. Prices are back-adjusted, so use only ratios. Apply the multiplier first, then the gross cap of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-futures-chowdhury-2026 --match yes` (or `--match no --note "..."`)
