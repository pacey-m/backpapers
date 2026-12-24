# Brazil Wednesday Effect (EWZ) (`wednesday-effect-brazil-ceretta-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: EFEITO DIA-DA-SEMANA NO MERCADO BRASILEIRO: UMA ANÁLISE SOB A ÓTICA DA LIQUIDEZ, DO RETORNO E DA VOLATILIDADE (Paulo Sérgio Ceretta, Kelmara Mendes Vieira, 2010). https://www.redalyc.org/pdf/4011/401137517002.pdf
- Found by: openalex (`title:efeito dia da semana no mercado brasileiro uma analise sob a otica da liquidez do retorno e da volatilidade`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports that only Wednesday has a significantly positive mean return in Brazilian stocks. That gives a simple calendar rule (long a Brazil ETF from Tuesday's close to Wednesday's close), which can be tested with daily prices. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The position earns the Wednesday session return only. Weight 1.0 is set on Monday decision dates and 0 on all other days (including Tuesday). Check the engine's fill timing so that the position is held from Tuesday close to Wednesday close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review wednesday-effect-brazil-ceretta-2010 --match yes` (or `--match no --note "..."`)
