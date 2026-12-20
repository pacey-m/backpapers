# January-Only Long in US, German, Japanese and Indonesian Equity ETFs (`january-long-four-markets-ulfarizty-2022`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Januari efek di Bursa Efek Indonesia, Bursa Efek Amerika, Bursa Efek Jerman, dan Bursa Efek Jepang sebelum, sesaat dan sesudah pandemi Covid-19 (Zahra Putri Ulfarizty, Siti Komariah, 2022). https://doi.org/10.32670/fairvalue.v5i4.2617
- Found by: openalex (`doi:10.32670/fairvalue.v5i4.2617`); text used: open-access PDF (https://journal.ikopin.ac.id/index.php/fairvalue/article/download/2617/2277), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper finds no January effect, but the calendar rule it tests (hold equities in January only) can be traded with country ETFs for the four markets it studies. I implemented that rule as a January-only long position.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Rules text about holding is simply: weights 0.25 each when the decision date is the last session of December; weights 0 on the last session of January and all other month-ends. Between decisions positions persist (monthly rebalance), so the basket is held from the December month-end through the January month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-long-four-markets-ulfarizty-2022 --match yes` (or `--match no --note "..."`)
