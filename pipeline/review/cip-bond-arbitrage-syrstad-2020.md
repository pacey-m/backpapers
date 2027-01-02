# Long-Dated Covered Interest Arbitrage with Unsecured Funding (`cip-bond-arbitrage-syrstad-2020`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Covered Interest Parity in long-dated securities (Olav Syrstad, 2020). https://ideas.repec.org/p/bno/worpap/2020_11.html
- Found by: openalex (`title:covered interest parity in long dated securities`); text used: full text (https://www.econstor.eu/bitstream/10419/246116/1/174514823X.pdf), read in memory, references and proofs removed (6,332 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a covered-interest arbitrage (borrow unsecured in one currency, buy a government bond in another, hedge the currency to maturity). It needs long-dated FX hedge prices, foreign government zero-coupon yields and financial-issuer bond yields, none of which the engine has.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review cip-bond-arbitrage-syrstad-2020 --match yes` (or `--match no --note "..."`)
