# Environmental Legitimacy Benchmark Ranking (`environmental-legitimacy-ranking-vakkur-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Environmental Legitimacy from Longitudinal Benchmarking Data: Corporate Implications (Nicholas Vakkur, PhD, Tiffany Herrera, Simcha Pollard, PhD, Kenneth Cromer, PhD, Mary Irene Dereshiwsky, 2026). https://doi.org/10.2139/ssrn.7702218
- Found by: ssrn (`doi:10.2139/ssrn.7702218`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The abstract says environmental legitimacy, built from longitudinal firm-level environmental benchmarking data, predicts equity returns. That signal needs proprietary environmental disclosure or benchmarking data, which no free daily price series can supply, even approximately.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review environmental-legitimacy-ranking-vakkur-2026 --match yes` (or `--match no --note "..."`)
