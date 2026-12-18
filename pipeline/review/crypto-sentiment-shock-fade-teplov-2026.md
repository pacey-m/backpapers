# Crypto Sentiment-Shock Fade on BTC (price-based fear/greed proxy) (`crypto-sentiment-shock-fade-teplov-2026`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Behavioral Spillovers from Cryptocurrency Markets to High-Risk Equity Segments (Теплов Андрей Сергеевич, Anastasiia A. Dergileva, 2026). https://doi.org/10.15826/vestnik.2026.25.4.040
- Found by: openalex (`doi:10.15826/vestnik.2026.25.4.040`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's own sentiment index (CFGI) is not free price data, but its short-term finding (a rise in crypto sentiment is followed by negative returns) can be approximated with a BTC price-based sentiment proxy and traded as a contrarian rule. This is a loose proxy built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use at least 365+33 days of history for the z-scores; stay flat until enough data exists. The position is a single-asset weight in {-1, 0, +1}. Track entry date for the 5-session exit; the signal is computed at close t and fills at the next close per the engine.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-sentiment-shock-fade-teplov-2026 --match yes` (or `--match no --note "..."`)
