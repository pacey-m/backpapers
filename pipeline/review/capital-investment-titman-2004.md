# Abnormal Capital Investment and Stock Returns (`capital-investment-titman-2004`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Capital Investments and Stock Returns (Sheridan D. Titman, K.C. John Wei, Feixue Xie, 2004). https://doi.org/10.1017/s0022109000003173
- Found by: openalex (`doi:10.1017/s0022109000003173`); text used: abstract only (open-access PDF: HTTP 403 for https://www.nber.org/papers/w9951.pdf)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The signal is each firm's recent capital expenditure relative to sales compared with its own past level, which requires accounting data. No daily price series can provide or reasonably approximate it.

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
      `python -m pipeline review capital-investment-titman-2004 --match yes` (or `--match no --note "..."`)
