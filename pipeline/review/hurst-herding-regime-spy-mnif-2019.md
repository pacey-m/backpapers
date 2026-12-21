# Rolling Hurst Herding Regime: Trend or Reversal on Equities (`hurst-herding-regime-spy-mnif-2019`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Herding behaviour and Islamic market efficiency assessment: case of Dow Jones and Sukuk market (Emna Mnif, Bassem Salhi, Anis Jarboui, 2019). https://doi.org/10.1108/imefm-10-2018-0354
- Found by: openalex (`doi:10.1108/imefm-10-2018-0354`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a rolling Hurst-exponent measure of persistence (herding) in Islamic equity indices, and I turned that into a tradable persistence-gated trend/reversal rule on a liquid equity ETF proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
The window needs 250 returns, within the 700-session history. For each block size n, use floor(250/n) non-overlapping blocks, skipping blocks with zero standard deviation. If H cannot be computed, hold cash. If a block's range is zero, skip the block. Clip H to [0,1] only for the thresholds.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review hurst-herding-regime-spy-mnif-2019 --match yes` (or `--match no --note "..."`)
