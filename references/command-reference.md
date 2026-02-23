# yfinance CLI — Command Reference

Base command:
```bash
/home/ubuntu/tinyclaw-workspace/yfin/.venv/bin/python /home/ubuntu/.claude/skills/yfinance/scripts/yf.py <command> [args...]
```

---

## price

Current price snapshot for a single ticker.

```
yf price <TICKER>
```

**Output fields:** Last Price, Change ($ and %), Prev Close, Open, Day Range, 52-Week Range, Volume, Market Cap.

---

## info

Company profile and key fundamentals.

```
yf info <TICKER>
```

**Output fields:** Sector, Industry, Employees, Market Cap, P/E (TTM), Forward P/E, EPS, Dividend Yield, Beta, Revenue Growth, Earnings Growth, Profit Margin, ROE, Debt/Equity, Free Cash Flow, Revenue, Net Income, Cash, Debt, Target Price, Recommendation, Description.

---

## history

Historical OHLCV price data.

```
yf history <TICKER> [--period PERIOD] [--interval INTERVAL] [--start DATE] [--end DATE] [--rows N]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--period` | `1mo` | 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max |
| `--interval` | `1d` | 1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo |
| `--start` | None | YYYY-MM-DD (overrides --period) |
| `--end` | None | YYYY-MM-DD |
| `--rows` | 30 | Max rows displayed |

**Note:** Intraday intervals (< 1d) limited to 60 days history.

---

## news

Latest news headlines for a ticker.

```
yf news <TICKER> [--count N] [--tab TAB]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--count` | 8 | Number of articles |
| `--tab` | `news` | news, all, press releases |

**Output:** Numbered list with title, source, date, summary excerpt, and link.

---

## financials

Financial statements (income statement, balance sheet, cash flow).

```
yf financials <TICKER> [--statement TYPE] [--freq FREQ]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--statement` | `income_stmt` | income_stmt, balance_sheet, cash_flow |
| `--freq` | `yearly` | yearly, quarterly, trailing |

**Output:** Table with line items as rows and dates as columns. Numbers formatted with K/M/B suffixes.

---

## analyst

Analyst price targets, recommendations, earnings estimates, and growth estimates.

```
yf analyst <TICKER>
```

**Output sections:**
1. Price Targets — current, low, mean, median, high
2. Recommendations — strongBuy/buy/hold/sell/strongSell counts
3. Earnings Estimates — EPS estimates by period
4. Growth Estimates — growth rates by period

---

## holders

Ownership data: major holders, institutional holders, mutual fund holders.

```
yf holders <TICKER>
```

**Output sections:**
1. Major Holders — % breakdown
2. Top 10 Institutional Holders
3. Top 10 Mutual Fund Holders

---

## options

Options chain data.

```
yf options <TICKER> [--date DATE] [--type TYPE] [--rows N]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--date` | Nearest expiry | YYYY-MM-DD |
| `--type` | `both` | calls, puts, both |
| `--rows` | 30 | Max rows per table |

**Output:** Available expirations, then calls/puts tables with Strike, Last, Bid, Ask, Vol, OI, IV.

---

## earnings

Earnings dates and EPS history.

```
yf earnings <TICKER>
```

**Output sections:**
1. Earnings Dates — upcoming and recent dates with estimates
2. Earnings History — actual vs estimate with surprise %

---

## dividends

Dividend payment history.

```
yf dividends <TICKER> [--period PERIOD]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--period` | `5y` | 1y, 2y, 5y, 10y, max |

---

## compare

Side-by-side price comparison for multiple tickers.

```
yf compare <TICKER1> <TICKER2> ... [--period PERIOD]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--period` | `1mo` | Any valid period |

**Output:** Table with Ticker, Last Price, Period Change ($), Period Change (%), Volume.

---

## macro

Full macro market report covering indices, bonds, commodities, sectors, and news.

```
yf macro [--section SECTION]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--section` | `all` | all, indices, bonds, commodities, sectors, news |

**Tickers covered:**
- Indices: ^GSPC, ^DJI, ^IXIC, ^RUT, ^VIX
- Bonds: ^IRX, ^TNX, ^TYX, TLT
- Commodities/FX/Crypto: GC=F, SI=F, CL=F, NG=F, DX-Y.NYB, EURUSD=X, BTC-USD, ETH-USD
- Sectors: All 11 SPDR sector ETFs

**Output:** Multi-section markdown report with Daily/Weekly/Monthly/YTD changes.

---

## sectors

S&P 500 sector ETF performance ranked by YTD return.

```
yf sectors
```

**Output:** Ranked table of all 11 sectors with Last Price, Daily, 1W, 1M, YTD changes.

---

## screen

Run predefined stock screeners.

```
yf screen <QUERY> [--count N]
```

| Argument | Default | Values |
|----------|---------|--------|
| `--count` | 25 | Max results |

**Predefined screens:** day_gainers, day_losers, most_actives, most_shorted_stocks, aggressive_small_caps, growth_technology_stocks, undervalued_growth_stocks, undervalued_large_caps, small_cap_gainers, conservative_foreign_funds, high_yield_bond, portfolio_anchors, solid_large_growth_funds, solid_midcap_growth_funds, top_mutual_funds.

---

## calendar

Market event calendars.

```
yf calendar <TYPE>
```

| TYPE | Description |
|------|-------------|
| `earnings` | S&P 500 earnings calendar |
| `economic` | Economic events calendar |
| `ipo` | IPO calendar |

---

## search

Search for tickers by name or keyword.

```
yf search <QUERY>
```

**Output sections:**
1. Matching Tickers — symbol, name, type, exchange
2. Related News — headlines from search results
