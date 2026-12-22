# Momentum Only Under Optimism (Sentiment-Gated Winners-Minus-Losers) (`sentiment-gated-momentum-antoniou-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Cognitive Dissonance, Sentiment, and Momentum (Constantinos Antoniou, John A. Doukas, Avanidhar Subrahmanyam, 2013). https://doi.org/10.1017/s0022109012000592
- Found by: openalex (`doi:10.1017/s0022109012000592`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes momentum profits that arise only in optimistic sentiment states. This can be tested with S&P 500 stock momentum and a price-based sentiment proxy (the VIX relative to its own history), implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with NaN prices in the 252-session window. If the VIX history is shorter than 250 sessions, stay flat. Use the strict condition VIX < median for optimism. Weights are 0 for ^VIX. If fewer than 50 valid stocks, go flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sentiment-gated-momentum-antoniou-2013 --match yes` (or `--match no --note "..."`)
