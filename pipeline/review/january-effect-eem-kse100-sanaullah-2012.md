# January Seasonal Effect on Emerging Markets (KSE 100 behavioral anomaly proxy) (`january-effect-eem-kse100-sanaullah-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: How Behavioral Aspects Affect Market Efficiency- Evidence from KSE 100 index (Asif Sanaullah, 2012). https://journalofbusiness.org/index.php/index/article/view/729
- Found by: openalex (`title:how behavioral aspects affect market efficiency evidence from kse 100 index`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes seasonal anomalies in the KSE 100, without saying which. I implemented a January-effect rule on an emerging-market ETF proxy, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision on the last NYSE session of December returns EEM=1.0. The position fills at the next session close, which is roughly the first session of January. The decision at the last session of January sets the weight to 0. All other months return 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review january-effect-eem-kse100-sanaullah-2012 --match yes` (or `--match no --note "..."`)
