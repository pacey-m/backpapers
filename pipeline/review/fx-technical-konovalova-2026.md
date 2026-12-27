# Moving-Average Crossover on Major Currency Pairs (`fx-technical-konovalova-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: EVALUATING THE EFFECTIVENESS OF SPECULATIVE STRATEGIES USED BY RETAIL INVESTORS IN THE FOREX MARKET (М.Е. Коновалова, О.Ю. Кузьмина, Н. Н. Лоторева, М. С. Кшнякина, Е.В. Слесаренко, 2026). https://doi.org/10.26730/2587-5574-2026-4-66-75
- Found by: openalex (`doi:10.26730/2587-5574-2026-4-66-75`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper evaluates technical-indicator speculation in the retail Forex market, which can be tested on daily currency pairs. Only the abstract is available and it names no indicators, so a standard moving-average crossover on the major pairs is assumed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the full target weights on every daily decision. Compute the averages on each pair's last 50 non-missing closes. Compare the two averages directly; an exact tie gives zero weight. The interest-rate differential is not used in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fx-technical-konovalova-2026 --match yes` (or `--match no --note "..."`)
