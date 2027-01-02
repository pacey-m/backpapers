# Bitcoin Power Law Overvaluation Momentum (`btc-powerlaw-momentum-senel-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Bitcoin valuation through power law analysis: Evidence for long-term mean reversion and short-term momentum (Kerem Şenel, Faruk YILMAZ, 2026). https://doi.org/10.17261/pressacademia.2026.2034
- Found by: openalex (`doi:10.17261/pressacademia.2026.2034`); text used: full text (https://doi.org/10.17261/pressacademia.2026.2034), read in memory, references and proofs removed (6,437 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states no portfolio or trading rule, but it measures Bitcoin returns by decile of deviation from an expanding-window power law and reports a direction, which Yahoo's BTC-USD closes can test. This entry trades its short-horizon finding: weekly returns are strongest in the most overvalued decile.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.1, Data and Study Design); our own choice: Yahoo BTC-USD and a decision at each UTC close
- Rule 2: found in the paper (Section 3.2, Model Specification); our own choice: The window starts with our data, not in 2010; base-10 logs follow the paper's equation 4
- Rule 3: found in the paper (Section 3.2, Model Specification)
- Rule 4: found in the paper (Section 3.3, Fair Value Deviations)
- Rule 5: found in the paper (Section 3.3, Fair Value Deviations); our own choice: Ranking only against past and present deviations
- Rule 6: found in the paper (Section 4.5, Weekly Horizon); our own choice: Long only in decile 10, cash otherwise, no short
- Rule 7: found in the paper (Section 3.3, Fair Value Deviations); our own choice: Seven overlapping daily slices

## Notes from extraction to coding
Request the full history (expanding window). Days since genesis = (date - 2009-01-03).days. Drop missing closes. The expanding regression can be computed with cumulative sums of x, y, x*x and x*y, where x = log10(days) and y = log10(close). The first deviation is at the 10th close. The rank of day s uses only deviations up to s, including its own (count of values <= dev_s divided by the count of values). Compute the flags for the last 7 days from the history passed in, so no state is needed between calls. The weight is k/7 with k from 0 to 7.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-powerlaw-momentum-senel-2026 --match yes` (or `--match no --note "..."`)
