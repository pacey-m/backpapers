# Cross-Asset Futures Momentum (11-Month, Skip One Month) (`r111-futures-momentum-han-2020`)

- Outcome: **published** on 2026-12-31 (AI-generated, unverified)
- Paper: Market anomalies in the Korean stock market (Minyeon Han, Dong-Hyun Lee, Hyoung‐Goo Kang, 2020). https://doi.org/10.1108/jdqs-03-2020-0004
- Found by: openalex (`doi:10.1108/jdqs-03-2020-0004#cross-asset-futures-momentum-r111-on-futures`); text used: full text (https://www.econstor.eu/bitstream/10419/337212/1/1764708873.pdf), read in memory, references and proofs removed (21,826 characters)
- One of several strategies in this paper: Cross-asset futures momentum (R111 on futures): Apply the same 11-month, skip-one-month ranking monthly to futures across equity indices, Treasuries, energy, metals, grains, livestock and currencies (for example ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, HE=F, 6E=F, 6J=F). Buy the top group and short the bottom group.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper defines R111 (11-month momentum skipping the latest month, decile sort, high minus low, one-month holding), which needs only past prices. Applying it unchanged to futures is testable with the engine's settlement data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Where each rule comes from
Checked: a rule marked as found has a passage in the paper's text.

- Rule 1: our own choice: The whole universe: the paper uses Korean stocks, not futures.
- Rule 2: found in the paper (Section 2.2, p. 5)
- Rule 3: found in the paper (Section 2.2, p. 5)
- Rule 4: found in the paper (Section 2.2, p. 5); our own choice: Rounding of the decile size with 30 markets.
- Rule 5: found in the paper (Section 4.1, p. 11)
- Rule 6: found in the paper (Section 2.2, p. 5); our own choice: Equal weighting replaces value weighting; 100% notional per side.
- Rule 7: found in the paper (Appendix A.1.2, p. 32)

## Notes from extraction to coding
Month-end closes are the last available close in each calendar month within the history passed in; the decision date is the month-end of month m. A market needs a valid close at both month-end m-1 and month-end m-12, and a current price on the decision date; otherwise leave it out of N. If fewer than 2 markets are valid, hold nothing. Use only price ratios of the back-adjusted series. Break ties deterministically by ticker order (for example a stable sort). Return the full target weights every month, with zeros for unselected markets.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review r111-futures-momentum-han-2020 --match yes` (or `--match no --note "..."`)
