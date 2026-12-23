# Winter Solstice Hold on Bitcoin (21 Dec to 19 Mar) (`winter-solstice-hold-btc-skrinjaric-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Does the Croatian Stock Market Have Seasonal Affective Disorder? (Tihana Škrinjarić, Branka Marasović, Boško Šego, 2021). https://doi.org/10.3390/jrfm14020089
- Found by: openalex (`doi:10.3390/jrfm14020089#winter-solstice-hold-on-bitcoin`); text used: open-access PDF (https://www.mdpi.com/1911-8074/14/2/89/pdf?version=1614243052), read in memory
- One of several strategies in this paper: Winter solstice hold on Bitcoin: Long BTC-USD from 21 Dec to 19 Mar and in cash otherwise, checked daily on the crypto calendar.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's winter-hold rule (long from the solstice until spring, cash otherwise) can be applied to Bitcoin on the crypto calendar with daily prices. Bitcoin is a different asset class from the main entry's equity index, so this is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Window is inclusive on 21 Dec through 19 Mar. Use the calendar date of each UTC session. The leap year makes no difference, since the rule is date based. The first decision before 21 Dec 2017 is flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review winter-solstice-hold-btc-skrinjaric-2021 --match yes` (or `--match no --note "..."`)
