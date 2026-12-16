# Mean Reversion in the Peruvian ADR CPAC (`cpac-mean-reversion-leon-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: ¿Está descontado? Revisión de la eficiencia de mercado en la BVL utilizando Machine Learning (Roberto León Leyva, 2026). https://doi.org/10.71701/m0n38583
- Found by: openalex (`doi:10.71701/m0n38583`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own LSTM triple-barrier model is not specified and fails to beat the no-information rate. Its one tradable finding is mean reversion in CPAC, which a simple price-based mean-reversion rule can test, so I implemented that from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track position entry date to count the 10-session maximum holding period. Need at least 255 sessions of history before the first signal. CPAC is a single stock, so weights are +1, 0 or -1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cpac-mean-reversion-leon-2026 --match yes` (or `--match no --note "..."`)
