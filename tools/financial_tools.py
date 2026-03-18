import os
import json
import time                   # ← ADDED
from datetime import datetime
from langchain.tools import tool
import yfinance as yf

@tool
def get_stock_info(ticker: str) -> str:
    """
    Fetch live stock price, market cap, P/E ratio,
    52-week high/low, dividend yield, EPS, and analyst
    rating for a given ticker symbol.
    Example input: 'AAPL' or 'TSLA' or 'MSFT'
    Always call this FIRST when researching any company.
    """
    try:
        time.sleep(2)

        stock = yf.Ticker(ticker.upper().strip())  # ← NO session=session

        try:
            fast  = stock.fast_info
            price = fast.last_price
            mc    = fast.market_cap
        except Exception:
            price = "N/A"
            mc    = "N/A"

        info = stock.info

        result = {
            "ticker":           ticker.upper(),
            "company_name":     info.get("longName",           "N/A"),
            "current_price":    info.get("currentPrice",       price),
            "currency":         info.get("currency",           "USD"),
            "market_cap":       info.get("marketCap",          mc),
            "pe_ratio":         info.get("trailingPE",         "N/A"),
            "forward_pe":       info.get("forwardPE",          "N/A"),
            "eps":              info.get("trailingEps",        "N/A"),
            "52w_high":         info.get("fiftyTwoWeekHigh",   "N/A"),
            "52w_low":          info.get("fiftyTwoWeekLow",    "N/A"),
            "dividend_yield":   info.get("dividendYield",      "N/A"),
            "beta":             info.get("beta",               "N/A"),
            "sector":           info.get("sector",             "N/A"),
            "industry":         info.get("industry",           "N/A"),
            "analyst_rating":   info.get("recommendationKey",  "N/A"),
            "target_price":     info.get("targetMeanPrice",    "N/A"),
        }

        mc_val = result["market_cap"]
        if isinstance(mc_val, (int, float)):
            if mc_val >= 1e12:
                result["market_cap_readable"] = f"${mc_val/1e12:.2f}T"
            elif mc_val >= 1e9:
                result["market_cap_readable"] = f"${mc_val/1e9:.2f}B"
            else:
                result["market_cap_readable"] = f"${mc_val/1e6:.2f}M"

        return json.dumps(result, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Could not fetch stock info for {ticker}: {str(e)}"
        })


@tool
def get_income_statement(ticker: str) -> str:
    """
    Fetch the annual income statement for a company.
    Returns revenue, gross profit, operating income,
    net income, and profit margins for the last 3 years.
    Use this to analyze financial health and growth trends.
    Example input: 'AAPL' or 'TSLA' or 'MSFT'
    """
    try:
        time.sleep(3)

        stock       = yf.Ticker(ticker.upper().strip())  # ← NO session=session
        income_stmt = stock.financials

        if income_stmt is None or income_stmt.empty:
            return json.dumps({
                "error": f"No income statement found for {ticker}"
            })

        years    = income_stmt.columns[:3]
        key_rows = {
            "Total Revenue":    "total_revenue",
            "Gross Profit":     "gross_profit",
            "Operating Income": "operating_income",
            "Net Income":       "net_income",
            "EBITDA":           "ebitda",
        }

        result = {}

        for year in years:
            year_str         = str(year.year)
            result[year_str] = {}

            for raw_key, clean_key in key_rows.items():
                if raw_key in income_stmt.index:
                    val = income_stmt.loc[raw_key, year]
                    if hasattr(val, "item"):
                        val = val.item()
                    if isinstance(val, (int, float)):
                        result[year_str][clean_key] = f"${round(val/1e9, 2)}B"
                    else:
                        result[year_str][clean_key] = "N/A"

            try:
                revenue = income_stmt.loc["Total Revenue", year]
                net     = income_stmt.loc["Net Income",    year]
                margin  = round((net / revenue) * 100, 2)
                result[year_str]["net_profit_margin"] = f"{margin}%"
            except Exception:
                result[year_str]["net_profit_margin"] = "N/A"

        return json.dumps({
            "ticker":            ticker.upper(),
            "currency":          "USD (values in Billions)",
            "annual_financials": result
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Could not fetch income statement for {ticker}: {str(e)}"
        })


@tool
def get_company_news(ticker: str) -> str:
    """
    Fetch the 8 most recent news articles about a company
    using its ticker symbol.
    Returns headlines, publishers, publish date, and links.
    Use this to understand recent events and news sentiment.
    Example input: 'AAPL' or 'TSLA' or 'MSFT'
    """
    try:
        time.sleep(2)

        stock      = yf.Ticker(ticker.upper().strip())  # ← NO session=session
        news_items = stock.news

        if not news_items:
            return json.dumps({
                "message": f"No recent news found for {ticker}"
            })

        articles = []

        for item in news_items[:8]:
            content   = item.get("content",        {})
            provider  = content.get("provider",    {})
            canon_url = content.get("canonicalUrl", {})
            title     = content.get("title",       "N/A")
            publisher = provider.get("displayName", "N/A")
            raw_date  = content.get("pubDate",     "N/A")
            date_str  = raw_date[:10] if raw_date != "N/A" else "N/A"
            link      = canon_url.get("url",       "N/A")
            summary   = content.get("summary",     "")

            articles.append({
                "title":     title,
                "publisher": publisher,
                "date":      date_str,
                "link":      link,
                "summary":   summary[:150]
            })

        positive_words = [
            "growth",  "profit",  "beats",   "record",
            "rises",   "gains",   "up",      "strong",
            "launch",  "bullish", "buy",     "upgrade",
            "surge",   "rise"
        ]
        negative_words = [
            "loss",      "falls",    "drops",    "lawsuit",
            "decline",   "cut",      "down",     "weak",
            "miss",      "bearish",  "sell",     "downgrade",
            "expensive", "risk",     "insider selling"
        ]

        pos_count = 0
        neg_count = 0

        for article in articles:
            text = (article["title"] + " " + article["summary"]).lower()
            if any(word in text for word in positive_words):
                pos_count += 1
            if any(word in text for word in negative_words):
                neg_count += 1

        sentiment = (
            "POSITIVE " if pos_count > neg_count else
            "NEGATIVE " if neg_count > pos_count else
            "NEUTRAL "
        )

        return json.dumps({
            "ticker":            ticker.upper(),
            "total_articles":    len(articles),
            "overall_sentiment": sentiment,
            "positive_signals":  pos_count,
            "negative_signals":  neg_count,
            "articles":          articles
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Could not fetch news for {ticker}: {str(e)}"
        })


@tool
def search_web(query: str) -> str:
    """
    Search the live internet for any information about
    a company, market trends, strategy, or financial topic.
    Use this for qualitative research that is NOT available
    in structured financial data.
    Good example queries:
      - 'Apple AI strategy 2024'
      - 'Tesla competition threats 2024'
      - 'Microsoft Azure cloud growth outlook'
    """
    try:
        api_key = os.getenv("TAVILY_API_KEY", "")

        if not api_key or api_key == "your_tavily_key_here":
            return json.dumps({
                "status": "skipped",
                "reason": "TAVILY_API_KEY not set in .env file",
                "tip":    "Get free key at https://app.tavily.com",
                "query":  query
            })

        from langchain_community.tools.tavily_search import TavilySearchResults

        search  = TavilySearchResults(
            max_results=5,
            tavily_api_key=api_key
        )
        results = search.run(query)

        return json.dumps({
            "query":   query,
            "results": results
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Web search failed: {str(e)}",
            "query": query
        })

@tool
def calculate_risk_score(ticker: str) -> str:
    """
    Calculate a risk score from 0 to 10 for any stock.
    Score is based on volatility (beta), valuation (P/E),
    and company size (market cap).
    Score meaning:
      0 to 3  = LOW RISK    (safe, stable company)
      4 to 6  = MEDIUM RISK (balanced)
      7 to 10 = HIGH RISK   (volatile, speculative)
    Always call this before writing the final report.
    Example input: 'AAPL' or 'TSLA' or 'MSFT'
    """
    try:
        stock = yf.Ticker(ticker.upper().strip())
        info  = stock.info

        score      = 0.0
        risk_flags = []

 
        beta = info.get("beta")

        if beta is not None:
            if beta > 2.0:
                score += 3.0
                risk_flags.append(
                    f"🔴 Very high volatility: beta={beta:.2f} (very risky)"
                )
            elif beta > 1.5:
                score += 2.0
                risk_flags.append(
                    f"🟠 High volatility: beta={beta:.2f} (risky)"
                )
            elif beta > 1.0:
                score += 1.0
                risk_flags.append(
                    f"🟡 Moderate volatility: beta={beta:.2f}"
                )
            else:
                risk_flags.append(
                    f"🟢 Low volatility: beta={beta:.2f} (stable)"
                )
        else:
            score += 1.0
            risk_flags.append("⚪ Beta unavailable (adds uncertainty)")

    
        pe = info.get("trailingPE")

        if pe is not None:
            if pe > 60:
                score += 3.0
                risk_flags.append(
                    f"🔴 Extremely high P/E: {pe:.1f} (overvalued)"
                )
            elif pe > 35:
                score += 2.0
                risk_flags.append(
                    f"🟠 High P/E: {pe:.1f} (expensive valuation)"
                )
            elif pe > 20:
                score += 1.0
                risk_flags.append(
                    f"🟡 Moderate P/E: {pe:.1f} (fair valuation)"
                )
            elif pe < 0:
                score += 2.5
                risk_flags.append(
                    f"🔴 Negative P/E: {pe:.1f} (company losing money)"
                )
            else:
                risk_flags.append(
                    f"🟢 Healthy P/E: {pe:.1f} (good valuation)"
                )
        else:
            score += 1.5
            risk_flags.append("⚪ P/E unavailable (possible losses)")

        market_cap = info.get("marketCap", 0)

        if market_cap < 300_000_000:
            score += 2.0
            risk_flags.append("🔴 Micro-cap: very high liquidity risk")

        elif market_cap < 2_000_000_000:
            score += 1.0
            risk_flags.append("🟠 Small-cap: moderate liquidity risk")

        elif market_cap < 10_000_000_000:
            risk_flags.append("🟡 Mid-cap: moderate stability")

        else:
            risk_flags.append("🟢 Large-cap: strong financial stability")

        # ── Final Score ───────────────────────────
        # clamp between 0 and 10
        final_score = round(min(score, 10.0), 1)

        if final_score <= 3:
            risk_level   = "LOW RISK 🟢"
            suitable_for = "Conservative investors"
        elif final_score <= 6:
            risk_level   = "MEDIUM RISK 🟡"
            suitable_for = "Balanced investors"
        else:
            risk_level   = "HIGH RISK 🔴"
            suitable_for = "Aggressive investors only"

        return json.dumps({
            "ticker":        ticker.upper(),
            "risk_score":    final_score,
            "risk_level":    risk_level,
            "suitable_for":  suitable_for,
            "risk_factors":  risk_flags,
            "scoring_note":  "0-3 = Low | 4-6 = Medium | 7-10 = High"
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Risk calculation failed for {ticker}: {str(e)}"
        })

@tool
def get_competitor_data(tickers: str) -> str:
    """
    Compare financial metrics for 2 to 3 competitor
    companies side by side.
    Input: comma separated ticker symbols
    Example input: 'MSFT,GOOGL,META'
    Returns price, market cap, P/E ratio, analyst
    rating, and 52 week return for each company.
    Use this to show how the target company ranks
    against its direct competitors.
    """
    try:
        time.sleep(2)
        # ── Split tickers from comma string ──────
        ticker_list = [
            t.strip().upper()
            for t in tickers.split(",")
        ][:3]                  

        comparison  = {}
        best_pe     = None
        best_ticker = None

        for ticker in ticker_list:
            stock = yf.Ticker(ticker)
            info  = stock.info

            mc = info.get("marketCap", 0)
            if mc and mc >= 1e12:
                mc_fmt = f"${mc/1e12:.2f}T"
            elif mc and mc >= 1e9:
                mc_fmt = f"${mc/1e9:.2f}B"
            else:
                mc_fmt = "N/A"

            week_return = info.get("52WeekChange", None)
            if week_return is not None:
                week_fmt = f"{round(week_return * 100, 1)}%"
            else:
                week_fmt = "N/A"

            pe = info.get("trailingPE", None)
            pe_fmt = round(pe, 1) if pe else "N/A"

            if pe and (best_pe is None or pe < best_pe):
                best_pe     = pe
                best_ticker = ticker

            comparison[ticker] = {
                "company_name":    info.get("longName",           ticker),
                "current_price":   info.get("currentPrice",       "N/A"),
                "market_cap":      mc_fmt,
                "pe_ratio":        pe_fmt,
                "analyst_rating":  info.get("recommendationKey",  "N/A"),
                "52w_return":      week_fmt,
                "sector":          info.get("sector",             "N/A"),
                "dividend_yield":  info.get("dividendYield",      "N/A"),
            }

        # ── Add best value badge ──────────────────
        if best_ticker:
            comparison[best_ticker]["badge"] = "💰 Best Value (Lowest P/E)"

        # ── Find market cap leader ────────────────
        mc_leader = max(
            ticker_list,
            key=lambda t: yf.Ticker(t).info.get("marketCap", 0)
        )
        comparison[mc_leader]["market_leader"] = "👑 Market Cap Leader"

        return json.dumps({
            "comparison":        comparison,
            "companies_compared": len(ticker_list),
            "note": "Lower P/E = better value | Higher market cap = bigger company"
        }, indent=2)

    except Exception as e:
        return json.dumps({
            "error": f"Competitor fetch failed: {str(e)}"
        })
    

