# Rule 10b5-1 Preset Repurchase Plan Announcement Drift (`preset-repurchase-announce-bonaime-2020`)

- Outcome: **not_replicable** on 2026-12-24 (AI-generated, unverified)
- Paper: Payout Policy Trade-Offs and the Rise of 10b5-1 Preset Repurchase Plans (Alice A. Bonaimé, Jarrad Harford, David Moore, 2020). https://doi.org/10.1287/mnsc.2019.3322
- Found by: openalex (`doi:10.1287/mnsc.2019.3322`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's tradable idea is an event study of repurchase announcements, where Rule 10b5-1 preset plans earn more positive reactions than open-market programs. Identifying those announcements and the plan type needs SEC filing or news text, which free daily prices cannot supply, even approximately.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review preset-repurchase-announce-bonaime-2020 --match yes` (or `--match no --note "..."`)
