# Dekansho-bushi Half-Year Switch on E-mini S&P 500 Futures (`dekansho-bushi-es-futures-sakakibara-2013`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Calendar Structure of the J apanese Stock Market: The ‘Sell in M ay Effect’ versus the ‘ D ekansho‐bushi Effect’ (Shigeki Sakakibara, Takashi Yamasaki, Katsuhiko Okada, 2013). https://doi.org/10.1111/irfi.12003
- Found by: openalex (`doi:10.1111/irfi.12003#dekansho-bushi-on-nikkei-futures`); text used: abstract only (open-access PDF unreadable or too short)
- One of several strategies in this paper: Dekansho-bushi on Nikkei futures: Long a Japanese equity index (Nikkei/yen exposure via 6J=F is not suitable; use the ES=F equity-index futures proxy only if Nikkei futures are unavailable) in January to June and short in July to December, rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives a simple calendar rule (long in the first half of the year, short in the second half). The Nikkei futures are not in the engine's list, so the assigned variant is built on the futures proxy ES=F, with the deviations recorded.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decide on the last session of each month; the engine fills at the next session's close. The target weight depends on the calendar month of the next session: Jan-Jun gives +1.0, Jul-Dec gives -1.0. On the first decision date, set the weight by the same rule (no warm-up needed).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dekansho-bushi-es-futures-sakakibara-2013 --match yes` (or `--match no --note "..."`)
