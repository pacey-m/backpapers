# Unincorporated News Sentiment Lags and NIFTY50 Prediction (`unadjusted-news-sentiment-eachempati-2021`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Accounting for unadjusted news sentiment for asset pricing (Prajwal Eachempati, Praveen Ranjan Srivastava, 2021). https://doi.org/10.1108/qrfm-11-2019-0130
- Found by: openalex (`doi:10.1108/qrfm-11-2019-0130`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is the sentiment polarity of news text, scored with NVivo and regressed on NIFTY50 returns. No free daily price series can supply or approximate it.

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
      `python -m pipeline review unadjusted-news-sentiment-eachempati-2021 --match yes` (or `--match no --note "..."`)
