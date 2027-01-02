# Crypto 52-Week Long-Term Reversal (Value) (`active-address-value-ls-cong-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Crypto Value, Factor Pricing, and Market Segmentation (Lin William Cong, George Andrew Karolyi, Ke Tang, Weiyi Zhao, 2026). https://doi.org/10.1287/mnsc.2024.05875
- Found by: openalex (`doi:10.1287/mnsc.2024.05875#crypto-52-week-long-term-reversal`); text used: full text (https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2022-Rome/papers/EFMA%202022_stage-3032_question-Full%20Paper_id-231.pdf), read in memory, references and proofs removed (5,582 characters)
- One of several strategies in this paper: Crypto 52-week long-term reversal: From the 2022 draft (its value proxy there): each week, sort all coins into deciles on the negative of the past 52-week return, buy the past losers and short the past winners, value-weighted and held for one week.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper states and tests this long-short 52-week reversal, but it sorts thousands of coins, including small and dead ones, into deciles and weights each leg by market value. We have prices for only a few surviving large coins and no market capitalisations.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review active-address-value-ls-cong-2026 --match yes` (or `--match no --note "..."`)
