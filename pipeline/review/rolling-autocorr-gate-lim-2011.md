# Significance-Gated Rolling Autocorrelation Rule on US Index ETFs (`rolling-autocorr-gate-lim-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Are US stock index returns predictable? Evidence from automatic autocorrelation-based tests (Kian‐Ping Lim, Wei wei Luo, Jae Hwan Kim, 2011). https://doi.org/10.1080/00036846.2011.613782
- Found by: openalex (`doi:10.1080/00036846.2011.613782`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it implies a testable rule: trade US index returns only in windows where rolling autocorrelation is statistically significant. I implemented that as a daily rolling lag-1 autocorrelation rule on SPY, QQQ and DIA, with assumptions listed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need 251 closes to get 250 returns. Weight is 0 until enough history. Use the sample autocorrelation: sum((r_t - m)(r_{t-1} - m)) / sum((r_t - m)^2) over the window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rolling-autocorr-gate-lim-2011 --match yes` (or `--match no --note "..."`)
