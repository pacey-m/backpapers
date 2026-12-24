# Failed-Breakout Liquidity-Sweep Reversal on ES and NQ Futures (`failed-breakout-sweep-es-nq-tadesse-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Why Most Retail Trading Strategies Fail: The Limits of Mechanical Trading and the Possible Role of Discretion (Nehemiah Tadesse, 2026). https://doi.org/10.2139/ssrn.7806641
- Found by: ssrn (`doi:10.2139/ssrn.7806641`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests mechanical ICT/price-action rules on ES and NQ futures, and only the abstract is available. A close-only daily proxy of one such rule (a failed-breakout / liquidity-sweep reversal) can be built on ES=F and NQ=F, so I implement that with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track per-market entry date and entry-day close. Early exit compares the current close to close[t-1] as of the entry day (the sweep close), i.e. the stored reference close from entry day minus one session. Skip signals while a position is open. Decisions at close t, fills at next session close per engine. Needs at least 22 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review failed-breakout-sweep-es-nq-tadesse-2026 --match yes` (or `--match no --note "..."`)
