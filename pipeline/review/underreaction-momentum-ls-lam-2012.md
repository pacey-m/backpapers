# Short-Term Underreaction Momentum Long-Short (Pseudo-Bayesian Model) (`underreaction-momentum-ls-lam-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A New Pseudo-Bayesian Model with Implications for Financial Anomalies and Investors’ Behavior (Kin Lam, Taisheng Liu, Wing‐Keung Wong, 2012). https://doi.org/10.1080/15427560.2012.680993
- Found by: openalex (`doi:10.1080/15427560.2012.680993`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes short-term underreaction (momentum) and long-term overreaction (reversal) anomalies. The underreaction side can be tested as a long-short momentum rule on point-in-time S&P 500 members. This is implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision uses the last session of each month. Use positional offsets of 21 and 126 sessions on the close matrix. Require full data for those two dates. If fewer than 50 stocks are valid, hold no change or flat. Deciles = floor(n*0.1) names each side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review underreaction-momentum-ls-lam-2012 --match yes` (or `--match no --note "..."`)
