# G10 Currency Carry plus Momentum Composite Long-Short (`fx-carry-momentum-composite-nucera-2021`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Currency Risk Premia Redux (Federico Nucera, Lucio Sarno, Gabriele Zinna, 2021). https://doi.org/10.1093/rfs/hhad049
- Found by: openalex (`doi:10.1093/rfs/hhad049`); text used: abstract only (open-access PDF: HTTP 403 for https://academic.oup.com/rfs/advance-article-pdf/doi/10.1093/rfs/hhad049/50513543/hhad049.pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is an asset-pricing study, but its latent pricing-kernel factors resemble the tradable G10 carry and momentum slope factors. An equal-weight carry-plus-momentum long-short portfolio of G10 currencies can be built from the engine's FX data. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ranks with ties: use average ranks. For a pair, the sign for the non-USD currency is +1 when it is the base and -1 when it is the quote (invert the return and the rate difference). Build pair weights by accumulating each currency's weight onto its pair with that sign, and skip USD.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-momentum-composite-nucera-2021 --match yes` (or `--match no --note "..."`)
