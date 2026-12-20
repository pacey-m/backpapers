# Diwali and Holi Holiday Window in Indian Equities (`hindu-festival-window-india-sing-2025`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Religious practices and market anomalies: an inquiry into the persistence of the religious holiday effect (Nang Biak Sing, Lalropuii, Rajkumar Giridhari Singh, 2025). https://doi.org/10.1108/xjm-02-2024-0037
- Found by: openalex (`doi:10.1108/xjm-02-2024-0037`); text used: abstract only (open-access PDF: HTTP 403 for https://doi.org/10.1108/xjm-02-2024-0037)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes pre- and post-holiday return effects around Indian religious trading holidays, which can be tested as a calendar rule on an India ETF with hard-coded festival dates. The ETF and the festival choice are our assumptions, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute windows from the session index of INDA. If a festival date is not an NYSE session, use the next session as F. Hold from the third session before F through the second session after F. Festival dates in 2026 beyond available data are simply unused.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hindu-festival-window-india-sing-2025 --match yes` (or `--match no --note "..."`)
