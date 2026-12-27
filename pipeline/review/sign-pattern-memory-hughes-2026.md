# Trading Repeated Up/Down Patterns in Futures (`sign-pattern-memory-hughes-2026`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: A sharp memory threshold for adapting to unknown signal strength in predictable returns (Tyler B. Hughes, 2026). https://doi.org/10.5281/zenodo.25626928
- Found by: openalex (`doi:10.5281/zenodo.25626928`); text used: open-access PDF (https://zenodo.org/records/25626929/files/when-can-one-trading-rule-match-two-signal-strengths-v1.pdf), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is a theoretical preprint, but it builds an explicit trading rule: bet on the next return sign according to the signs that followed the same recent up/down pattern before. That signal needs only daily closes, so it can be tested on liquid futures, with our own choices for memory length, window and position sizing.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns from the back-adjusted futures series as ratios, separately for each column after dropping that column's NaNs, then remove exact zeros before forming signs. Volatility uses the last 60 non-missing returns, zeros included. With 0-based sign array s of length T, training targets are j from 4 to T-1 (pattern s[j-4:j-1], target s[j]); keep the latest 500 of them. The current pattern is s[T-3:T]. A market with no matches has U = 0 and weight 0. A market with no price on the decision date or zero volatility gets weight 0. K stays 22 even when some markets are inactive. Return a full target each day, not 'no change'.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review sign-pattern-memory-hughes-2026 --match yes` (or `--match no --note "..."`)
