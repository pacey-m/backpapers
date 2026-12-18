# EMA Trend Following on Indonesian Equities (`ema-trend-indonesia-rudiawarni-2019`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Examining Trading Strategies Using Trend Following Indicators for Indonesian Stock Market (Felizia Arni Rudiawarni, Dedhy Sulistiawan, Yie Ke Feliana, 2019). https://doi.org/10.1504/ijtgm.2020.104921
- Found by: openalex (`doi:10.1504/ijtgm.2020.104921`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes an EMA price-crossover trading rule on Indonesian stocks. Implementable with the Indonesia country ETF (EIDO) as a proxy, using a standard EMA length, long or flat. Details are assumptions, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use pandas ewm(span=100, adjust=False) over the available history (about 700 sessions). Return weight 1.0 or 0.0 each day. EIDO has traded since 2010.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ema-trend-indonesia-rudiawarni-2019 --match yes` (or `--match no --note "..."`)
