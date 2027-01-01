# Bitcoin Trading on Tweet Valence, Polarization and Exchange Volume (`social-signals-bitcoin-garcia-2015`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Social signals and algorithmic trading of Bitcoin (David García, Frank Schweitzer, 2015). https://doi.org/10.1098/rsos.150288
- Found by: openalex (`doi:10.1098/rsos.150288`); text used: full text (https://arxiv.org/html/1506.01513), read in memory, references and proofs removed (9,933 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' main strategy is a daily majority vote of three signals, and two of them (emotional valence and opinion polarization of Bitcoin tweets) come from Twitter text that we do not have. The third alone would be a different strategy, so the Combined rule cannot be copied.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.7653, annual return: None, annual vol: None
- Where: Table 1, 'Combined' column: annualised Sharpe ratio (365 days, zero risk-free rate) over the leave-out period after 1 January 2014, BTC/USD.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review social-signals-bitcoin-garcia-2015 --match yes` (or `--match no --note "..."`)
