# Taiwan January Bonus Effect (EWT in January) (`january-bonus-taiwan-ewt-chen-2017`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: The role of house money effect and availability heuristic in investor behavior (Chieh-Shuo Chen, Jia‐Chi Cheng, Fang-Chi Lin, Chih‐Wei Peng, 2017). https://doi.org/10.1108/md-10-2016-0725
- Found by: openalex (`doi:10.1108/md-10-2016-0725`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a January seasonal in Taiwanese stocks driven by Chinese New Year bonuses. This can be tested with a calendar rule on the iShares MSCI Taiwan ETF (EWT), although only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On the last session of December target EWT=1.0; at the next month-end (January) target 0 and stay at 0 until the next December month-end. Weights are 0 for all other months.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-bonus-taiwan-ewt-chen-2017 --match yes` (or `--match no --note "..."`)
