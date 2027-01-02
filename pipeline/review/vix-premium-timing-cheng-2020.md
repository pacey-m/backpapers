# VIX Futures Premium Timing (Long/Short) (`vix-premium-timing-cheng-2020`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Volatility Markets Underreacted to the Early Stages of the COVID-19 Pandemic (Ing-Haw Cheng, 2020). https://doi.org/10.1093/rapstu/raaa010
- Found by: openalex (`doi:10.1093/rapstu/raaa010`); text used: full text (https://utoronto.scholaris.ca/server/api/core/bitstreams/e7fb825e-b849-4bba-a308-f999b002f122/content), read in memory, references and proofs removed (3,980 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a long/short timing rule on 1-month VIX futures, and its signal is the futures price minus a forecast of the VIX. Our data have no VIX futures prices, so the signal cannot be computed.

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
      `python -m pipeline review vix-premium-timing-cheng-2020 --match yes` (or `--match no --note "..."`)
