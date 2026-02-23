# Common Ticker Symbols — Yahoo Finance Format

## Major Indices
| Name | Symbol |
|------|--------|
| S&P 500 | `^GSPC` |
| Dow Jones Industrial | `^DJI` |
| Nasdaq Composite | `^IXIC` |
| Russell 2000 | `^RUT` |
| VIX (Volatility) | `^VIX` |
| Nasdaq 100 | `^NDX` |
| S&P 400 Mid-Cap | `^MID` |
| FTSE 100 (UK) | `^FTSE` |
| DAX (Germany) | `^GDAXI` |
| Nikkei 225 (Japan) | `^N225` |
| Hang Seng (HK) | `^HSI` |
| Shanghai Composite | `000001.SS` |

## Index ETFs
| Name | Symbol |
|------|--------|
| SPDR S&P 500 | `SPY` |
| Invesco QQQ (Nasdaq 100) | `QQQ` |
| iShares Russell 2000 | `IWM` |
| SPDR Dow Jones | `DIA` |

## Treasury Yields
| Name | Symbol |
|------|--------|
| 13-Week T-Bill | `^IRX` |
| 5-Year Treasury | `^FVX` |
| 10-Year Treasury | `^TNX` |
| 30-Year Treasury | `^TYX` |

## Bond ETFs
| Name | Symbol |
|------|--------|
| 20+ Year Treasury | `TLT` |
| 7-10 Year Treasury | `IEF` |
| 1-3 Year Treasury | `SHY` |
| US Aggregate Bond | `AGG` |
| High Yield Corporate | `HYG` |
| Investment Grade Corp | `LQD` |

## Commodities (Futures)
| Name | Symbol |
|------|--------|
| Gold | `GC=F` |
| Silver | `SI=F` |
| WTI Crude Oil | `CL=F` |
| Brent Crude | `BZ=F` |
| Natural Gas | `NG=F` |
| Copper | `HG=F` |
| Platinum | `PL=F` |
| Corn | `ZC=F` |
| Wheat | `ZW=F` |
| Soybeans | `ZS=F` |

## Commodity ETFs
| Name | Symbol |
|------|--------|
| SPDR Gold | `GLD` |
| iShares Silver | `SLV` |
| USO Oil Fund | `USO` |
| Invesco DB Commodity | `DBC` |

## Currencies (Forex)
| Name | Symbol |
|------|--------|
| US Dollar Index (DXY) | `DX-Y.NYB` |
| EUR/USD | `EURUSD=X` |
| GBP/USD | `GBPUSD=X` |
| USD/JPY | `JPY=X` |
| USD/CHF | `CHF=X` |
| AUD/USD | `AUDUSD=X` |
| USD/CAD | `CAD=X` |

## Crypto
| Name | Symbol |
|------|--------|
| Bitcoin | `BTC-USD` |
| Ethereum | `ETH-USD` |
| Solana | `SOL-USD` |
| XRP | `XRP-USD` |
| Cardano | `ADA-USD` |
| Dogecoin | `DOGE-USD` |
| Polkadot | `DOT-USD` |
| Avalanche | `AVAX-USD` |

## S&P 500 Sector ETFs (SPDR)
| Sector | Symbol |
|--------|--------|
| Technology | `XLK` |
| Financials | `XLF` |
| Healthcare | `XLV` |
| Energy | `XLE` |
| Consumer Discretionary | `XLY` |
| Consumer Staples | `XLP` |
| Industrials | `XLI` |
| Materials | `XLB` |
| Utilities | `XLU` |
| Real Estate | `XLRE` |
| Communication Services | `XLC` |

## Mega-Cap Tech ("Magnificent 7")
| Company | Symbol |
|---------|--------|
| Apple | `AAPL` |
| Microsoft | `MSFT` |
| Alphabet (Google) | `GOOG` / `GOOGL` |
| Amazon | `AMZN` |
| Nvidia | `NVDA` |
| Meta (Facebook) | `META` |
| Tesla | `TSLA` |

## Resolution Rules
- Symbols are case-insensitive (CLI auto-uppercases)
- If ambiguous, use `yf search <name>` to find the correct symbol
- ADRs typically use the US ticker (e.g., `TSM` for TSMC)
- Dual-listed stocks: use the exchange-specific suffix (e.g., `.L` for London, `.T` for Tokyo)
