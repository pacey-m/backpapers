# FOMC Announcement-Window Long Magnificent Seven, Hedged with SPY (`fomc-window-mag7-hedged-ling-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Federal Reserve Monetary Policy Shocks and Stock Market Reactions: Evidence from the Magnificent Seven (Tai-Hu Ling, Ai-Yee Ooi, Siti Nur Aqilah Ab Wahab, 2026). https://doi.org/10.47772/ijriss.2026.101200389
- Found by: openalex (`doi:10.47772/ijriss.2026.101200389`); text used: open-access PDF (https://rsisinternational.org/journals/ijriss/uploads/vol10-iss12-pg5795-5807-202612_pdf.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's only tradable finding is a positive abnormal return for the Magnificent Seven stocks on FOMC announcement day and the day after (CAAR [0;1] of about 1.4%). That can be tested with daily closes by holding the stocks across announcements, hedged with SPY so that it isolates the abnormal return.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: The paper reports CAAR (1.42% for [0;1]) but no Sharpe ratio.

## Notes from extraction to coding
Map each FOMC date to its position in the NYSE session index (D). A decision date t is active if t is one of the sessions D-2, D-1 or D. On active dates return the target weights (+1/7 per stock, -1 SPY). On all other dates return all zeros. If a FOMC date is not a session, skip it. Stocks all have history from 2016 so warm-up is not an issue.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fomc-window-mag7-hedged-ling-2026 --match yes` (or `--match no --note "..."`)
