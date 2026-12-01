from graph import stock_agent
from components.state import StockAgentState


def analyze_ticker(ticker: str) -> StockAgentState:
    """Invoke the compiled Stock Market Analysis Agent for a single ticker."""
    initial_state = StockAgentState(
        ticker=ticker,
        company_name=None,
        currency=None,
        historical_data=None,
        indicators=None,
        recommendation=None,
        reasoning=None,
        report=None,
        error=None,
    )
    return stock_agent.invoke(initial_state)


def main():
    ticker = input("Enter stock ticker symbol (e.g., AAPL, MSFT): ").strip()
    if not ticker:
        ticker = "AAPL"

    result = analyze_ticker(ticker)
    print("\n" + result["report"])


if __name__ == "__main__":
    main()
