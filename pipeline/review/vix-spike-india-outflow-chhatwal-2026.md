# VIX-Spike Flight-to-Safety: Short India vs US After Global Fear Spikes (`vix-spike-india-outflow-chhatwal-2026`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Behavioral Dimensions of FPI: Do Global Risk Sentiments Influence Indian Inflows? (Hritika Chhatwal, 2026). https://journalskart.com/journals/dias-technology-review/article/view/1350
- Found by: openalex (`title:behavioral dimensions of fpi do global risk sentiments influence indian inflows`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core claim is that VIX spikes cause larger FPI outflows from India than VIX declines cause inflows. Weekly closes for US VIX, an India ETF and SPY are enough to test this as a risk-off rotation rule, built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use weekly (last session of week) closes. Weights are decided on the week's last session and execute at the next session's close. Need at least 53 weekly VIX observations of history before the first signal; return all zeros until then. If INDA or SPY is missing on the decision date, return zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-spike-india-outflow-chhatwal-2026 --match yes` (or `--match no --note "..."`)
