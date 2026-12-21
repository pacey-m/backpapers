# December Effect in Indian Equities via INDA (`december-effect-inda-kumar-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Efficient Market Hypothesis and Calendar Effects: Empirical Evidences from the Indian Stock Markets (Harish Kumar, Rachna Jawa, 2017). https://papers.ssrn.com/sol3/Delivery.cfm/SSRN_ID2981633_code2637921.pdf?abstractid=2981633&mirid=1&type=2
- Found by: openalex (`title:efficient market hypothesis and calendar effects empirical evidences from the indian stock markets#december-effect-india-etf`); text used: abstract only (no open full text)
- One of several strategies in this paper: December effect India ETF: Long INDA from the last session close of November to the last session close of December each year, cash otherwise; monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports a significant December effect in NIFTY 50 returns, which can be traded as a calendar rule on the India ETF INDA with free daily prices. It is a different signal from the paper's Wednesday-effect main entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight is 1.0 if the decision date's month is November or December, else 0. The November month-end decision sets 1.0 and the December month-end decision sets 0. INDA has traded since 2012, so history is sufficient and no warm-up is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review december-effect-inda-kumar-2017 --match yes` (or `--match no --note "..."`)
