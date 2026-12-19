# January Effect in Indonesian Equities (EIDO proxy) (`january-effect-idx-sectors-joga-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: ANALISIS FENOMENA JANUARY EFFECT TERHADAP RETURN PASAR DI BURSA EFEK INDONESIA (Joga, 2010). http://ejurnal.stie-atmabhakti.ac.id/index.php/RMA/article/view/74
- Found by: openalex (`title:analisis fenomena january effect terhadap return pasar di bursa efek indonesia`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January calendar effect in Indonesian equities. It can be tested by holding an Indonesia ETF only during January, which is a clear calendar rule on free daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
EIDO has traded since 2010. On the first December month-end in the data, go long. Weight is 1.0 only when the decision date falls in December, and 0.0 otherwise.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-idx-sectors-joga-2010 --match yes` (or `--match no --note "..."`)
