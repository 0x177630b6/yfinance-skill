# yfinance-skill

A [Claude Code](https://claude.ai/claude-code) / [OpenClaw](https://openclaw.ai) skill that gives your AI agent real-time access to financial market data via [Yahoo Finance](https://finance.yahoo.com).

Ask for stock prices, company financials, analyst ratings, macro reports, sector performance, earnings calendars, options chains, and more — all from natural conversation or `/yfinance` slash commands.

## What You Get

**16 commands** covering the full spectrum of financial data:

| Command | Description |
|---------|-------------|
| `price <TICKER>` | Current price, change, day range, 52-week range, volume, market cap |
| `info <TICKER>` | Company profile — sector, P/E, margins, revenue, description |
| `history <TICKER>` | Historical OHLCV price data (any period/interval) |
| `news <TICKER>` | Latest headlines with summaries and source links |
| `financials <TICKER>` | Income statement, balance sheet, or cash flow |
| `analyst <TICKER>` | Price targets, recommendations, EPS estimates, growth rates |
| `holders <TICKER>` | Major, institutional, and mutual fund ownership |
| `options <TICKER>` | Options chain with strike, bid/ask, volume, OI, IV |
| `earnings <TICKER>` | Earnings dates and EPS surprise history |
| `dividends <TICKER>` | Dividend payment history |
| `compare <T1> <T2> ...` | Side-by-side price comparison |
| `macro` | Full macro report — indices, bonds, commodities, sectors, news |
| `sectors` | S&P 500 sector ETFs ranked by YTD performance |
| `screen <QUERY>` | Stock screener (day gainers, most active, most shorted, etc.) |
| `calendar <TYPE>` | Earnings, economic events, or IPO calendar |
| `search <QUERY>` | Search for tickers and related news |

## Example Output

```
/yfinance macro --section indices
```

```
# Macro Report — 2026-02-23

## Major Indices

| Name | Level | Daily | Weekly | Monthly | YTD |
|---|---|---|---|---|---|
| S&P 500 | 6909.51 | +0.69% | +1.07% | +0.49% | +0.74% |
| Dow Jones | 49625.97 | +0.47% | +0.25% | +1.12% | +2.57% |
| Nasdaq | 22886.07 | +0.90% | +1.51% | -1.46% | -1.50% |
| Russell 2000 | 2663.78 | -0.05% | +0.65% | -1.27% | +6.20% |
| VIX | 20.52 | +7.49% | +1.13% | +27.53% | +41.42% |
```

```
/yfinance price AAPL
```

```
## AAPL — Apple Inc.

| Metric | Value |
|---|---|
| Last Price | $264.58 |
| Change | $4.00 (+1.54%) |
| Prev Close | $260.58 |
| Day Range | $258.16 — $264.75 |
| 52-Week Range | $169.21 — $288.62 |
| Volume | 42M |
| Market Cap | 3.89T |
```

## Prerequisites

- **Python 3.9+**
- **Claude Code** and/or **OpenClaw** installed

## Installation

```bash
git clone https://github.com/0x177630b6/yfinance-skill.git
cd yfinance-skill
./setup.sh
```

The installer will:
1. Create a Python virtual environment (`.venv/`) inside the repo
2. Install `yfinance` and all dependencies from PyPI
3. Generate `SKILL.md` with the correct local paths
4. Auto-detect Claude Code and/or OpenClaw and symlink the skill

### Manual Installation

If you prefer to install manually or the auto-detection doesn't work:

**Claude Code:**
```bash
# Create venv and install yfinance
python3 -m venv .venv
.venv/bin/pip install "yfinance[nospam,repair]"

# Link skill
ln -s "$(pwd)" ~/.claude/skills/yfinance
```

**OpenClaw:**
```bash
# Create venv and install yfinance
python3 -m venv .venv
.venv/bin/pip install "yfinance[nospam,repair]"

# Link skill
ln -s "$(pwd)" ~/.openclaw/skills/yfinance
```

After manual install, generate `SKILL.md` from the template:
```bash
sed \
  -e "s|__VENV_PYTHON__|$(pwd)/.venv/bin/python|g" \
  -e "s|__SCRIPT_PATH__|$(pwd)/scripts/yf.py|g" \
  SKILL.md.template > SKILL.md
```

## Usage

### Slash Commands

Invoke directly with `/yfinance`:

```
/yfinance price TSLA
/yfinance financials MSFT --statement balance_sheet --freq quarterly
/yfinance macro
/yfinance screen day_gainers --count 10
/yfinance compare AAPL MSFT NVDA --period ytd
```

### Natural Language

The skill auto-triggers when you ask financial questions:

- "What's the price of Apple?"
- "Show me Tesla's financials"
- "Give me a macro report"
- "How are the sectors doing?"
- "What are today's biggest gainers?"
- "Any news on NVDA?"
- "Who's reporting earnings this week?"
- "Compare gold vs bitcoin year to date"
- "What are analysts saying about META?"

## Commands Reference

### Single Ticker

```bash
yf price AAPL                            # Price snapshot
yf info AAPL                             # Company profile + fundamentals
yf history AAPL --period 1y --interval 1wk  # Weekly OHLCV for 1 year
yf news AAPL --count 5                   # Latest 5 headlines
yf financials AAPL                       # Income statement (yearly)
yf financials AAPL --statement balance_sheet --freq quarterly
yf financials AAPL --statement cash_flow
yf analyst AAPL                          # Targets + recs + estimates
yf holders AAPL                          # Ownership breakdown
yf options AAPL                          # Options chain (nearest expiry)
yf options SPY --date 2026-06-20 --type calls  # Specific expiry, calls only
yf earnings AAPL                         # Earnings dates + EPS history
yf dividends KO --period 10y            # 10 years of dividends
```

### Multi-Ticker

```bash
yf compare AAPL MSFT GOOG AMZN --period 1mo
yf compare SPY QQQ IWM DIA --period ytd
```

### Market-Wide

```bash
yf macro                                 # Full report (indices + bonds + commodities + sectors + news)
yf macro --section indices               # Just indices
yf macro --section bonds                 # Treasury yields + TLT
yf macro --section commodities           # Gold, oil, silver, DXY, BTC, ETH
yf macro --section sectors               # S&P sector ETFs
yf macro --section news                  # Top market news
yf sectors                               # Sector performance ranking
yf screen day_gainers                    # Today's biggest % gainers
yf screen most_actives                   # Highest volume
yf screen day_losers                     # Biggest losers
yf screen most_shorted_stocks            # Highest short interest
```

### Calendar & Search

```bash
yf calendar earnings                     # This week's earnings (NVDA, CRM, etc.)
yf calendar economic                     # Economic events (CPI, FOMC, etc.)
yf calendar ipo                          # Upcoming IPOs
yf search "artificial intelligence"      # Find tickers + related news
```

### Available Periods & Intervals

**Periods:** `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `10y`, `ytd`, `max`

**Intervals:** `1m`, `2m`, `5m`, `15m`, `30m`, `60m`, `90m`, `1h`, `1d`, `5d`, `1wk`, `1mo`, `3mo`

> Intraday intervals (< 1d) are limited to 60 days of history.

### Predefined Screeners

`day_gainers` | `day_losers` | `most_actives` | `most_shorted_stocks` | `aggressive_small_caps` | `growth_technology_stocks` | `undervalued_growth_stocks` | `undervalued_large_caps` | `small_cap_gainers`

## Common Workflows

### Quick Stock Check
```
/yfinance price AAPL
/yfinance news AAPL --count 3
```

### Company Deep Dive
```
/yfinance info MSFT
/yfinance financials MSFT
/yfinance financials MSFT --statement balance_sheet
/yfinance analyst MSFT
/yfinance holders MSFT
```

### Morning Macro Briefing
```
/yfinance macro
/yfinance calendar earnings
```

### Sector Rotation Analysis
```
/yfinance sectors
/yfinance compare XLK XLF XLE XLV --period 3mo
```

### Screening for Opportunities
```
/yfinance screen day_gainers --count 10
/yfinance screen most_shorted_stocks
```

## Ticker Format Reference

| Type | Format | Examples |
|------|--------|---------|
| Stocks | `AAPL` | AAPL, MSFT, TSLA |
| Indices | `^GSPC` | ^GSPC (S&P 500), ^DJI (Dow), ^IXIC (Nasdaq), ^VIX |
| ETFs | `SPY` | SPY, QQQ, IWM, XLK |
| Futures | `GC=F` | GC=F (Gold), CL=F (Oil), SI=F (Silver) |
| Forex | `EURUSD=X` | EURUSD=X, GBPUSD=X, DX-Y.NYB (DXY) |
| Crypto | `BTC-USD` | BTC-USD, ETH-USD, SOL-USD |
| Yields | `^TNX` | ^TNX (10Y), ^TYX (30Y), ^IRX (13W) |

See [references/ticker-map.md](references/ticker-map.md) for a full list.

## Project Structure

```
yfinance-skill/
├── README.md                  # This file
├── LICENSE                    # Apache 2.0
├── setup.sh                   # One-command installer
├── SKILL.md.template          # Skill definition (portable template)
├── SKILL.md                   # Generated at install (gitignored)
├── scripts/
│   └── yf.py                  # CLI tool — 16 subcommands
└── references/
    ├── command-reference.md   # Full command documentation
    └── ticker-map.md          # Ticker symbol reference
```

## How It Works

1. The skill registers with Claude Code / OpenClaw via `SKILL.md`
2. When you ask a financial question, the agent detects the skill's description matches
3. The agent runs `yf.py` with the appropriate subcommand via Bash
4. `yf.py` fetches data from Yahoo Finance using [yfinance](https://github.com/ranaroussi/yfinance) and outputs clean markdown
5. The agent includes the markdown output in its response to you

No API keys are needed — yfinance uses Yahoo Finance's public API.

## Customization

### Add more tickers to the macro report

Edit the ticker dictionaries in `cmd_macro()` inside `scripts/yf.py`. The default lists cover:
- 5 major indices
- 4 bond/yield instruments
- 8 commodities/currencies/crypto
- 11 S&P sector ETFs

### Add new commands

Add a new `cmd_yourcommand(args)` function to `scripts/yf.py`, register it in the argparse subparsers and handlers dict, then update `SKILL.md.template`.

## Disclaimer

This skill uses [yfinance](https://github.com/ranaroussi/yfinance), which is **not** affiliated, endorsed, or vetted by Yahoo, Inc. Yahoo Finance data is intended for personal use and research purposes. Refer to Yahoo's [terms of use](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) for details on your rights to use the data.

## License

Apache 2.0 — see [LICENSE](LICENSE).
