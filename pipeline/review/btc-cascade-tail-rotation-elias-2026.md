# Bitcoin-Gated Rotation Down the Crypto Cascade (`btc-cascade-tail-rotation-elias-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Timing the Window: A gated regime engine for issuance and rotation in crypto-asset markets — architecture, calibration from operator heuristics, and conditional derivations for cascade rotation and treasury-levered equity exposure (Marcos Elias-Eliashberg Elias, Marcos Eduardo Elias Eliashberg Elias, 2026). https://doi.org/10.5281/zenodo.24284380
- Found by: openalex (`doi:10.5281/zenodo.24284380`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: replicate. The paper is mainly about an issuance admission clock, but one of its derivations is a tradable claim: in crypto expansions, capital rotates from bitcoin out to the tail with a lag, while contractions hit the tail at once and harder. That claim can be tested with daily crypto prices, using a bitcoin regime gate that holds a tail basket only in expansion. The equity-issuance regime input (small-deal IPO counts) is not available, so the test is a loose, abstract-only proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Only BTC-USD needs a lookback (50 days). BTC history starts in 2014, so the signal is available from 2018-01-01; the altcoins only need a price on the trade date. If an altcoin has no valid price on a date, split its weight equally among the available coins. Track the previous regime in strategy state, or recompute yesterday's regime from the price window, to detect switches. On the first decision date, enter the basket if the regime is expansion, otherwise hold cash. The month-end reset applies only while in expansion.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review btc-cascade-tail-rotation-elias-2026 --match yes` (or `--match no --note "..."`)
