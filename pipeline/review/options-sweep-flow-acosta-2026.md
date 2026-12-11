# Filtered Institutional Options Sweep Following (OPRA QuantFlow) (`options-sweep-flow-acosta-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: The Illusion of Unconditional Options Flow: A Market-Wide Causal Study of 13.9 Million OPRA Institutional Bursts, Multi-Leg Contamination, and Multi-Horizon Ex-Ante Expectancy (Gustavo Acosta, 2026). https://doi.org/10.2139/ssrn.7764640
- Found by: ssrn (`doi:10.2139/ssrn.7764640`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper describes a tradable rule: follow filtered aggressive options sweeps, optionally conditioned on negative dealer gamma. Its signal comes entirely from the OPRA trade-and-quote tape (sweep flags, NBBO, open interest, deltas, dealer gamma), and no free daily price series can provide or approximate that data.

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
      `python -m pipeline review options-sweep-flow-acosta-2026 --match yes` (or `--match no --note "..."`)
