#!/usr/bin/env python3
"""yfinance CLI for Claude Code skill — fetch financial data as markdown."""

import argparse
import sys
import warnings
from datetime import datetime, timedelta

warnings.filterwarnings('ignore')

import yfinance as yf
import pandas as pd


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt_number(n, decimals=2):
    """Format number with K/M/B/T suffixes."""
    if n is None or (isinstance(n, float) and pd.isna(n)):
        return '-'
    abs_n = abs(n)
    sign = '-' if n < 0 else ''
    if abs_n >= 1e12:
        return f'{sign}{abs_n/1e12:.{decimals}f}T'
    if abs_n >= 1e9:
        return f'{sign}{abs_n/1e9:.{decimals}f}B'
    if abs_n >= 1e6:
        return f'{sign}{abs_n/1e6:.{decimals}f}M'
    if abs_n >= 1e3:
        return f'{sign}{abs_n/1e3:.{decimals}f}K'
    return f'{sign}{abs_n:.{decimals}f}'


def fmt_pct(n):
    """Format as percentage with +/- sign."""
    if n is None or (isinstance(n, float) and pd.isna(n)):
        return '-'
    return f'{n:+.2f}%'


def fmt_price(n, currency='$'):
    """Format price with currency symbol."""
    if n is None or (isinstance(n, float) and pd.isna(n)):
        return '-'
    if abs(n) >= 1000:
        return f'{currency}{n:,.2f}'
    if abs(n) >= 1:
        return f'{currency}{n:.2f}'
    return f'{currency}{n:.4f}'


def safe_get(d, key, default='-'):
    """Safe dict access for info fields that may be missing."""
    val = d.get(key)
    if val is None:
        return default
    return val


def df_to_markdown(df, max_rows=30, float_fmt=None):
    """Convert a pandas DataFrame to a markdown table string."""
    if df is None or df.empty:
        return '*No data available*'

    display_df = df.head(max_rows).copy()
    truncated = len(df) > max_rows

    # Format floats
    if float_fmt:
        for col in display_df.select_dtypes(include=['float64', 'float32']).columns:
            display_df[col] = display_df[col].apply(
                lambda x: float_fmt(x) if pd.notna(x) else '-'
            )

    # Build header
    cols = list(display_df.columns)
    idx_name = display_df.index.name or ''
    header = f'| {idx_name} | ' + ' | '.join(str(c) for c in cols) + ' |'
    sep = '|' + '---|' * (len(cols) + 1)

    # Build rows
    rows = []
    for idx, row in display_df.iterrows():
        idx_str = str(idx)
        if hasattr(idx, 'strftime'):
            idx_str = idx.strftime('%Y-%m-%d')
        vals = ' | '.join(str(v) if pd.notna(v) else '-' for v in row)
        rows.append(f'| {idx_str} | {vals} |')

    table = '\n'.join([header, sep] + rows)
    if truncated:
        table += f'\n\n*Showing {max_rows} of {len(df)} rows*'
    return table


def dict_to_table(d, headers=('Field', 'Value')):
    """Convert a dict to a 2-column markdown table."""
    header = f'| {headers[0]} | {headers[1]} |'
    sep = '|---|---|'
    rows = [f'| {k} | {v} |' for k, v in d.items()]
    return '\n'.join([header, sep] + rows)


def pct_change(current, previous):
    """Calculate percentage change."""
    if current is None or previous is None or previous == 0:
        return None
    return ((current - previous) / abs(previous)) * 100


def get_period_changes(ticker_sym, periods=None):
    """Get price changes over multiple periods for a ticker."""
    if periods is None:
        periods = {'Daily': '5d', 'Weekly': '5d', 'Monthly': '1mo', 'YTD': 'ytd'}

    t = yf.Ticker(ticker_sym)
    results = {}

    for label, period in periods.items():
        try:
            hist = t.history(period=period)
            if hist.empty:
                results[label] = None
                continue
            current = hist['Close'].iloc[-1]
            if label == 'Daily' and len(hist) > 1:
                prev = hist['Close'].iloc[-2]
                results[label] = pct_change(current, prev)
            else:
                first = hist['Close'].iloc[0]
                results[label] = pct_change(current, first)
            if 'current' not in results:
                results['current'] = current
        except Exception:
            results[label] = None

    if 'current' not in results:
        try:
            hist = t.history(period='5d')
            results['current'] = hist['Close'].iloc[-1] if not hist.empty else None
        except Exception:
            results['current'] = None

    return results


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def cmd_price(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    try:
        fi = t.fast_info
        info = t.info
    except Exception:
        fi = None
        info = {}

    name = safe_get(info, 'shortName', sym)
    hist = t.history(period='5d')

    if hist.empty and fi is None:
        print(f'No data found for {sym}', file=sys.stderr)
        sys.exit(1)

    current = fi.last_price if fi else (hist['Close'].iloc[-1] if not hist.empty else None)
    prev_close = fi.previous_close if fi else None
    day_open = fi.open if fi else None
    day_high = fi.day_high if fi else None
    day_low = fi.day_low if fi else None
    volume = fi.last_volume if fi else None
    market_cap = fi.market_cap if fi else None
    year_high = fi.year_high if fi else None
    year_low = fi.year_low if fi else None

    change = (current - prev_close) if current and prev_close else None
    change_pct = pct_change(current, prev_close)

    data = {}
    data['Last Price'] = fmt_price(current)
    if change is not None:
        data['Change'] = f'{fmt_price(change)} ({fmt_pct(change_pct)})'
    if prev_close:
        data['Prev Close'] = fmt_price(prev_close)
    if day_open:
        data['Open'] = fmt_price(day_open)
    if day_low and day_high:
        data['Day Range'] = f'{fmt_price(day_low)} — {fmt_price(day_high)}'
    if year_low and year_high:
        data['52-Week Range'] = f'{fmt_price(year_low)} — {fmt_price(year_high)}'
    if volume:
        data['Volume'] = fmt_number(volume, 0)
    if market_cap:
        data['Market Cap'] = fmt_number(market_cap, 2)

    print(f'## {sym} — {name}\n')
    print(dict_to_table(data, ('Metric', 'Value')))
    print(f'\n*As of {datetime.now().strftime("%Y-%m-%d")}*')


def cmd_info(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)
    info = t.info

    if not info:
        print(f'No info found for {sym}', file=sys.stderr)
        sys.exit(1)

    name = safe_get(info, 'shortName', sym)

    fields = {
        'Sector': safe_get(info, 'sector'),
        'Industry': safe_get(info, 'industry'),
        'Employees': fmt_number(safe_get(info, 'fullTimeEmployees', None), 0) if info.get('fullTimeEmployees') else '-',
        'Market Cap': fmt_number(info.get('marketCap'), 2) if info.get('marketCap') else '-',
        'P/E (TTM)': f"{info['trailingPE']:.2f}" if info.get('trailingPE') else '-',
        'Forward P/E': f"{info['forwardPE']:.2f}" if info.get('forwardPE') else '-',
        'EPS (TTM)': fmt_price(info.get('trailingEps')) if info.get('trailingEps') else '-',
        'Dividend Yield': f"{info['dividendYield']:.2f}%" if info.get('dividendYield') else '-',
        'Beta': f"{info['beta']:.3f}" if info.get('beta') else '-',
        'Revenue Growth': fmt_pct(info['revenueGrowth']*100) if info.get('revenueGrowth') else '-',
        'Earnings Growth': fmt_pct(info['earningsGrowth']*100) if info.get('earningsGrowth') else '-',
        'Profit Margin': f"{info['profitMargins']*100:.1f}%" if info.get('profitMargins') else '-',
        'ROE': f"{info['returnOnEquity']*100:.1f}%" if info.get('returnOnEquity') else '-',
        'Debt/Equity': f"{info['debtToEquity']:.1f}" if info.get('debtToEquity') else '-',
        'Free Cash Flow': fmt_number(info.get('freeCashflow'), 2) if info.get('freeCashflow') else '-',
        'Total Revenue': fmt_number(info.get('totalRevenue'), 2) if info.get('totalRevenue') else '-',
        'Net Income': fmt_number(info.get('netIncomeToCommon'), 2) if info.get('netIncomeToCommon') else '-',
        'Cash': fmt_number(info.get('totalCash'), 2) if info.get('totalCash') else '-',
        'Debt': fmt_number(info.get('totalDebt'), 2) if info.get('totalDebt') else '-',
        'Target Price (Mean)': fmt_price(info.get('targetMeanPrice')) if info.get('targetMeanPrice') else '-',
        'Recommendation': safe_get(info, 'recommendationKey'),
    }

    print(f'## {sym} — {name}\n')
    print(dict_to_table(fields))

    desc = info.get('longBusinessSummary')
    if desc:
        print(f'\n**Description:** {desc}')


def cmd_history(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    kwargs = {}
    if args.start:
        kwargs['start'] = args.start
    if args.end:
        kwargs['end'] = args.end
    if not args.start:
        kwargs['period'] = args.period

    kwargs['interval'] = args.interval

    hist = t.history(**kwargs)
    if hist.empty:
        print(f'No history found for {sym}', file=sys.stderr)
        sys.exit(1)

    display = hist[['Open', 'High', 'Low', 'Close', 'Volume']].copy()
    display['Open'] = display['Open'].apply(lambda x: f'{x:.2f}')
    display['High'] = display['High'].apply(lambda x: f'{x:.2f}')
    display['Low'] = display['Low'].apply(lambda x: f'{x:.2f}')
    display['Close'] = display['Close'].apply(lambda x: f'{x:.2f}')
    display['Volume'] = display['Volume'].apply(lambda x: fmt_number(x, 0))

    print(f'## {sym} — Price History ({args.period}, {args.interval})\n')
    print(df_to_markdown(display, max_rows=args.rows))


def cmd_news(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)
    news = t.get_news(count=args.count, tab=args.tab)

    if not news:
        print(f'No news found for {sym}', file=sys.stderr)
        sys.exit(1)

    name = safe_get(t.info, 'shortName', sym)
    print(f'## {sym} — Latest News\n')

    for i, item in enumerate(news, 1):
        c = item.get('content', {})
        title = c.get('title', 'No title')
        summary = c.get('summary', '')
        provider = c.get('provider', {}).get('displayName', 'Unknown')
        pub_date = c.get('pubDate', '')
        url_obj = c.get('clickThroughUrl') or c.get('canonicalUrl') or {}
        url = url_obj.get('url', '')

        # Format date
        date_str = ''
        if pub_date:
            try:
                dt = datetime.fromisoformat(pub_date.replace('Z', '+00:00'))
                date_str = dt.strftime('%b %d, %H:%M')
            except Exception:
                date_str = pub_date[:10]

        print(f'{i}. **{title}** — {provider}, {date_str}')
        if summary:
            print(f'   > {summary[:250]}')
        if url:
            print(f'   [Read more]({url})')
        print()


def cmd_financials(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    stmt_map = {
        'income_stmt': ('Income Statement', t.get_income_stmt),
        'balance_sheet': ('Balance Sheet', t.get_balance_sheet),
        'cash_flow': ('Cash Flow', t.get_cash_flow),
    }

    stmt_name, getter = stmt_map.get(args.statement, stmt_map['income_stmt'])

    try:
        df = getter(pretty=True, freq=args.freq)
    except Exception as e:
        print(f'Error fetching {stmt_name} for {sym}: {e}', file=sys.stderr)
        sys.exit(1)

    if df is None or df.empty:
        print(f'No {stmt_name} data for {sym}', file=sys.stderr)
        sys.exit(1)

    # Format columns as dates
    df.columns = [c.strftime('%Y-%m-%d') if hasattr(c, 'strftime') else str(c) for c in df.columns]

    # Format numbers
    for col in df.columns:
        df[col] = df[col].apply(lambda x: fmt_number(x, 1) if pd.notna(x) else '-')

    print(f'## {sym} — {stmt_name} ({args.freq})\n')
    # Print as markdown table
    header = f'| Line Item | ' + ' | '.join(df.columns) + ' |'
    sep = '|---|' + '---|' * len(df.columns)
    print(header)
    print(sep)
    for idx, row in df.iterrows():
        vals = ' | '.join(str(v) for v in row)
        print(f'| {idx} | {vals} |')


def cmd_analyst(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)
    info = t.info
    name = safe_get(info, 'shortName', sym)

    print(f'## {sym} — Analyst Data\n')

    # Price targets
    try:
        pt = t.analyst_price_targets
        if pt is not None and isinstance(pt, dict) and any(v is not None for v in pt.values()):
            print('### Price Targets\n')
            pt_data = {
                'Current Price': fmt_price(info.get('currentPrice')),
                'Target Low': fmt_price(pt.get('low')),
                'Target Mean': fmt_price(pt.get('mean')),
                'Target Median': fmt_price(pt.get('median')),
                'Target High': fmt_price(pt.get('high')),
            }
            print(dict_to_table(pt_data))
            print()
    except Exception:
        pass

    # Recommendations
    try:
        rec = t.recommendations
        if rec is not None and not rec.empty:
            print('### Recommendations\n')
            print(df_to_markdown(rec.tail(6), max_rows=6))
            print()
    except Exception:
        pass

    # Earnings estimates
    try:
        ee = t.earnings_estimate
        if ee is not None and not ee.empty:
            print('### Earnings Estimates\n')
            display = ee.copy()
            for col in display.columns:
                display[col] = display[col].apply(lambda x: f'{x:.2f}' if pd.notna(x) and isinstance(x, (int, float)) else str(x) if pd.notna(x) else '-')
            print(df_to_markdown(display))
            print()
    except Exception:
        pass

    # Growth estimates
    try:
        ge = t.growth_estimates
        if ge is not None and not ge.empty:
            print('### Growth Estimates\n')
            display = ge.copy()
            for col in display.columns:
                display[col] = display[col].apply(
                    lambda x: f'{x*100:.1f}%' if pd.notna(x) and isinstance(x, (int, float)) else str(x) if pd.notna(x) else '-'
                )
            print(df_to_markdown(display))
            print()
    except Exception:
        pass


def cmd_holders(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    print(f'## {sym} — Ownership\n')

    # Major holders
    try:
        mh = t.major_holders
        if mh is not None and not mh.empty:
            print('### Major Holders\n')
            print(df_to_markdown(mh))
            print()
    except Exception:
        pass

    # Institutional holders
    try:
        ih = t.institutional_holders
        if ih is not None and not ih.empty:
            print('### Top Institutional Holders\n')
            display = ih.head(10).copy()
            if 'Value' in display.columns:
                display['Value'] = display['Value'].apply(lambda x: fmt_number(x, 1) if pd.notna(x) else '-')
            if 'Shares' in display.columns:
                display['Shares'] = display['Shares'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
            if 'pctHeld' in display.columns:
                display['pctHeld'] = display['pctHeld'].apply(lambda x: f'{x*100:.2f}%' if pd.notna(x) else '-')
            print(df_to_markdown(display))
            print()
    except Exception:
        pass

    # Mutual fund holders
    try:
        mfh = t.mutualfund_holders
        if mfh is not None and not mfh.empty:
            print('### Top Mutual Fund Holders\n')
            display = mfh.head(10).copy()
            if 'Value' in display.columns:
                display['Value'] = display['Value'].apply(lambda x: fmt_number(x, 1) if pd.notna(x) else '-')
            if 'Shares' in display.columns:
                display['Shares'] = display['Shares'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
            print(df_to_markdown(display))
            print()
    except Exception:
        pass


def cmd_options(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    # List expiration dates
    try:
        expirations = t.options
    except Exception:
        print(f'No options data for {sym}', file=sys.stderr)
        sys.exit(1)

    if not expirations:
        print(f'No options expirations found for {sym}', file=sys.stderr)
        sys.exit(1)

    date = args.date or expirations[0]

    print(f'## {sym} — Options Chain ({date})\n')
    print(f'**Expirations available:** {", ".join(expirations[:10])}')
    if len(expirations) > 10:
        print(f'*...and {len(expirations)-10} more*')
    print()

    try:
        chain = t.option_chain(date)
    except Exception as e:
        print(f'Error fetching option chain: {e}', file=sys.stderr)
        sys.exit(1)

    show_calls = args.type in ('calls', 'both')
    show_puts = args.type in ('puts', 'both')

    display_cols = ['strike', 'lastPrice', 'bid', 'ask', 'volume', 'openInterest', 'impliedVolatility']
    rename = {'strike': 'Strike', 'lastPrice': 'Last', 'bid': 'Bid', 'ask': 'Ask',
              'volume': 'Vol', 'openInterest': 'OI', 'impliedVolatility': 'IV'}

    if show_calls and chain.calls is not None and not chain.calls.empty:
        print('### Calls\n')
        calls = chain.calls[display_cols].copy()
        calls['impliedVolatility'] = calls['impliedVolatility'].apply(lambda x: f'{x*100:.1f}%' if pd.notna(x) else '-')
        calls['volume'] = calls['volume'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
        calls['openInterest'] = calls['openInterest'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
        calls = calls.rename(columns=rename)
        print(df_to_markdown(calls, max_rows=args.rows))
        print()

    if show_puts and chain.puts is not None and not chain.puts.empty:
        print('### Puts\n')
        puts = chain.puts[display_cols].copy()
        puts['impliedVolatility'] = puts['impliedVolatility'].apply(lambda x: f'{x*100:.1f}%' if pd.notna(x) else '-')
        puts['volume'] = puts['volume'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
        puts['openInterest'] = puts['openInterest'].apply(lambda x: fmt_number(x, 0) if pd.notna(x) else '-')
        puts = puts.rename(columns=rename)
        print(df_to_markdown(puts, max_rows=args.rows))
        print()


def cmd_earnings(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    print(f'## {sym} — Earnings\n')

    # Earnings dates
    try:
        ed = t.earnings_dates
        if ed is not None and not ed.empty:
            print('### Earnings Dates\n')
            display = ed.head(12).copy()
            for col in display.columns:
                display[col] = display[col].apply(
                    lambda x: f'{x:.2f}' if pd.notna(x) and isinstance(x, (int, float)) else str(x) if pd.notna(x) else '-'
                )
            print(df_to_markdown(display, max_rows=12))
            print()
    except Exception:
        pass

    # Earnings history
    try:
        eh = t.earnings_history
        if eh is not None and not eh.empty:
            print('### Earnings History (Surprise %)\n')
            display = eh.copy()
            for col in display.columns:
                display[col] = display[col].apply(
                    lambda x: f'{x:.2f}' if pd.notna(x) and isinstance(x, (int, float)) else str(x) if pd.notna(x) else '-'
                )
            print(df_to_markdown(display))
            print()
    except Exception:
        pass


def cmd_dividends(args):
    sym = args.ticker.upper()
    t = yf.Ticker(sym)

    divs = t.get_dividends(period=args.period)
    if divs is None or divs.empty:
        print(f'No dividend data for {sym}', file=sys.stderr)
        sys.exit(1)

    print(f'## {sym} — Dividend History ({args.period})\n')

    df = divs.to_frame(name='Dividend')
    df['Dividend'] = df['Dividend'].apply(lambda x: fmt_price(x))
    print(df_to_markdown(df, max_rows=30))


def cmd_compare(args):
    tickers = [s.upper() for s in args.tickers]
    period = args.period

    print(f'## Price Comparison ({period})\n')

    rows = []
    for sym in tickers:
        try:
            t = yf.Ticker(sym)
            hist = t.history(period=period)
            if hist.empty:
                rows.append((sym, '-', '-', '-', '-'))
                continue
            current = hist['Close'].iloc[-1]
            first = hist['Close'].iloc[0]
            chg = current - first
            chg_pct = pct_change(current, first)
            vol = hist['Volume'].iloc[-1] if 'Volume' in hist.columns else None
            rows.append((sym, fmt_price(current), fmt_price(chg), fmt_pct(chg_pct), fmt_number(vol, 0) if vol else '-'))
        except Exception:
            rows.append((sym, '-', '-', '-', '-'))

    header = '| Ticker | Last Price | Period Chg | Period % | Volume |'
    sep = '|---|---|---|---|---|'
    print(header)
    print(sep)
    for r in rows:
        print(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |')


def cmd_macro(args):
    section = args.section

    indices = {
        'S&P 500': '^GSPC', 'Dow Jones': '^DJI', 'Nasdaq': '^IXIC',
        'Russell 2000': '^RUT', 'VIX': '^VIX',
    }
    bonds = {
        '13W T-Bill': '^IRX', '10Y Treasury': '^TNX',
        '30Y Treasury': '^TYX', 'TLT (20Y+ Bond)': 'TLT',
    }
    commodities = {
        'Gold': 'GC=F', 'Silver': 'SI=F', 'WTI Crude': 'CL=F',
        'Natural Gas': 'NG=F', 'DXY': 'DX-Y.NYB', 'EUR/USD': 'EURUSD=X',
        'BTC': 'BTC-USD', 'ETH': 'ETH-USD',
    }
    sector_etfs = {
        'Technology': 'XLK', 'Financials': 'XLF', 'Healthcare': 'XLV',
        'Energy': 'XLE', 'Consumer Disc.': 'XLY', 'Consumer Staples': 'XLP',
        'Industrials': 'XLI', 'Materials': 'XLB', 'Utilities': 'XLU',
        'Real Estate': 'XLRE', 'Communication': 'XLC',
    }

    print(f'# Macro Report — {datetime.now().strftime("%Y-%m-%d")}\n')

    def print_section(title, ticker_map, is_yield=False):
        print(f'## {title}\n')
        header = '| Name | Level | Daily | Weekly | Monthly | YTD |'
        sep = '|---|---|---|---|---|---|'
        print(header)
        print(sep)

        results = []
        for name, sym in ticker_map.items():
            try:
                changes = get_period_changes(sym)
                current = changes.get('current')
                level = f'{current:.2f}' if current else '-'
                if is_yield and 'Treasury' in name or 'T-Bill' in name:
                    level += '%'
                row = (name, level,
                       fmt_pct(changes.get('Daily')),
                       fmt_pct(changes.get('Weekly')),
                       fmt_pct(changes.get('Monthly')),
                       fmt_pct(changes.get('YTD')))
                results.append(row)
            except Exception:
                results.append((name, '-', '-', '-', '-', '-'))

        for r in results:
            print(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |')
        print()
        return results

    if section in ('all', 'indices'):
        print_section('Major Indices', indices)

    if section in ('all', 'bonds'):
        print_section('Fixed Income & Yields', bonds, is_yield=True)

    if section in ('all', 'commodities'):
        print_section('Commodities, Currencies & Crypto', commodities)

    if section in ('all', 'sectors'):
        results = []
        print('## Sector Performance (S&P 500)\n')
        header = '| Sector | ETF | Level | Daily | Weekly | Monthly | YTD |'
        sep = '|---|---|---|---|---|---|---|'
        print(header)
        print(sep)

        sector_results = []
        for name, sym in sector_etfs.items():
            try:
                changes = get_period_changes(sym)
                current = changes.get('current')
                level = fmt_price(current) if current else '-'
                ytd = changes.get('YTD')
                sector_results.append((name, sym, level,
                                       fmt_pct(changes.get('Daily')),
                                       fmt_pct(changes.get('Weekly')),
                                       fmt_pct(changes.get('Monthly')),
                                       fmt_pct(ytd),
                                       ytd if ytd else -999))
            except Exception:
                sector_results.append((name, sym, '-', '-', '-', '-', '-', -999))

        # Sort by YTD descending
        sector_results.sort(key=lambda x: x[7], reverse=True)
        for r in sector_results:
            print(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |')
        print()

    if section in ('all', 'news'):
        print('## Top Market News\n')
        news_tickers = ['^GSPC', '^DJI', '^IXIC', 'SPY', 'QQQ']
        seen_ids = set()
        all_news = []

        for sym in news_tickers:
            try:
                t = yf.Ticker(sym)
                news = t.news or []
                for item in news:
                    nid = item.get('id')
                    if nid not in seen_ids:
                        seen_ids.add(nid)
                        c = item.get('content', {})
                        all_news.append({
                            'title': c.get('title', ''),
                            'summary': c.get('summary', ''),
                            'pubDate': c.get('pubDate', ''),
                            'provider': c.get('provider', {}).get('displayName', ''),
                            'url': (c.get('clickThroughUrl') or c.get('canonicalUrl') or {}).get('url', ''),
                        })
            except Exception:
                pass

        all_news.sort(key=lambda x: x['pubDate'], reverse=True)
        for i, a in enumerate(all_news[:10], 1):
            date_str = a['pubDate'][:10] if a['pubDate'] else ''
            print(f'{i}. **{a["title"]}** — {a["provider"]}, {date_str}')
            if a['summary']:
                print(f'   > {a["summary"][:200]}')
            if a['url']:
                print(f'   [Read more]({a["url"]})')
            print()

    print(f'---\n*Data source: Yahoo Finance | Generated {datetime.now().strftime("%Y-%m-%d %H:%M UTC")}*')


def cmd_sectors(args):
    sector_etfs = {
        'Technology': 'XLK', 'Financials': 'XLF', 'Healthcare': 'XLV',
        'Energy': 'XLE', 'Consumer Disc.': 'XLY', 'Consumer Staples': 'XLP',
        'Industrials': 'XLI', 'Materials': 'XLB', 'Utilities': 'XLU',
        'Real Estate': 'XLRE', 'Communication': 'XLC',
    }

    print('## S&P 500 Sector Performance\n')
    header = '| Rank | Sector | ETF | Last | Daily | 1W | 1M | YTD |'
    sep = '|---|---|---|---|---|---|---|---|'
    print(header)
    print(sep)

    results = []
    for name, sym in sector_etfs.items():
        try:
            changes = get_period_changes(sym)
            current = changes.get('current')
            ytd = changes.get('YTD')
            results.append((name, sym, current,
                            changes.get('Daily'),
                            changes.get('Weekly'),
                            changes.get('Monthly'),
                            ytd))
        except Exception:
            results.append((name, sym, None, None, None, None, None))

    # Sort by YTD
    results.sort(key=lambda x: x[6] if x[6] is not None else -999, reverse=True)

    for i, r in enumerate(results, 1):
        print(f'| {i} | {r[0]} | {r[1]} | {fmt_price(r[2])} | {fmt_pct(r[3])} | {fmt_pct(r[4])} | {fmt_pct(r[5])} | {fmt_pct(r[6])} |')


def cmd_screen(args):
    query = args.query
    count = args.count

    try:
        result = yf.screen(query, count=count)
    except Exception as e:
        print(f'Error running screener "{query}": {e}', file=sys.stderr)
        sys.exit(1)

    if not result:
        print(f'No results for screener "{query}"', file=sys.stderr)
        sys.exit(1)

    quotes = result.get('quotes', [])
    title = result.get('title', query)

    print(f'## Screener: {title}\n')

    if not quotes:
        print('*No results*')
        return

    header = '| # | Symbol | Name | Price | Change % | Volume | Mkt Cap |'
    sep = '|---|---|---|---|---|---|---|'
    print(header)
    print(sep)

    for i, q in enumerate(quotes[:count], 1):
        sym = q.get('symbol', '-')
        name = q.get('shortName', q.get('longName', '-'))
        if name and len(name) > 30:
            name = name[:27] + '...'
        price = fmt_price(q.get('regularMarketPrice'))
        chg_pct = fmt_pct(q.get('regularMarketChangePercent'))
        vol = fmt_number(q.get('regularMarketVolume'), 0) if q.get('regularMarketVolume') else '-'
        mcap = fmt_number(q.get('marketCap'), 1) if q.get('marketCap') else '-'
        print(f'| {i} | {sym} | {name} | {price} | {chg_pct} | {vol} | {mcap} |')


def cmd_calendar(args):
    cal_type = args.type

    print(f'## {cal_type.title()} Calendar\n')

    try:
        cals = yf.Calendars()
    except Exception as e:
        print(f'*Calendar API unavailable: {e}*')
        return

    if cal_type == 'earnings':
        try:
            data = cals.earnings_calendar
            if data is not None and not data.empty:
                display = data.copy()
                if 'Marketcap' in display.columns:
                    display['Marketcap'] = display['Marketcap'].apply(
                        lambda x: fmt_number(x, 1) if pd.notna(x) else '-'
                    )
                print(df_to_markdown(display, max_rows=30))
            else:
                print('*No earnings calendar data available*')
        except Exception as e:
            print(f'*Earnings calendar unavailable: {e}*')

    elif cal_type == 'economic':
        try:
            data = cals.economic_events_calendar
            if data is not None and not data.empty:
                print(df_to_markdown(data, max_rows=30))
            else:
                print('*No economic calendar data available*')
        except Exception as e:
            print(f'*Economic calendar unavailable: {e}*')

    elif cal_type == 'ipo':
        try:
            data = cals.ipo_info_calendar
            if data is not None and not data.empty:
                print(df_to_markdown(data, max_rows=30))
            else:
                print('*No IPO calendar data available*')
        except Exception as e:
            print(f'*IPO calendar unavailable: {e}*')

    else:
        print(f'Unknown calendar type: {cal_type}. Use: earnings, economic, ipo')


def cmd_search(args):
    query = args.query

    try:
        results = yf.Search(query)
    except Exception as e:
        print(f'Search error: {e}', file=sys.stderr)
        sys.exit(1)

    print(f'## Search: "{query}"\n')

    # Quotes
    quotes = results.quotes if hasattr(results, 'quotes') else []
    if quotes:
        print('### Matching Tickers\n')
        header = '| Symbol | Name | Type | Exchange |'
        sep = '|---|---|---|---|'
        print(header)
        print(sep)
        for q in quotes[:10]:
            sym = q.get('symbol', '-')
            name = q.get('shortname', q.get('longname', '-'))
            qtype = q.get('quoteType', '-')
            exch = q.get('exchange', '-')
            print(f'| {sym} | {name} | {qtype} | {exch} |')
        print()

    # News
    news = results.news if hasattr(results, 'news') else []
    if news:
        print('### Related News\n')
        for i, item in enumerate(news[:5], 1):
            title = item.get('title', 'No title')
            publisher = item.get('publisher', '')
            link = item.get('link', '')
            print(f'{i}. **{title}** — {publisher}')
            if link:
                print(f'   [Read more]({link})')
        print()


# ---------------------------------------------------------------------------
# Main — argparse setup
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='yfinance CLI — fetch financial data as markdown',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest='command', required=True)

    # price
    p = subparsers.add_parser('price', help='Current price snapshot')
    p.add_argument('ticker', help='Ticker symbol')

    # info
    p = subparsers.add_parser('info', help='Company profile and fundamentals')
    p.add_argument('ticker', help='Ticker symbol')

    # history
    p = subparsers.add_parser('history', help='Historical OHLCV data')
    p.add_argument('ticker', help='Ticker symbol')
    p.add_argument('--period', default='1mo', help='Period: 1d,5d,1mo,3mo,6mo,1y,2y,5y,10y,ytd,max')
    p.add_argument('--interval', default='1d', help='Interval: 1m,2m,5m,15m,30m,60m,90m,1h,1d,5d,1wk,1mo,3mo')
    p.add_argument('--start', default=None, help='Start date (YYYY-MM-DD)')
    p.add_argument('--end', default=None, help='End date (YYYY-MM-DD)')
    p.add_argument('--rows', type=int, default=30, help='Max rows to display')

    # news
    p = subparsers.add_parser('news', help='Latest news headlines')
    p.add_argument('ticker', help='Ticker symbol')
    p.add_argument('--count', type=int, default=8, help='Number of articles')
    p.add_argument('--tab', default='news', help='Tab: news, all, press releases')

    # financials
    p = subparsers.add_parser('financials', help='Financial statements')
    p.add_argument('ticker', help='Ticker symbol')
    p.add_argument('--statement', default='income_stmt',
                   choices=['income_stmt', 'balance_sheet', 'cash_flow'],
                   help='Statement type')
    p.add_argument('--freq', default='yearly',
                   choices=['yearly', 'quarterly', 'trailing'],
                   help='Frequency')

    # analyst
    p = subparsers.add_parser('analyst', help='Analyst ratings, price targets, estimates')
    p.add_argument('ticker', help='Ticker symbol')

    # holders
    p = subparsers.add_parser('holders', help='Ownership data')
    p.add_argument('ticker', help='Ticker symbol')

    # options
    p = subparsers.add_parser('options', help='Options chain')
    p.add_argument('ticker', help='Ticker symbol')
    p.add_argument('--date', default=None, help='Expiration date (YYYY-MM-DD)')
    p.add_argument('--type', default='both', choices=['calls', 'puts', 'both'], help='Option type')
    p.add_argument('--rows', type=int, default=30, help='Max rows per table')

    # earnings
    p = subparsers.add_parser('earnings', help='Earnings dates and history')
    p.add_argument('ticker', help='Ticker symbol')

    # dividends
    p = subparsers.add_parser('dividends', help='Dividend history')
    p.add_argument('ticker', help='Ticker symbol')
    p.add_argument('--period', default='5y', help='Period: 1y,2y,5y,10y,max')

    # compare
    p = subparsers.add_parser('compare', help='Compare multiple tickers')
    p.add_argument('tickers', nargs='+', help='Ticker symbols')
    p.add_argument('--period', default='1mo', help='Period for comparison')

    # macro
    p = subparsers.add_parser('macro', help='Macro market report')
    p.add_argument('--section', default='all',
                   choices=['all', 'indices', 'bonds', 'commodities', 'sectors', 'news'],
                   help='Report section')

    # sectors
    p = subparsers.add_parser('sectors', help='S&P 500 sector performance')

    # screen
    p = subparsers.add_parser('screen', help='Stock screener')
    p.add_argument('query', help='Predefined screen name (day_gainers, most_actives, etc.)')
    p.add_argument('--count', type=int, default=25, help='Max results')

    # calendar
    p = subparsers.add_parser('calendar', help='Market calendar')
    p.add_argument('type', choices=['earnings', 'economic', 'ipo'], help='Calendar type')

    # search
    p = subparsers.add_parser('search', help='Search for tickers')
    p.add_argument('query', help='Search query')

    args = parser.parse_args()

    handlers = {
        'price': cmd_price,
        'info': cmd_info,
        'history': cmd_history,
        'news': cmd_news,
        'financials': cmd_financials,
        'analyst': cmd_analyst,
        'holders': cmd_holders,
        'options': cmd_options,
        'earnings': cmd_earnings,
        'dividends': cmd_dividends,
        'compare': cmd_compare,
        'macro': cmd_macro,
        'sectors': cmd_sectors,
        'screen': cmd_screen,
        'calendar': cmd_calendar,
        'search': cmd_search,
    }

    try:
        handlers[args.command](args)
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
