# Low minus High Technology Beta (`tech-beta-arfinto-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: A Technology Factor in the Indonesian Cross Section: Sector Return, Beta Compression and the Price of Technology Risk, 2010 to 2025 (Erman Denny Arfinto, 2026). https://doi.org/10.47747/snfmi.v4i1.3843
- Found by: openalex (`doi:10.47747/snfmi.v4i1.3843`); text used: open-access PDF (https://journal.jis-institute.org/index.php/snfmi/article/download/3843/2608), read in memory, references and proofs removed (5,248 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's central test sorts stocks on their rolling beta to a technology-minus-other-sectors factor, which can be built from daily prices. We test it on S&P 500 members with US sector ETFs, since Indonesian stocks are not available, so it is a loose proxy.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes: group the history by calendar month and take the last row of each; the decision date is the current month's last row. Take up to 33 month-end prices, giving up to 32 returns. Do not forward-fill missing stock prices: a stock's monthly return exists only if both month-end prices exist. The S&P data start in 2016, so the first decisions have about 23 returns, and the minimum of 23 must not be raised. The ETFs are regressors only and must have zero weight; exclude them from the ranked stock list. Scale the weights so that the sum of absolute values does not exceed 2 through floating-point error.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review tech-beta-arfinto-2026 --match yes` (or `--match no --note "..."`)
