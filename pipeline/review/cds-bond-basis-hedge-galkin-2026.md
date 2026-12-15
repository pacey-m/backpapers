# CS01-Neutral CDS Hedge of an Equal-Weighted Corporate Bond Portfolio (`cds-bond-basis-hedge-galkin-2026`)

- Outcome: **not_replicable** on 2026-12-15 (AI-generated, unverified)
- Paper: The CDS-Bond Basis in Mature Markets and Implications for Russia (Egor S. Galkin, 2026). https://arxiv.org/abs/2612.20291
- Found by: arxiv (`arxiv:2612.20291`); text used: arXiv PDF (https://arxiv.org/pdf/2612.20291), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The only strategy in the paper is a bond portfolio hedged with CDS (the negative-basis carry trade). It needs CDS spreads, bond Z-spreads and CDS DV01, and Yahoo daily prices provide none of these. The rest of the paper is empirical analysis, not trading rules.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: 0.0097, annual vol: 0.0212
- Where: Table 10, unhedged equal-weighted bond portfolio credit P&L: +96.8 bp/yr, vol 212.2 bp/yr. The full weekly CS01 hedge returns -7.3 bp/yr, vol 157.9 bp. These are in bp of notional, not NAV returns, so they are not a conventional strategy return.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review cds-bond-basis-hedge-galkin-2026 --match yes` (or `--match no --note "..."`)
