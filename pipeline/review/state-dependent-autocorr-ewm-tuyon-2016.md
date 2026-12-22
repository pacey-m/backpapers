# Market-State-Dependent Weekly Momentum/Reversal on Malaysia (EWM) (`state-dependent-autocorr-ewm-tuyon-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Behavioural finance perspectives on Malaysian stock market efficiency (Jasman Tuyon, Zamri Ahmad, 2016). https://doi.org/10.1016/j.bir.2016.01.001
- Found by: openalex (`doi:10.1016/j.bir.2016.01.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2214845015300703/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports that Bursa Malaysia price predictability differs by market state (bull vs bear). That can be turned into a state-dependent autocorrelation rule on the Malaysia country ETF (EWM), implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weekly decision on the last session of the week. Use the weight from the rules, 1.0 or 0.0. Return 0 while there are fewer than 200 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review state-dependent-autocorr-ewm-tuyon-2016 --match yes` (or `--match no --note "..."`)
