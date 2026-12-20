# Halloween Effect on Vietnam Equities (VNM ETF) (`halloween-vietnam-etf-friday-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: SEASONALITY IN THE VIETNAM STOCK INDEX (Haven Swint Friday, Nhung Hoang, University-Corpus Christi, 2015). http://www.theibfr2.com/RePEc/ibf/ijbfre/ijbfr-v9n1-2015/IJBFR-V9N1-2015-8.pdf
- Found by: openalex (`title:seasonality in the vietnam stock index`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes calendar rules (a Halloween effect, a strong April and a weak July) that can be tested on a US-listed Vietnam ETF (VNM) with monthly closes. Details are filled in with standard choices and recorded as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
VNM trades since 2009, so the full warm-up is available. Use the calendar month of the decision date; the order executes at the next session close. No lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-vietnam-etf-friday-2015 --match yes` (or `--match no --note "..."`)
