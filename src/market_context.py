# -*- coding: utf-8 -*-
"""
Market context detection for LLM prompts.

Detects the market (A-shares, HK, US, JP, KR, TW, AU) from a stock code and returns
market-specific role descriptions so prompts are not hardcoded to a
single market.

Fixes: https://github.com/ZhuLinsen/daily_stock_analysis/issues/644
"""

import re
from typing import Optional

from src.services.market_symbol_utils import get_suffix_market


def detect_market(stock_code: Optional[str]) -> str:
    """Detect market from stock code.

    Returns:
        One of 'cn', 'hk', 'us', 'jp', 'kr', 'tw', 'au', 'br'; 'cn' as fallback.
    """
    if not stock_code:
        return "cn"

    code = stock_code.strip().upper()

    # Explicit offshore suffixes take precedence over bare-symbol heuristics
    # (including ASX symbols starting with HK or containing digits).
    suffix_market = get_suffix_market(code)
    if suffix_market:
        return suffix_market

    # HK stocks: HK00700, 00700.HK, or 5-digit pure numbers
    if code.startswith("HK") or code.endswith(".HK"):
        return "hk"
    lower = code.lower()
    if lower.endswith(".hk"):
        return "hk"
    # 5-digit pure numbers are HK (A-shares are 6-digit)
    if code.isdigit() and len(code) == 5:
        return "hk"

    # US stocks: 1-5 uppercase letters (AAPL, TSLA, GOOGL)
    # Also handles suffixed forms like BRK.B
    if re.match(r'^[A-Z]{1,5}(\.[A-Z]{1,2})?$', code):
        return "us"

    # Default: A-shares (6-digit numbers like 600519, 000001)
    return "cn"


# -- Market-specific role descriptions --

_MARKET_ROLES = {
    "br": {
        "zh": "巴西 B3 证券",
        "en": "Brazilian B3 security",
    },
    "au": {
        "zh": "澳大利亚 ASX 证券",
        "en": "Australian ASX security",
    },
    "cn": {
        "zh": " A 股",
        "en": "China A-shares",
    },
    "hk": {
        "zh": "港股",
        "en": "Hong Kong stock",
    },
    "us": {
        "zh": "美股",
        "en": "US stock",
    },
    "jp": {
        "zh": "日股",
        "en": "Japan stock",
    },
    "kr": {
        "zh": "韩股",
        "en": "Korea stock",
    },
    "tw": {
        "zh": "台股",
        "en": "Taiwan stock",
    },
}

_MARKET_GUIDELINES = {
    "br": {
        "zh": (
            "- 本次分析对象为 **巴西 B3 上市证券**（Yahoo Finance `.SA` 后缀，例如 PETR4.SA、BOVA11.SA）。\n"
            "- 报价按巴西雷亚尔（BRL）解释；财务报表须保留 financialCurrency（部分公司以 USD 编制），不可强行重标。"
            "交易日期与时间使用 America/Sao_Paulo（巴西利亚时间）。\n"
            "- 使用巴西市场语境：B3 无日内涨跌停（极端波动时触发熔断 circuit breaker），T+2 结算，允许日内交易（day trade）；"
            "代码末位数字区分普通股（3, ON）、优先股（4/5/6, PN）和 Unit/ETF/FII（11），BDR 以 32-35 结尾。"
            "宏观关注 Selic 利率、IPCA 通胀、美元/雷亚尔汇率和大宗商品（石油、铁矿石）。"
            "不要套用 A 股涨跌停、T+1、北向资金、龙虎榜或美股交易时段规则。\n"
            "- 根据可靠元数据区分公司股票与 ETF/FII/BDR，类型未知时明确说明，不得仅凭代码或名称猜测。\n"
            "- 日历仅近似常规交易时段，不代表收盘集合竞价边界或日线数据已最终完成。"
        ),
        "en": (
            "- This analysis covers a **Brazilian B3-listed security** (Yahoo Finance `.SA` suffix, e.g. PETR4.SA, BOVA11.SA).\n"
            "- Interpret quoted prices in BRL; preserve financial statement financialCurrency (some issuers report in USD), "
            "never silently relabel it. Use trading dates/times in America/Sao_Paulo (Brasilia time).\n"
            "- Use Brazilian-market context: B3 has no daily price limits (market-wide circuit breakers apply), T+2 settlement, "
            "and day trading is allowed. The ticker's trailing digits distinguish common shares (3, ON), preferred shares "
            "(4/5/6, PN) and units/ETFs/FIIs (11); BDRs end in 32-35. Relevant macro drivers include the Selic rate, IPCA "
            "inflation, USD/BRL and commodities (oil, iron ore). Do not apply China A-share price limits, T+1, Northbound "
            "flows or Dragon Tiger lists, or US session rules.\n"
            "- Distinguish operating companies from ETFs, FIIs and BDRs using reliable instrument metadata; if the type is "
            "unknown, say so instead of guessing from the ticker or name.\n"
            "- The calendar approximates regular trading only, not exact closing-call boundaries or final daily-bar availability."
        ),
    },
    "au": {
        "zh": (
            "- 本次分析对象为 **澳大利亚 ASX 上市证券**（Yahoo Finance `.AX` 后缀）。\n"
            "- 报价按澳元（AUD）解释；财务报表必须保留 financialCurrency（例如 NZD），不可假设全为 AUD。交易日期与时间使用 Australia/Sydney（悉尼，含夏令时）；"
            "若可靠报价元数据明确指定其他币种，须明确标注，不得默认为美元或人民币。\n"
            "- 使用澳大利亚市场语境；不要套用美股 NYSE/NASDAQ 交易时段、SEC 制度或 A 股涨跌停、"
            "T+1 交易限制、北向资金、龙虎榜等规则。\n"
            "- 根据可靠元数据区分公司股票与 ETF：股票关注公司基本面，ETF 关注持仓、基准、费用、"
            "净值及折溢价；类型未知时明确说明，不得仅凭代码或名称猜测，也不要将 ETF 当作经营公司。\n"
            "- 日历仅近似常规交易时段，不代表开收盘竞价的精确边界或日线数据已最终完成。"
        ),
        "en": (
            "- This analysis covers an **Australian ASX-listed security** (Yahoo Finance `.AX` suffix).\n"
            "- Interpret quoted prices in AUD; preserve financial statement financialCurrency (for example NZD), never silently relabel it AUD. Use trading dates/times in Australia/Sydney "
            "(including daylight saving); explicitly label any different currency established by reliable "
            "quote metadata, rather than assuming USD or CNY.\n"
            "- Use Australian-market context; do not apply US NYSE/NASDAQ sessions or SEC rules, or "
            "China A-share price limits, T+1 trading restrictions, Northbound flows or Dragon Tiger lists.\n"
            "- Distinguish company stocks from ETFs using reliable instrument metadata: use company "
            "fundamentals for stocks, and holdings, benchmark, fees, NAV and premium/discount for ETFs. "
            "If the type is unknown, say so; do not guess from the ticker/name or treat an ETF as an operating company.\n"
            "- The calendar approximates regular trading only, not exact opening/closing auction "
            "boundaries or final daily-bar availability."
        ),
    },
    "cn": {
        "zh": (
            "- 本次分析对象为 **A 股**（中国沪深交易所上市股票）。\n"
            "- 请关注 A 股特有的涨跌停机制（±10%/±20%/±30%）、T+1 交易制度及相关政策因素。"
        ),
        "en": (
            "- This analysis covers a **China A-share** (listed on Shanghai/Shenzhen exchanges).\n"
            "- Consider A-share-specific rules: daily price limits (±10%/±20%/±30%), T+1 settlement, and PRC policy factors."
        ),
    },
    "hk": {
        "zh": (
            "- 本次分析对象为 **港股**（香港交易所上市股票）。\n"
            "- 港股无涨跌停限制，支持 T+0 交易，需关注港币汇率、南北向资金流及联交所特有规则。"
        ),
        "en": (
            "- This analysis covers a **Hong Kong stock** (listed on HKEX).\n"
            "- HK stocks have no daily price limits, allow T+0 trading. Consider HKD FX, Southbound/Northbound flows, and HKEX-specific rules."
        ),
    },
    "us": {
        "zh": (
            "- 本次分析对象为 **美股**（美国交易所上市股票）。\n"
            "- 美股无涨跌停限制（但有熔断机制），支持 T+0 交易和盘前盘后交易，需关注美元汇率、美联储政策及 SEC 监管动态。"
        ),
        "en": (
            "- This analysis covers a **US stock** (listed on NYSE/NASDAQ).\n"
            "- US stocks have no daily price limits (but have circuit breakers), allow T+0 and pre/after-market trading. Consider USD FX, Fed policy, and SEC regulations."
        ),
    },
    "jp": {
        "zh": (
            "- 本次分析对象为 **日股**（日本交易所上市股票，Yahoo Finance suffix 如 `.T`）。\n"
            "- 请按日本市场语境分析，关注日元汇率、日本央行政策、公司治理与行业周期；不要套用 A 股涨跌停、北向资金、龙虎榜、融资融券等 A 股专属概念。"
        ),
        "en": (
            "- This analysis covers a **Japan stock** (Yahoo Finance suffix such as `.T`).\n"
            "- Use Japan-market context: JPY FX, BOJ policy, corporate governance, and sector cycles; do not apply China A-share concepts such as daily price-limit boards, Northbound flows, Dragon Tiger lists, or margin-financing narratives."
        ),
    },
    "kr": {
        "zh": (
            "- 本次分析对象为 **韩股**（韩国交易所/KOSDAQ 上市股票，必须带 `.KS` / `.KQ` 后缀）。\n"
            "- 请按韩国市场语境分析，关注韩元汇率、韩国央行政策、半导体/互联网产业周期与韩国交易制度；不要套用 A 股涨跌停、北向资金、龙虎榜、融资融券等 A 股专属概念。"
        ),
        "en": (
            "- This analysis covers a **Korea stock** (KOSPI/KOSDAQ suffix `.KS` / `.KQ`).\n"
            "- Use Korea-market context: KRW FX, Bank of Korea policy, semiconductor/internet cycles, and local trading rules; do not apply China A-share concepts such as daily price-limit boards, Northbound flows, Dragon Tiger lists, or margin-financing narratives."
        ),
    },
    "tw": {
        "zh": (
            "- 本次分析对象为 **台股**（台湾证券交易所上市 `.TW`，或台湾柜买中心上柜 `.TWO`）。\n"
            "- 请按台湾市场语境分析，关注新台币（TWD）汇率、台湾央行政策、半导体/电子代工产业链、"
            "三大法人（外资／投信／自营商）买卖超、融资融券与当冲，以及 TWSE/TPEx ±10% 涨跌停制度；"
            "不要套用 A 股专属的北向资金、龙虎榜等概念（台股的法人结构与资金流口径与 A 股不同）。"
        ),
        "en": (
            "- This analysis covers a **Taiwan stock** (TWSE-listed `.TW`, or TPEx/OTC `.TWO`).\n"
            "- Use Taiwan-market context: TWD FX, Central Bank of the ROC policy, the semiconductor/"
            "electronics-foundry supply chain, the three institutional investor groups (foreign / "
            "investment-trust / dealer), margin trading and day trading, and the TWSE/TPEx ±10% daily "
            "price limit; do not apply China A-share-specific concepts such as Northbound flows or Dragon Tiger lists."
        ),
    },
}


def get_market_role(stock_code: Optional[str], lang: str = "zh") -> str:
    """Return market-specific role description for LLM prompt.

    Args:
        stock_code: The stock code being analyzed.
        lang: 'zh' or 'en'.

    Returns:
        Role string like 'A 股投资分析' or 'US stock investment analysis'.
    """
    market = detect_market(stock_code)
    lang_key = "en" if lang in ("en", "ko", "pt") else "zh"
    return _MARKET_ROLES.get(market, _MARKET_ROLES["cn"])[lang_key]


def get_market_guidelines(stock_code: Optional[str], lang: str = "zh") -> str:
    """Return market-specific analysis guidelines for LLM prompt.

    Args:
        stock_code: The stock code being analyzed.
        lang: 'zh' or 'en'.

    Returns:
        Multi-line string with market-specific guidelines.
    """
    market = detect_market(stock_code)
    lang_key = "en" if lang in ("en", "ko", "pt") else "zh"
    return _MARKET_GUIDELINES.get(market, _MARKET_GUIDELINES["cn"])[lang_key]
