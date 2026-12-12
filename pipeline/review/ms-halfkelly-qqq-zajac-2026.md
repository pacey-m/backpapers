# Markov-Switching Half-Kelly Allocation to QQQ (`ms-halfkelly-qqq-zajac-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Are Calibrated Decision Models Calibrated on Markets? Geolocated News, Markov Switching and a System One Model for Nasdaq-100 Allocation (Jakub Zając, Michał Dyrek, 2026). https://arxiv.org/abs/2611.26716
- Found by: arxiv (`arxiv:2611.26716`); text used: arXiv HTML (https://arxiv.org/html/2611.26716)
- Model: claude-opus-5-5
- Decision: replicate. The paper's best allocation strategy needs only weekly Nasdaq-100 closes: a two-regime Markov-switching model gives the probability of a 4-week decline, and a half-Kelly rule sizes a QQQ position from it. The Jev decision model and the GDELT features are not available, but the price-only Markov strategy can be built from QQQ prices, with a much shorter estimation window than the paper's.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.6, annual return: 0.122, annual vol: 0.189
- Where: Table 5, 'Half-Kelly: Markov (raw)', weekly QQQ/T-bill allocation 1999-03-12 to 2026-10-16, f=0.5, 5 bp costs.

## Notes from extraction to coding
Weekly series: group QQQ daily closes by ISO year-week, take the last close; drop the first week if partial is irrelevant. EM: initialise deterministically. Bull mean = 75th percentile of returns, bear mean = 25th percentile; bull sd = 0.8*sample sd, bear sd = 1.5*sample sd; P = [[0.97,0.03],[0.05,0.95]]; initial state probs = [0.5,0.5]. Run up to 300 iterations with log-likelihood tolerance 1e-8. Floor the standard deviations at 0.1 (percent) and clip transition probabilities to [1e-4, 1-1e-4]. After fitting, relabel so the bear regime is the lower mean. Use a scaled forward filter to avoid underflow. Phi is the standard normal CDF via math.erf. For the class moments, use population or sample variance consistently (ddof=1). If the variance is <= 0 or NaN, hold 100% QQQ. If ^IRX is missing on the date, forward-fill it, or use rf = 0 if there is no value at all. Return weights {QQQ: w, ^IRX: 0}.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ms-halfkelly-qqq-zajac-2026 --match yes` (or `--match no --note "..."`)
