# Brazil B3 market support / Suporte à bolsa brasileira (B3)

## Symbols / Códigos

Use Yahoo Finance symbols with the `.SA` suffix: `PETR4.SA`, `ITUB4.SA`, `VALE3.SA`, `BOVA11.SA`, `AAPL34.SA` (BDR).
Recognition is syntactic: four letters plus one or two digits, then `.SA`. Bare tickers such as `PETR4` are never rewritten to B3.

## Behaviour / Comportamento

- Market key: **`br`**. Daily history, quotes and the Ibovespa (`^BVSP`) use the Yahoo Finance provider only; failure never falls back to Chinese or US providers, and the analysis stops instead of inventing a rating.
- Calendar: `exchange_calendars` **BVMF**, time zone `America/Sao_Paulo` (holidays included).
- Prompts: BRL, Brasília time, no A-share limits/T+1/Northbound, B3 context (Selic, IPCA, USD/BRL).
- Market review: `MARKET_REVIEW_REGION=br`; `both` now expands to eight markets. Index and news only (no breadth/flows).

## Portuguese reports / Relatórios em português

`REPORT_LANGUAGE=pt` (aliases `pt-br`, `portuguese`) writes the report, notifications, market review and share image in Brazilian Portuguese.

## Usage / Uso

```bash
REPORT_LANGUAGE=pt MARKET_REVIEW_REGION=br python main.py --stocks PETR4.SA,ITUB4.SA,VALE3.SA --workers 1 --no-notify
python main.py --stocks PETR4.SA --dry-run --workers 1 --no-market-review --no-notify   # só busca de dados
```

GitHub Actions: set variables `STOCK_LIST=PETR4.SA,ITUB4.SA`, `MARKET_REVIEW_REGION=br`, `REPORT_LANGUAGE=pt`. The default cron was moved to 21:00 UTC (18:00 Brasília, after the B3 close).

## Limits / Limites

- Yahoo data can be delayed and may miss some tickers; missing data fails closed.
- Chinese-only features (chip distribution, fund flows, boards) are unavailable for `br`.
- News search needs a configured search provider; results for Brazil are best with Tavily, Brave or SerpAPI.
- Not investment advice / não é recomendação de investimento.
