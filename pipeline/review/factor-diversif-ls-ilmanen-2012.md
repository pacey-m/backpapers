# Cross-Asset Long-Short Momentum and Carry Factor Diversification (`factor-diversif-ls-ilmanen-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: The Death of Diversification Has Been GreatlyExaggerated (Antti S. Ilmanen, Jared Kizer, 2012). https://doi.org/10.3905/jpm.2012.38.3.015
- Found by: openalex (`doi:10.3905/jpm.2012.38.3.015`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract argues for diversifying across long-short style factors (momentum, carry) over several asset classes. This can be tested with futures prices and roll yield, so I built a cross-asset momentum plus carry long-short portfolio from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight within a sleeve: for each group, long instruments get +1/k and shorts -1/k with k=floor(n/2); multiply by 0.75/4 per sleeve per group, where this already gives sleeve gross 0.75 when summed over 4 groups with gross 2 per group is halved (use 0.375/4*... ensure each factor sleeve's total gross equals 0.75, then sum the two sleeves). Drop instruments with insufficient history from their group; skip a group if fewer than 2 instruments remain.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review factor-diversif-ls-ilmanen-2012 --match yes` (or `--match no --note "..."`)
