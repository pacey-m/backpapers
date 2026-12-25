# Low-Cosearch Supply Chain Partner Return Predictability (`cosearch-supplychain-leadlag-agarwal-2017`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Cosearch Attention and Stock Return Predictability in Supply Chains (Ashish Agarwal, Alvin Chung Man Leung, Prabhudev Konana, Alok Kumar, 2017). https://doi.org/10.1287/isre.2016.0656
- Found by: openalex (`doi:10.1287/isre.2016.0656`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The strategy conditions supply-chain partner return predictability on Yahoo! Finance weekly coviewing (cosearch) data and Bloomberg supply-chain links. Neither can be rebuilt from free daily prices, so the core signal is unavailable.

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
      `python -m pipeline review cosearch-supplychain-leadlag-agarwal-2017 --match yes` (or `--match no --note "..."`)
