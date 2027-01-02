# Bitcoin 18/47-Day Exponential Moving Average Crossover (`btc-ema-crossover-chen-2023`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Testing the Applicability of the Technical Trading Strategy in the Cryptocurrency Market (Anzhi Chen, Zigan Wang, Mengxin Yang, 2023). https://doi.org/10.12691/jfe-11-4-2
- Found by: openalex (`doi:10.12691/jfe-11-4-2`); text used: full text (https://pubs.sciepub.com/jfe/11/4/2/jfe-11-4-2.pdf), read in memory, references and proofs removed (2,522 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states and backtests daily technical trading rules on Bitcoin and Ether, and all its signals need only daily closes. The main entry is the authors' best-documented rule, the 18/47 exponential moving average crossover on Bitcoin.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.034, annual return: 0.69079, annual vol: None
- Where: Table 2, p. 205: BTC/USDT, whole sample (Aug 2017 to Oct 2023), best strategy emac(18, 47), after the paper's slippage and commission. Table 3 gives in-sample Sharpe 1.341 and out-of-sample Sharpe 0.123 for the same rule.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 7.1.2, Table 3 discussion)
- Rule 2: found in the paper (Section 4.1); our own choice: Starting the averages at the first available close.
- Rule 3: found in the paper (Section 4.1); our own choice: Holding Bitcoin at the start if the fast average is already above; no percentage band or confirmation days.
- Rule 4: found in the paper (Section 7, introduction); our own choice: Keeping the position when the averages are equal; the expected share of days out of the market.
- Rule 5: found in the paper (Section 7, introduction); our own choice: Fill at the next day's close.

## Notes from extraction to coding
Use all available BTC-USD history on each call (expanding window); pandas ewm(span=n, adjust=False).mean() gives exactly the stated recursion. The position is state-based (fast above slow = 1.0, below = 0.0), so no stored crossover flag is needed except for the exact-equality case, where the function returns 'no change'. The engine fills at the next session's close, so no extra lag should be added in the signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review btc-ema-crossover-chen-2023 --match yes` (or `--match no --note "..."`)
