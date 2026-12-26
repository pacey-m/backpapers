# Long-Horizon Dividend-Yield Market Timing (`longrun-divyield-guasoni-2012`)

- Outcome: **failed** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolios and risk premia for the long run (Paolo Guasoni, Scott Robertson, 2012). https://doi.org/10.1214/11-aap767
- Found by: openalex (`doi:10.1214/11-aap767`); text used: open-access PDF (https://projecteuclid.org/journals/annals-of-applied-probability/volume-22/issue-1/Portfolios-and-risk-premia-for-the-long-run/10.1214/11-AAP767.pdf), read in memory, references and proofs removed (27,547 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly theory, but it gives an explicit long-horizon portfolio for one equity index whose expected return depends on the dividend yield, with calibrated parameters. The dividend yield can be derived from the free S&P 500 total-return and price indices, so the rule can be tested as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align ^SP500TR and ^GSPC on dates where both have a close before taking the 252-row ratios, so the shift counts common sessions. Do not forward-fill a missing latest value from the future; if the latest date lacks either index, use the most recent common date. d(t) is normally about 0.01 to 0.025. The first decision needs at least 504 common sessions of history (252 for the yield plus 252 yield values), which data from 2015 provides before 2018. Use the constants 1.042 and 0.682 as given.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review longrun-divyield-guasoni-2012 --match yes` (or `--match no --note "..."`)
