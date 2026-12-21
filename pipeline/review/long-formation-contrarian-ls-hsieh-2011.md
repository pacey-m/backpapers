# Long-Formation Contrarian Winner/Loser Portfolios (JSE overreaction, tested on S&P 500) (`long-formation-contrarian-ls-hsieh-2011`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Tests of the Overreaction Hypothesis and the Timing of Mean Reversals on the JSE Securities Exchange (JSE): the Case of South Africa (Heng-Hsing Hsieh, Kathleen Hodnett, 2011). https://www.econstor.eu/bitstream/10419/49035/1/665966563.pdf
- Found by: openalex (`title:tests of the overreaction hypothesis and the timing of mean reversals on the jse securities exchange jse the case of south africa`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a De Bondt-Thaler style winner/loser contrarian strategy with long formation periods. JSE stocks are not available, but the rule can be tested on point-in-time S&P 500 members with daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least ~501 sessions of history; the engine gives up to ~700. Use only stocks with full data in the window. If fewer than 50 stocks qualify, hold cash. Equal weight within each leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review long-formation-contrarian-ls-hsieh-2011 --match yes` (or `--match no --note "..."`)
