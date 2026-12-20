# FOMO Positive-Shock Continuation on Bitcoin, Ethereum and Dogecoin (`fomo-shock-continuation-crypto-zhang-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Popular cryptoassets (Bitcoin, Ethereum, and Dogecoin), Gold, and their relationships: volatility and correlation modeling (Stephen Zhang, Ganesh Mani, 2021). https://doi.org/10.1016/j.dsm.2021.11.001
- Found by: openalex (`doi:10.1016/j.dsm.2021.11.001`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S2666764921000461/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a GARCH/DCC volatility study with no trading rule. Its main finding, that positive shocks raise volatility more than negative ones (FOMO), can be turned into a testable shock-continuation rule on daily crypto prices. This is implemented from the abstract only, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Stateless rule: for each coin compute r_t = close_t/close_{t-1}-1 and sd_t = std of r over days t-30..t-1 (exclude today). shock_t = r_t > 2*sd_t. Hold if any(shock) over last 5 days. Skip coins with insufficient history (weight 0). Weight 1/3 each.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fomo-shock-continuation-crypto-zhang-2021 --match yes` (or `--match no --note "..."`)
