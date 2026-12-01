from langgraph.graph import StateGraph, START, END
from components.state import StockAgentState
from components.nodes import (
    fetch_stock_data,
    calculate_indicators,
    generate_recommendation,
    format_report,
)


def route_after_fetch(state: StockAgentState) -> str:
    """Skip indicator calculation if data fetching failed."""
    if state.get("error"):
        return "format_report"
    return "calculate_indicators"


builder = StateGraph(StockAgentState)

builder.add_node("fetch_stock_data", fetch_stock_data)
builder.add_node("calculate_indicators", calculate_indicators)
builder.add_node("generate_recommendation", generate_recommendation)
builder.add_node("format_report", format_report)

builder.add_edge(START, "fetch_stock_data")
builder.add_conditional_edges(
    "fetch_stock_data",
    route_after_fetch,
    {
        "calculate_indicators": "calculate_indicators",
        "format_report": "format_report",
    },
)
builder.add_edge("calculate_indicators", "generate_recommendation")
builder.add_edge("generate_recommendation", "format_report")
builder.add_edge("format_report", END)

stock_agent = builder.compile()
