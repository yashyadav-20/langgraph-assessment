from typing import Any, Dict, List, Optional, TypedDict


class StockAgentState(TypedDict):
    """State schema for the LangGraph Stock Market Analysis Agent."""

    # Input
    ticker: str

    # Fetched market data
    company_name: Optional[str]
    currency: Optional[str]
    historical_data: Optional[List[Dict[str, Any]]]

    # Calculated indicators
    indicators: Optional[Dict[str, float]]

    # Decision & formatted output
    recommendation: Optional[str]
    reasoning: Optional[List[str]]
    report: Optional[str]
    error: Optional[str]
