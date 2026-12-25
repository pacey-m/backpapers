# Sharpe-Trained Attention-KAN on G10 Currencies (`attention-kan-g10-fx-gao-2026`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Decision-oriented Portfolio Choice: The Economic Role of Functional Architecture (Haiyang Gao, Shivam Sharma, 2026). https://doi.org/10.2139/ssrn.7816878
- Found by: ssrn (`doi:10.2139/ssrn.7816878#sharpe-trained-attention-kan-on-g10-currencies`); text used: abstract only (no open full text)
- One of several strategies in this paper: Sharpe-trained attention-KAN on G10 currencies: The same monthly-retrained attention and KAN model applied to EUR_USD, GBP_USD, AUD_USD, NZD_USD, USD_JPY, USD_CHF, USD_CAD, USD_NOK and USD_SEK, with dollar-neutral long-short weights (softmax weights minus 1/N) so that it trades relative currency strength.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's model (attention pooling plus a KAN allocator trained to maximise portfolio Sharpe) can be built from daily prices with numpy. Applied to G10 currencies as a long-short relative-strength portfolio, it trades a different asset class from the main equity and ETF entry.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy only and write the backpropagation by hand. Vectorise over samples (S <= 500), currencies (9) and tokens (12).

- Gradient of the Sharpe ratio with respect to sample return r_s, with m the mean, sd the population std, D = sd + 1e-8 and S samples: (1/S)/D - m*(r_s - m)/(S*sd*D^2).
- Back through the weights: for scores f, with p = softmax(f) and g = dL/dw, dL/df = p*(g - sum(p*g)).
- Adam minimises the loss -Sharpe + 1e-4*sum(theta^2).
- Use np.random.RandomState(seed) and draw the parameters in the fixed order u (4), v (4), q (12x4), w1 (4x4), c1 (4x4x5), w2 (1x4), c2 (1x4x5).
- The tanh is applied to the inputs of both KAN layers (to z, and to the first layer's outputs).
- If the 60-day standard deviation is zero, set that currency's tokens to 0.
- Forward-fill any missing prices before computing returns.
- Check the gradients once against finite differences during development.
- The first decision uses whatever history is available, subject to the 250-sample minimum.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review attention-kan-g10-fx-gao-2026 --match yes` (or `--match no --note "..."`)
