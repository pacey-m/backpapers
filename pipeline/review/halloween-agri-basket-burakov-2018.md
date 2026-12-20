# Halloween Effect in Agricultural Commodity Futures Basket (`halloween-agri-basket-burakov-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Is the Halloween Effect Present on the Markets for Agricultural Commodities? (Dmitry Vladimirovich Burakov, Max Freidin, 2018). https://doi.org/10.7160/aol.2018.100203
- Found by: openalex (`doi:10.7160/aol.2018.100203`); text used: open-access PDF (https://online.agris.cz/download-paper/0fc76a66783a4688690b85730a98beab), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Halloween rule (long in winter, short in summer, switching at the end of April/October) can be traded with CME agricultural futures that are in the engine's list. The paper reports only winter-versus-summer return comparisons, so the long-short portfolio is our own construction.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports only average winter vs summer returns per commodity (Tables 1-2), with no strategy Sharpe ratio.

## Notes from extraction to coding
The regime depends only on the calendar month of the decision date: if the month is in Nov-Mar, hold +0.20 per instrument. If the month is in Apr-Sep, hold -0.20 (the April month-end decision sets short; the October month-end decision sets long). Months Oct is long, Apr is short. Concretely: month in {10,11,12,1,2,3} -> +0.2; month in {4,5,6,7,8,9} -> -0.2. Skip any instrument without price data and keep the others at 0.2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-agri-basket-burakov-2018 --match yes` (or `--match no --note "..."`)
