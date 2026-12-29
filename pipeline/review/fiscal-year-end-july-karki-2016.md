# Fiscal Year-End Month Effect: Long the Market in July (`fiscal-year-end-july-karki-2016`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Explaining Stock Returns in Nepal: Application of Single and Multi-factor models (Dipesh Karki, Binam Ghimire, 2016). https://ideas.repec.org/a/spt/fininv/v5y2016i3f5_3_3.html
- Found by: openalex (`title:explaining stock returns in nepal application of single and multi factor models`); text used: full text (https://www.scienpress.com/Upload/JFIA%2fVol%205_3_3.pdf), read in memory, references and proofs removed (5,170 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's one calendar finding, significantly higher market returns in July (the month Nepal's fiscal year ends), can be tested with a daily-price timing rule on a proxy market. It is not the November-to-January losers-minus-winners stock sort in the earlier entry, which the paper never tests.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3.2, Seasonality Check, p. 69 (text before Table 6)); our own choice: INDA as the proxy market, and long only
- Rule 2: found in the paper (Section 3.2, Seasonality Check, p. 69); our own choice: Trade timing: buying at the last June close
- Rule 3: found in the paper (Section 3.2, Seasonality Check, p. 69); our own choice: Trade timing: selling at the last July close
- Rule 4: found in the paper (Conclusion, p. 75); our own choice: Cash outside July, with no filters, stops or shorts

## Notes from extraction to coding
Rebalance is D, and orders fill at the next session's close. The decision day is the second-to-last weekday (Monday to Friday) of June or of July, computed from the calendar date alone, without looking at future data. NYSE has no holidays in the last week of June or July, so weekdays equal sessions there. On that June date return {INDA: 1.0}; on that July date return {INDA: 0.0}; on every other date return no change. The strategy starts flat. If the first decision date falls inside July, stay flat until the next June entry.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fiscal-year-end-july-karki-2016 --match yes` (or `--match no --note "..."`)
