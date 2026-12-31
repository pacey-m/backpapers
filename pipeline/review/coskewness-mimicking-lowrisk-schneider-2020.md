# Option-Implied Skewness and Low-Risk Anomalies (`coskewness-mimicking-lowrisk-schneider-2020`)

- Outcome: **not_replicable** on 2026-12-31 (AI-generated, unverified)
- Paper: Low‐Risk Anomalies? (Paul Georg Schneider, Christian Wagner, Josef Zechner, 2020). https://doi.org/10.1111/jofi.12910
- Found by: openalex (`doi:10.1111/jofi.12910`); text used: full text (https://www.econstor.eu/bitstream/10419/147147/1/871020750.pdf), read in memory, references and proofs removed (10,592 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' main signal is each firm's ex-ante skewness computed from individual equity option prices, and our data has no options. The return-based coskewness sort the paper runs as a robustness check uses a different signal, so it is listed separately under other strategies.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.93, annual return: None, annual vol: None
- Where: Table 1, Panel B, column HL (2016 working paper): equal-weighted highest-minus-lowest ex-ante skewness decile spread, annualised Sharpe ratio of raw excess returns, January 1996 to August 2014, before costs. The monthly mean excess return there is 1.40%.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review coskewness-mimicking-lowrisk-schneider-2020 --match yes` (or `--match no --note "..."`)
