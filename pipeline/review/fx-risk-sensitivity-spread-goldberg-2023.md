# G10 Safe-Haven Minus Risk-Sensitive Currency Spread (`fx-risk-sensitivity-spread-goldberg-2023`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: International capital flow pressures and global factors (Linda S. Goldberg, Signe Krogstrup, 2023). https://doi.org/10.1016/j.jinteco.2023.103749
- Found by: openalex (`doi:10.1016/j.jinteco.2023.103749`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It points to a risk-sensitivity ranking of currencies, with safe-haven currencies (funding currencies such as JPY and CHF) at one end and risk-sensitive currencies at the other. This can be tested with G10 pairs using a risk factor built from FX prices alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute r_c with simple daily returns. Skip a month if fewer than 200 observations are available. Break ties by currency order as listed. Rank on beta_c, which is the covariance of r_c with F divided by the variance of F. AUD and JPY will mechanically sit at the extremes because they are components of F; this is accepted.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-risk-sensitivity-spread-goldberg-2023 --match yes` (or `--match no --note "..."`)
