# One-Month Contrarian Winner-Loser Decile Strategy (from Chinese A Shares) (`contrarian-1m-ls-sp500-li-2010`)

- Outcome: **published** on 2026-12-29 (AI-generated, unverified)
- Paper: Momentum and seasonality in Chinese stock markets (Bin Li, Judy Qiu, Yanhui Wu, 2010). https://research-repository.uwa.edu.au/en/publications/3a26e17a-6bbf-4b9d-a99a-02a6ed228a5c
- Found by: openalex (`title:momentum and seasonality in chinese stock markets`); text used: full text (https://research-repository.griffith.edu.au/server/api/core/bitstreams/7117cc47-2bf6-41e6-bf50-f42b67fb4097/content), read in memory, references and proofs removed (2,980 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's short-horizon winner-loser reversal needs only past stock prices, so it can be tested on point-in-time S&P 500 members in place of Chinese A shares. The 1-month formation, 1-month holding version is the one the authors single out for its profit of about 12% a year.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: 0.12, annual vol: None
- Where: Section 4.1 text and Table 1, Panel A, K=1: the raw-return 1-1 loser-minus-winner strategy earns about 1% a month (table: 1.01%), stated as about 12% a year; Chinese A shares, 1994-2007, gross of costs. No Sharpe ratio is reported.

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 2, Data); our own choice: S&P 500 universe in place of A shares; requirement of a valid close at both month-ends
- Rule 2: found in the paper (Table 1, Panel A heading)
- Rule 3: found in the paper (Section 3.1, step (2)); our own choice: rounding of the decile size
- Rule 4: found in the paper (Notes to Table 1)
- Rule 5: found in the paper (Notes to Table 1); our own choice: 100% of NAV on each side
- Rule 6: found in the paper (Section 3.1)

## Notes from extraction to coding
Find the previous month-end as the last session in the price window whose calendar month precedes that of the decision date. Drop stocks with NaN at either date before ranking. Sort with a stable order (ties broken by ticker). Let k = N // 10; the first k of the ascending sort get +1/k each and the last k get -1/k each. Guard against floating-point gross exposure slightly above 2 (for example, scale by 0.999999). If k is 0, return all zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review contrarian-1m-ls-sp500-li-2010 --match yes` (or `--match no --note "..."`)
