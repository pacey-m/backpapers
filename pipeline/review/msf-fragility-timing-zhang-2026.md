# Market-Side Fragility Index Equity Timing (`msf-fragility-timing-zhang-2026`)

- Outcome: **published** on 2026-12-07 (AI-generated, unverified)
- Paper: The Critical Edge of the AI Compute Network: Token Deflation, Circular Financing, and a Daopological Early-Warning Index (Baoyuan Zhang, Chun Qi, Yuxi Chen, Yidong Wang, 2026). https://doi.org/10.5281/zenodo.24304069
- Found by: openalex (`doi:10.5281/zenodo.24304069`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly a systemic-risk early-warning framework, but its Market-Side Fragility index is built from series that are mostly available on Yahoo (VIX, S&P 500 drawdown, term spread, a high-yield credit proxy). Its warning threshold gives a direct equity de-risking rule that can be tested as a timing strategy. The cross-border bank-claims component and the AI-specific DCRI cannot be built, so this is a loose, low-confidence proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Align all series on SPY's session index and forward-fill missing index values (^IRX/^TNX holidays). The percentile rank of today's value within the trailing window is (count of values <= today's value) / window length. Component histories need 63 + 504 sessions plus the 252-session drawdown window; if fewer than 504 valid component values are available, use all available values, but require at least 252 valid values before trading. Before that, hold SPY at 1.0 (or return no position until warm-up completes; prefer holding SPY). If any component is NaN on the decision date, average the remaining components.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 756 needs 2 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review msf-fragility-timing-zhang-2026 --match yes` (or `--match no --note "..."`)
