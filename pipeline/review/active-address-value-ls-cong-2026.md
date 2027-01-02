# Crypto Value Factor from Active Addresses to Market Cap (`active-address-value-ls-cong-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Crypto Value, Factor Pricing, and Market Segmentation (Lin William Cong, George Andrew Karolyi, Ke Tang, Weiyi Zhao, 2026). https://doi.org/10.1287/mnsc.2024.05875
- Found by: openalex (`doi:10.1287/mnsc.2024.05875`); text used: full text (https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2022-Rome/papers/EFMA%202022_stage-3032_question-Full%20Paper_id-231.pdf), read in memory, references and proofs removed (5,582 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The published paper's value strategy sorts coins on active on-chain addresses divided by market capitalisation, and we have neither address counts nor market capitalisations. A price-based value measure would be a different signal.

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
