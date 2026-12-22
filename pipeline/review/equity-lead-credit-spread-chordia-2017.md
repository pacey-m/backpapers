# Equity Returns Leading Credit: SPY Signal on HYG-minus-IEF Spread (`equity-lead-credit-spread-chordia-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Are Capital Market Anomalies Common to Equity and Corporate Bond Markets? An Empirical Investigation (Tarun Chordia, Amit Goyal, Yoshio Nozawa, Avanidhar Subrahmanyam, Qing Tong, 2017). https://doi.org/10.1017/s0022109017000515
- Found by: openalex (`doi:10.1017/s0022109017000515`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its tradable finding is that past equity returns positively predict corporate bond returns. I implement this as a proxy with ETFs: the prior-month return of the equity market sets the direction of a credit-versus-Treasury spread. Most cross-sectional bond anomalies in the paper need accounting data or bond-level data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end SPY return uses the adjusted close at the current and the previous month-end session. Skip the first decision if there is not enough history. The target weights sum to zero net, and gross exposure is 1.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review equity-lead-credit-spread-chordia-2017 --match yes` (or `--match no --note "..."`)
