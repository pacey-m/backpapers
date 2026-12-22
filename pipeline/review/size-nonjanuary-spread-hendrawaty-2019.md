# Size Effect in Non-January Months (IWM minus SPY) (`size-nonjanuary-spread-hendrawaty-2019`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Testing of January Effect, the Day of the Week Effect, and Size Effect: a Study of LQ45 Stocks in Indonesia Stock Exchange (Ernie Hendrawaty, R.A. Fiska Huzaimah, 2019). https://doi.org/10.15294/jdm.v10i2.20620
- Found by: openalex (`doi:10.15294/jdm.v10i2.20620`); text used: abstract only (open-access PDF: HTTP 404 for https://journal.unnes.ac.id/nju/index.php/jdm/article/download/20620/10056)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, the testable core is the size effect that appears in non-January months, which can be tested with a US small-minus-large ETF spread. The paper's LQ45 data is not available, so this is a loose proxy, and the rules are implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
At each month-end, check whether the next calendar month is January (the decision date is in December). If so, return zero weights; otherwise return IWM +0.5 and SPY -0.5.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review size-nonjanuary-spread-hendrawaty-2019 --match yes` (or `--match no --note "..."`)
