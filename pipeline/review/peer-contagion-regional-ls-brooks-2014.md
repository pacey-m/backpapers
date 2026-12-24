# Regional Peer Contagion Long-Short on Country ETFs (`peer-contagion-regional-ls-brooks-2014`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Categories, Creditworthiness, and Contagion: How Investors' Shortcuts Affect Sovereign Debt Markets (Sarah M. Brooks, Raphael Coutinho da Cunha, Layna Mosley, 2014). https://doi.org/10.1111/isqu.12173
- Found by: openalex (`doi:10.1111/isqu.12173`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core claim is that country risk moves with regional peers in the short term. With free prices this can be tested as a regional peer lead-lag long-short on country ETFs. It is a loose proxy, since the paper uses sovereign spreads rather than equity ETFs, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If an ETF has missing data at the decision date, drop it from ranking and from peer averages. Use exactly 5 longs and 5 shorts when at least 10 ETFs are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review peer-contagion-regional-ls-brooks-2014 --match yes` (or `--match no --note "..."`)
