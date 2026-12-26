# Leveraged Low-Beta Corporate Bonds Hedged with Equities (`low-beta-credit-koijen-2023`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Understanding the Ownership Structure of Corporate Bonds (Ralph S. J. Koijen, Motohiro Yogo, 2023). https://doi.org/10.1257/aeri.20210550
- Found by: openalex (`doi:10.1257/aeri.20210550`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is mainly an equilibrium model, but it implies a testable trade: leverage-constrained investors leave low-beta corporate bonds attractive to whoever can lever them. This can be tested with liquid ETFs as a leveraged, beta-neutral long corporate bond and short equity position, though only as a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute log returns from the price window and drop rows where either ETF is missing before building the 3-session sums, so both series are aligned. 'At most 700 sessions' means use whatever the window supplies, up to the last 700 daily returns. If either volatility is zero or NaN, return zero weights. Rebalance to the target weights every month-end, even if beta has barely changed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review low-beta-credit-koijen-2023 --match yes` (or `--match no --note "..."`)
