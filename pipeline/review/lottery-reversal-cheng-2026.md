# Short-Term Reversal in Chinese Lottery Stocks (`lottery-reversal-cheng-2026`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Lottery Stocks and Short-Term Reversals in China (Cheng Rui, 2026). https://doi.org/10.54097/07cbxd89
- Found by: openalex (`doi:10.54097/07cbxd89`); text used: full text (https://ijwer.org/index.php/ojs/article/download/145/147), read in memory, references and proofs removed (1,858 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper tests a monthly loser-minus-winner portfolio on Shanghai and Shenzhen A shares split into lottery and non-lottery stocks. The engine has no Chinese stocks and no trading volume or turnover data, and US stocks would be a different market.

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
      `python -m pipeline review lottery-reversal-cheng-2026 --match yes` (or `--match no --note "..."`)
