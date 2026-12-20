# Weekend Effect: Short SPY Over the Weekend (`weekend-short-spy-brahmana-2012`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Psychological factors on irrational financial decision making: Case of day‐of‐the week anomaly (Rayenda Khresna Brahmana, Chee‐Wooi Hooy, Zamri Ahmad, 2012). https://doi.org/10.1108/08288661211277317
- Found by: openalex (`doi:10.1108/08288661211277317`); text used: abstract only (open-access PDF: GET http://ir.unimas.my/9679/1/Psychological%20factors%20on%20irrational%20financial%20decision%20making.pdf failed: <urlopen error timed out>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is conceptual, but its subject is the weekend (Monday) day-of-week anomaly, which can be tested as a simple weekend-short rule on daily closes. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Identify weekday from the decision date. The weight is -1 on Thursday (or the session before a Friday-less week's last session), 0 otherwise, so Friday's decision exits. If Friday is a holiday, treat Thursday as the week's last session: set 0 there and short on Wednesday. Generally, short on the second-to-last session of the week and flat on the last session. Avoid shorting if the next session after the week's last session is not the following week's first session.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review weekend-short-spy-brahmana-2012 --match yes` (or `--match no --note "..."`)
