# Shipping Asset-Play: Buy Rock-Bottom, Sell Peak (`shipping-rockbottom-asset-play-goulielmos-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Investment Strategy and the Growth Policy of Greek Shipowners Revealed, 1946-2020 (Αλέξανδρος Μ. Γουλιέλμος, 2020). https://doi.org/10.4236/me.2020.1111125
- Found by: openalex (`doi:10.4236/me.2020.1111125`); text used: open-access PDF (http://www.scirp.org/journal/PaperDownload.aspx?paperID=104293), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly historical description, but it states one tradable rule: buy shipping assets when their price is about 28-31% below their 10-year average (rock-bottom) and sell near the peak. This can be tested on listed shipping stocks with daily prices, as a low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track the held state per ticker from the entry dates and prices the engine provides. Skip any ticker with fewer than 400 sessions of history. Return 'no change' on days without an entry or exit signal. Weights are 1/7 per held stock.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review shipping-rockbottom-asset-play-goulielmos-2020 --match yes` (or `--match no --note "..."`)
