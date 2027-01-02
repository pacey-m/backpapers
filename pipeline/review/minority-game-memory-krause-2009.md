# Minority-Game Predictions with Adaptive Memory Length (Weekly) (`minority-game-memory-krause-2009`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: Evaluating the performance of adapting trading strategies with different memory lengths (Andreas Krause, 2009). https://arxiv.org/abs/0901.0447
- Found by: arxiv (`arxiv:0901.0447`); text used: full text (https://arxiv.org/pdf/0901.0447), read in memory, references and proofs removed (5,833 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper states a long-or-cash rule on S&P 500 stocks that needs only closing prices. I describe its weekly (5-day return) version, because the engine's one-session execution lag would break the daily version's one-day-ahead forecast.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Section 3, on longer return horizons); our own choice: Calendar-week closes as the 5-day interval; point-in-time S&P 500 members as the universe
- Rule 2: found in the paper (Section 2, The prediction mechanism); our own choice: An unchanged price counts as a down move
- Rule 3: found in the paper (Section 2, The prediction mechanism); our own choice: Fixed random seed and one table set shared across stocks
- Rule 4: found in the paper (Section 1, Introduction); our own choice: Common scoring start for all memory lengths at the 11th weekly direction
- Rule 5: found in the paper (Section 2, The prediction mechanism); our own choice: Tie-breaking order
- Rule 6: found in the paper (Section 3, Evaluation of the predictions); our own choice: Expressing the 500 days as 100 weekly directions and using it as an eligibility rule
- Rule 7: found in the paper (Section 3, trading rule)
- Rule 8: found in the paper (Section 3, discussion of Figure 10); our own choice: Predicted-down slices stay in cash; N counts all eligible members

## Notes from extraction to coding
Efficient scoring: for a stock and memory length M, let diff[p] = (number of scored weeks with history p followed by up) minus (number followed by down). A table s (0/1 vector) then scores (number of scored down weeks) + sum_p s[p]*diff[p]. The first term is the same for every M, so compare max over s of s·diff across M.

For M = 1 to 3 the full table set gives a maximum of the sum of the positive diff entries, and the chosen table predicts up for the current history only if diff[current] > 0. No enumeration is needed.

For M = 4 to 10, do not recompute S @ diff from scratch for every stock and date. Keep a score vector (10,000 values) per ticker and M, and update it each week by adding +S[:, p] after an up week or -S[:, p] after a down week, where p is the history that preceded the week. Float32 or int16 is enough.

Cache by ticker and last processed week. A ticker that newly enters the index is computed from its first available price. The result must depend only on data up to the decision date, so rebuild the state if the function is called with an earlier date than the cache holds.

Tables: for M = 4 use rng.choice(65536, 10000, replace=False) and expand to bits. For M >= 5 use random 0/1 matrices of shape (10000, 2^M). Use np.random.default_rng(0). Sort the rows of each set as binary numbers so that the first-table tie-break is well defined.

Bit order of the history index is free but must be consistent. Missing weekly closes are dropped, and directions are computed between consecutive available weekly closes. Use only complete weeks, each ending on its last session (holiday-shortened weeks included). The first decision should be possible at the end of 2017, when about 103 weekly directions exist.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review minority-game-memory-krause-2009 --match yes` (or `--match no --note "..."`)
