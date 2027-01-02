# London 4pm Fix Reversal in Currency ETFs (`london-fix-reversal-macharia-2026`)

- Outcome: **published** on 2027-01-02 (AI-generated, unverified)
- Paper: The Merchant's Ledger of the Market: What One Caravan, Two Machines and Four Million Tests Learned About Price, Crowds and Time (Derrick Macharia, 2026). https://doi.org/10.5281/zenodo.25613656
- Found by: openalex (`doi:10.5281/zenodo.25613656#london-4pm-fix-reversal`); text used: full text (https://zenodo.org/records/25613657/files/The_Merchants_Ledger_of_the_Market_v1.0.pdf), read in memory, references and proofs removed (2,241 characters)
- One of several strategies in this paper: London 4pm fix reversal: Intraday on currency ETFs (FXE, FXB, FXA, FXY): trade against the price move of the last ten minutes before the 16:00 London benchmark (normally 11:00 US Eastern) and exit a few minutes afterwards, once a day.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper reports that currency prices are pushed in the ten minutes before the 16:00 London benchmark and partly return within four minutes, and weighs that return against trading costs. Currency ETFs with 1-minute bars can test it during US hours, although the exact trading rule has to be ours.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: found in the paper (Chapter III, The appointments of London, p. 9); our own choice: The four ETFs, equal 25% slices and 1-minute bars
- Rule 2: found in the paper (Chapter III, The appointments of London, p. 9); our own choice: Conversion to US Eastern call times
- Rule 3: found in the paper (Chapter III, The appointments of London, p. 9); our own choice: Measuring the push as the simple return between the last completed minute bars
- Rule 4: found in the paper (Chapter III, The appointments of London, p. 9); our own choice: Fading the move with a one-minute fill delay, no size threshold, 25% weights
- Rule 5: found in the paper (Chapter III, The appointments of London, p. 9); our own choice: Exit filled exactly at T+4 minutes, no stop

## Notes from extraction to coding
Get T per date with pd.Timestamp(year, month, day, 16, 0, tz='Europe/London').tz_convert('America/New_York'); its hour is 11 or 12. Make sure bar timestamps are read so that P(t) uses only bars completed by t (the 10:59-11:00 bar is the last one for t = 11:00). Both P(T) and P(T-10) must come from the current session; if there is no bar of today completed by T-10, that ETF has weight 0. If no bar traded between T-10 and T, r = 0 and there is no position. At non-matching call times return 'no change'. NYSE half days close at 13:00 ET, after both possible exit times, so they need no special handling.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review london-fix-reversal-macharia-2026 --match yes` (or `--match no --note "..."`)
