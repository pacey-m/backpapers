# Volatility Regime Detection: Equities in Calm Regimes, Treasuries in Turbulent Ones (`hmm-vae-vol-regime-rotation-kopytova-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Гибридная модель HMM-VAE для кластеризации временных рядов волатильности (Копытова Надежда Андреевна, Dmitry Patlasov, 2026). https://doi.org/10.17323/ej.2026.44797
- Found by: openalex (`doi:10.17323/ej.2026.44797`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes detecting high-volatility regimes in SPY, EWH and EWU realized volatility, which can be turned into a daily-price regime-timing rule. It is a loose proxy: the intraday 5-minute realized volatility, the HMM and the VAE are replaced by a daily-return volatility measure and a 2-cluster split.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of SPY closes. Implement 1-D 2-means with numpy only (deterministic). Keep the previous state between calls via the position (if currently SPY, the state is calm; if TLT, turbulent); on the first decision after warm-up, start calm unless x_t is above the upper hysteresis band. If hysteresis keeps the state, return the current weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hmm-vae-vol-regime-rotation-kopytova-2026 --match yes` (or `--match no --note "..."`)
