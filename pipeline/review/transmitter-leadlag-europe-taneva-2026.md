# European Transmitter Lead-Lag (DAX/CAC to Other Markets) (`transmitter-leadlag-europe-taneva-2026`)

- Outcome: **published** on 2026-12-15 (AI-generated, unverified)
- Paper: Financial Connectedness in European Equity Markets: ECB Monetary Policy Surprises and Predictive Evidence (Gergana Taneva-Angelova, Atanas Ivanov, 2026). https://doi.org/10.3390/jrfm19121021
- Found by: openalex (`doi:10.3390/jrfm19121021`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It names CAC 40 and DAX as net transmitters, and the closest tradable idea is a lead-lag rule in which their returns predict the other European equity markets, implementable with country ETFs. The paper itself finds limited predictive value, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On weeks with fewer than 6 sessions of history, skip. Weights of the transmitters are always 0. Rebalance only on the last session of each week.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review transmitter-leadlag-europe-taneva-2026 --match yes` (or `--match no --note "..."`)
