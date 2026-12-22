# Betting Against Beta in Bond ETFs (beta-neutral SHY/IEF vs TLT/LQD) (`bab-bond-etf-beta-neutral-frazzini-2013`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Betting against beta (Andrea Frazzini, Lasse Heje Pedersen, 2013). https://doi.org/10.1016/j.jfineco.2013.10.005
- Found by: openalex (`doi:10.1016/j.jfineco.2013.10.005#bab-in-treasury-etfs`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X13002675/pdf)
- One of several strategies in this paper: BAB in Treasury ETFs: Rank SHY, IEF, TLT and LQD by their beta to the bond market. Go long the low-beta ETFs and short the high-beta ones, with each side scaled to equal beta. Monthly rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's Treasury/corporate bond BAB result can be tested with four bond ETFs: rank by beta to a bond-market proxy, go long the low-beta ETFs and short the high-beta ones, and size the two legs to equal beta. Only daily adjusted closes are needed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
AGG weight must always be 0. Beta uses the last 252 daily returns. Weights are long-leg L split between 2 names and short-leg S split between 2 names, with sum of absolute weights = 2. Skip trading if fewer than 253 sessions of history are available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review bab-bond-etf-beta-neutral-frazzini-2013 --match yes` (or `--match no --note "..."`)
