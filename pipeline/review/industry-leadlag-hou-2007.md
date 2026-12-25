# Big-to-Small Lead-Lag Within Sectors (`industry-leadlag-hou-2007`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Industry Information Diffusion and the Lead-lag Effect in Stock Returns (Kewei Hou, 2007). https://doi.org/10.1093/revfin/hhm003
- Found by: openalex (`doi:10.1093/revfin/hhm003`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The core signal (last period's return of an industry's big firms predicts its small firms) needs only prices. Large-cap and small-cap sector ETFs approximate it, although the sectors are much broader than the paper's industries.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find the previous week's last session from the history index: take the latest date whose ISO (year, week) differs from that of the decision date. Do not use a fixed 5-session offset, because holiday weeks are shorter. Rank only pairs where both ETFs have a valid close on the decision date and the large-cap ETF has one on the prior week-end. If fewer than 6 pairs are valid, set all weights to 0. Use a stable sort so ties follow the listed pair order. The large-cap ETFs must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review industry-leadlag-hou-2007 --match yes` (or `--match no --note "..."`)
