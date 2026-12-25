# Semantic Shift in News Coverage and Chinese Stock Returns (`semshift-liu-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Semantic Shift and the Cross‐Section of Stock Returns in China (Yi Liu, Xuan Wang, Ximing Yin, Keqin Li, 2026). https://doi.org/10.1111/fire.70090
- Found by: openalex (`doi:10.1111/fire.70090`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.2139/ssrn.6902802)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The sorting signal is a firm-level measure of how the language in news coverage shifts, built by a language model from millions of Chinese news articles. No free daily price series can provide or approximate it, and the stocks are Chinese shares outside the engine's stock universe.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review semshift-liu-2026 --match yes` (or `--match no --note "..."`)
