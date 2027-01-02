# Five-Day Cross-Sectional Reversal in S&P 500 Stocks (`five-day-reversal-chen-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Expected Returns and Large Language Models (Yifei Chen, Bryan T. Kelly, Dacheng Xiu, 2026). https://doi.org/10.2139/ssrn.4416687
- Found by: ssrn (`doi:10.2139/ssrn.4416687#five-day-cross-sectional-short-term-reversal`); text used: full text (https://arxiv.org/html/2612.17923), read in memory, references and proofs removed (19,139 characters), cut to the first 400,000 of 404,984 characters
- One of several strategies in this paper: Five-day cross-sectional short-term reversal: Each day, sort stocks on their past five-day cumulative return, buy the lowest fifth and short the highest fifth, equal-weighted (the paper's Table 13 comparison for its news signal). It uses prices only and can be run on S&P 500 members.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper forms long-short portfolios on past five-day returns and reports their performance, and the signal needs only prices, so it can be built on S&P 500 members. The signal is distinct from the news-based main entry, but trading at the next close instead of the open makes it a loose copy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.54, annual return: 0.26, annual vol: 0.17
- Where: Table 13, 'Entire Market' panel, equal-weighted L-S column (Section 3.4.3). The paper shows winners minus losers (Sharpe -1.54, return -0.26, std 0.17); the signs of Sharpe and return are reversed here to match losers minus winners. Gross of costs, all CRSP common stocks.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Table 13 note, Section 3.4.3); our own choice: S&P 500 members instead of all CRSP common stocks; requiring both endpoint prices.
- Rule 2: found in the paper (Table 13 note, Section 3.4.3); our own choice: Window endpoints: five close-to-close sessions ending on the decision date.
- Rule 3: found in the paper (Figure 15 note, Section 3.4.3; direction from the Introduction); our own choice: Rounding of quintile size; trading losers minus winners, the reverse of the sign shown in Table 13.
- Rule 4: found in the paper (Section 3.2.2)
- Rule 5: found in the paper (Figure 3 note, Section 3.2.2); our own choice: Execution at the next session's close instead of the market open.

## Notes from extraction to coding
Need six closes (today and five sessions back). Do not forward-fill missing prices; drop stocks missing either endpoint. Use only the columns of members on the decision date. Sort deterministically, breaking ties by ticker. n = N // 5. If fewer than 50 stocks are eligible, hold cash. Return a full set of target weights every session, never 'no change'. Gross exposure is exactly 2.0, so guard against floating-point overshoot of the limit.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review five-day-reversal-chen-2026 --match yes` (or `--match no --note "..."`)
