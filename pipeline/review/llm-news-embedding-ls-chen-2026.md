# Five-Day Cross-Sectional Short-Term Reversal (`llm-news-embedding-ls-chen-2026`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Expected Returns and Large Language Models (Yifei Chen, Bryan T. Kelly, Dacheng Xiu, 2026). https://doi.org/10.2139/ssrn.4416687
- Found by: ssrn (`doi:10.2139/ssrn.4416687#five-day-cross-sectional-short-term-reversal`); text used: full text (https://arxiv.org/html/2612.17923), read in memory, references and proofs removed (19,139 characters), cut to the first 200,000 of 404,984 characters
- One of several strategies in this paper: Five-day cross-sectional short-term reversal: Each day, sort stocks on their past five-day cumulative return, buy the lowest fifth and short the highest fifth, equal-weighted (the paper's Table 13 comparison for its news signal). It uses prices only and can be run on S&P 500 members.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's Table 13 tests a daily cross-sectional sort on past five-day returns, which needs only prices and can be run on point-in-time S&P 500 members. The reversal trade is the opposite side of the negative spread it reports.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.54, annual return: 0.26, annual vol: 0.17
- Where: Table 13, Entire Market, equal-weighted, L-S column. The paper shows the winners-minus-losers spread (return -0.26, std 0.17, Sharpe -1.54). The return and Sharpe signs are flipped here to match the long-losers, short-winners trade. Figures are gross of costs, on all CRSP common stocks.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 13 note, Section 3.4.3); our own choice: S&P 500 members replace the paper's CRSP universe
- Rule 2: found in the paper (Section 3.4.3, discussion of Table 13); our own choice: close-to-close measurement with no skipped day
- Rule 3: found in the paper (Section 3.4.3, opening paragraph); our own choice: quintile size N // 5; quintiles taken from the general construction in Section 3.2.2
- Rule 4: found in the paper (Section 3.2.2); our own choice: 100% of NAV per side
- Rule 5: found in the paper (Figure 3 note, Section 3.2.2); our own choice: execution at the next close instead of the open

## Notes from extraction to coding
Use the five-session return ending on the decision date, which needs at least 6 rows of history. Drop NaNs in close[t] or close[t-5] without forward-filling. Break ties deterministically, for example with a stable sort on ticker name. Each long name gets +1/k and each short name -1/k, with k = N // 5. Plain tickers are not needed. If fewer than 5 stocks are eligible, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review llm-news-embedding-ls-chen-2026 --match yes` (or `--match no --note "..."`)
