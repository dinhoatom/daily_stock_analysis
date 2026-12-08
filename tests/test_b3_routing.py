# -*- coding: utf-8 -*-
"""Routing, calendar and language tests for Brazilian B3 (.SA) support."""
from datetime import date

import pytest

from data_provider.base import normalize_stock_code, _market_tag
from src.core.trading_calendar import get_market_for_stock, is_market_open
from src.market_context import detect_market, get_market_guidelines
from src.report_language import normalize_report_language, get_report_labels, SUPPORTED_REPORT_LANGUAGES
from src.services.market_symbol_utils import get_suffix_market


@pytest.mark.parametrize("code", ["PETR4.SA", "ITUB4.SA", "VALE3.SA", "BOVA11.SA", "AAPL34.SA", "petr4.sa"])
def test_b3_symbols_resolve_to_br(code):
    assert get_suffix_market(code) == "br"
    assert detect_market(code) == "br"
    assert get_market_for_stock(code) == "br"
    assert _market_tag(normalize_stock_code(code)) == "br"


@pytest.mark.parametrize("code", ["PETR.SA", "PETR4F.SA", "1234.SA", "PETR4.SAO"])
def test_invalid_b3_symbols_not_br(code):
    assert get_suffix_market(code) != "br"


def test_b3_calendar_holiday_and_session():
    assert is_market_open("br", date(2026, 11, 20)) is False  # Consciência Negra
    assert is_market_open("br", date(2026, 11, 30)) is True


def test_b3_guidelines_are_brazilian():
    text = get_market_guidelines("PETR4.SA", "en")
    assert "BRL" in text and "Selic" in text and "A-share price limits" in text


def test_portuguese_report_language():
    assert "pt" in SUPPORTED_REPORT_LANGUAGES
    assert normalize_report_language("pt-BR") == "pt"
    assert set(get_report_labels("pt")) == set(get_report_labels("en"))
