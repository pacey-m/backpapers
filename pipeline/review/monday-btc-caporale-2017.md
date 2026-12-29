# Bitcoin Monday Effect (`monday-btc-caporale-2017`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: The Day of the Week Effect in the Crypto Currency Market (Guglielmo Maria Caporale, Alex Plastun, 2019). https://doi.org/10.1016/j.frl.2018.11.012
- Found by: openalex (`doi:10.1016/j.frl.2018.11.012`); text used: full text (http://bura.brunel.ac.uk/bitstream/2438/17208/3/FullText.pdf), read in memory, references and proofs removed (1,113 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The authors' only trading strategy is a calendar rule, buying Bitcoin at the start of Monday and selling at the end of Monday, which daily BTC-USD closes on the 24/7 calendar reproduce directly. The one-line description of the existing entry was correct.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 4, Empirical results, p. 4)
- Rule 2: found in the paper (Section 4, Empirical results, p. 4)
- Rule 3: found in the paper (Abstract)
- Rule 4: our own choice: Position size of 100% of NAV (the paper uses a fixed lot); the absence of filters and stops follows the paper's simple open-and-close rule.

## Notes from extraction to coding
Use the calendar weekday of the last date in the history (Monday=0 ... Sunday=6). If it is Saturday (5), return {BTC-USD: 1.0}; on every other day return a weight of 0. The one-session execution lag then gives exactly the Sunday-close to Monday-close return. No lookback or warm-up is needed, and the first decision follows the same rule.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monday-btc-caporale-2017 --match yes` (or `--match no --note "..."`)
