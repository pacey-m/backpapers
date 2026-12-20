# Vietnam April-Long July-Short Seasonal on VNM (`april-long-july-short-vnm-friday-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: SEASONALITY IN THE VIETNAM STOCK INDEX (Haven Swint Friday, Nhung Hoang, University-Corpus Christi, 2015). http://www.theibfr2.com/RePEc/ibf/ijbfre/ijbfr-v9n1-2015/IJBFR-V9N1-2015-8.pdf
- Found by: openalex (`title:seasonality in the vietnam stock index#vietnam-april-long-july-short`); text used: abstract only (no open full text)
- One of several strategies in this paper: Vietnam April-long July-short: On VNM, hold long during April and short during July (flat in other months), using month-end decisions.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a calendar rule (positive April, negative July returns in the VN-Index) that can be traded on the VNM ETF with monthly decisions. It uses a different signal from the Halloween entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On each month-end decision date, look at the month of the NEXT session. Weight is +1 if that month is April, -1 if July, else 0. Equivalently, decide on the last session of March and June, and flatten at the last session of April and July. VNM has traded since 2009, so the history is sufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review april-long-july-short-vnm-friday-2015 --match yes` (or `--match no --note "..."`)
