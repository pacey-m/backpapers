# Systematic Default Probability Timing of Chinese A-Shares (`sdp-china-timing-cai-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Systematic Default Risk and Asset Returns in China: A Point-in-Time Reassessment (Xukai Cai, 2026). https://doi.org/10.2139/ssrn.7710720
- Found by: ssrn (`doi:10.2139/ssrn.7710720`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The paper tests whether an aggregate systematic default probability (SDP) can time the Chinese A-share market. Building SDP needs firm-level liabilities (accounting data) and the prices of the whole A-share cross-section in a Merton model, which no free daily price series in the engine supplies.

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
      `python -m pipeline review sdp-china-timing-cai-2026 --match yes` (or `--match no --note "..."`)
