# Long Bitcoin While Price-Based Bitcoin Sentiment Is Optimistic (`btc-optimism-proxy-anamika-2021`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Does Sentiment Impact Cryptocurrency? (Anamika Anamika, Madhumita Chakraborty, Sowmya Subramaniam, 2021). https://doi.org/10.1080/15427560.2021.1950723
- Found by: openalex (`doi:10.1080/15427560.2021.1950723`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The ^VIX signal cannot be combined with a crypto universe, because a strategy must run on one calendar. The Sentix and Baker-Wurgler data are also unavailable. The testable core is the abstract's finding that Bitcoin appreciates when Bitcoin investors are optimistic, so the survey is replaced with a price-based optimism proxy on BTC-USD alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only BTC-USD. If fewer than 50 closes are available, hold cash. Compare the close with the mean of the last 50 closes including today.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-optimism-proxy-anamika-2021 --match yes` (or `--match no --note "..."`)
