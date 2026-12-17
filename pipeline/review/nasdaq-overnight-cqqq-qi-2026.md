# Nasdaq Day Return to China Tech Overnight Return (`nasdaq-overnight-cqqq-qi-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Overnight or Intraday? Transmission Channels of Nasdaq Shocks to China's Tech Sector (Xiao Qi, 2026). https://doi.org/10.54097/zs6g2f45
- Found by: openalex (`doi:10.54097/zs6g2f45`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a Nasdaq-to-China-tech overnight transmission effect. It can be tested by trading a US-listed China tech ETF overnight on the sign of the Nasdaq's same-day return, using ETF intraday data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Position is flat between 09:35 and 15:59. On the first session there is no previous close, so skip it. If the QQQ return is exactly 0, stay flat. CQQQ may have thin early-minute volume, so use the 09:35 bar close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review nasdaq-overnight-cqqq-qi-2026 --match yes` (or `--match no --note "..."`)
