# Overreaction Frequency as a Crisis Signal (SPY/TLT rotation) (`overreaction-frequency-crisis-plastun-2018`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Exploring frequency of price overreactions in the Ukrainian stock market (Alex Plastun, Інна Макаренко, Lyudmila Khomutenko, Yanina V. Belinska, Maryna D. Domashenko, 2018). https://doi.org/10.21511/imfi.15(3).2018.13
- Found by: openalex (`doi:10.21511/imfi.15(3).2018.13`); text used: abstract only (open-access PDF: GET https://businessperspectives.org/images/pdf/applications/publishing/templates/article/assets/10796/imfi_2018_03_Plastun.pdf failed: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1087)>)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It says the frequency of price overreactions signals crises and predicts returns, so I built a rule that counts extreme daily returns and rotates between equities and Treasuries on that count. All thresholds are my assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 271 sessions of history before the first decision. The std window for each day t excludes t itself. Before the signal is available, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review overreaction-frequency-crisis-plastun-2018 --match yes` (or `--match no --note "..."`)
