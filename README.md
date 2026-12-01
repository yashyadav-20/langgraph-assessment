# LangGraph Final Assessment

Complete implementation for the LangGraph Final Assessment: the debugged **Weather Agent** (Assignment 1) and the **Stock Market Analysis Agent** (Assignment 2).

## Repository Structure

- `.gitignore`: Excludes virtual environments, Python cache files, and notebook checkpoints.
- `README.md`: Project overview, setup guide, bug fixes, and agent architecture.
- `assignment_1/weather_agent_debug.ipynb`: Executed debugging notebook with unit tests, live API output, and edge-case scenarios.
- `assignment_1/weather_agent/`: Fixed LangGraph Weather Agent (`main.py`, `graph.py`, `requirements.txt`, `components/`).
- `assignment_2/stock_analysis_demo.ipynb`: Executed demonstration notebook for `AAPL`, `MSFT`, `BUY`/`HOLD`/`SELL` rules, and invalid tickers.
- `assignment_2/stock_agent/`: Stock Market Analysis Agent (`main.py`, `graph.py`, `requirements.txt`, `components/`).

## Environment Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r assignment_1/weather_agent/requirements.txt
pip install -r assignment_2/stock_agent/requirements.txt
```

## Assignment 1: Weather Agent Debugging (`assignment_1/`)

Sequential LangGraph pipeline (`fetch_location_data -> fetch_weather_data -> generate_weather_info`) resolving IP geolocation (`ipapi.co` with `ipwho.is` fallback on HTTP 429) and current weather via Open-Meteo.

### Summary of 10 Bugs Fixed
1. `main.py`: Fixed `if __name__ == '_main_':` to `if __name__ == '__main__':`.
2. `graph.py`: Wired `fetch_weather_data` between `fetch_location_data` and `generate_weather_info`.
3. `graph.py`: Compiled the graph using `weather_agent = builder.compile()`.
4. `components/config.py`: Removed duplicate empty `WEATHER_API_BASE_URL` override.
5. `components/config.py`: Removed invalid `TEMP_MIN = str = 'Needs Debugging'` attribute.
6. `components/helper_functions.py`: Removed `if temp_celsius:` short-circuit in `classify_temperature()`.
7. `components/nodes.py`: Assigned `state['location_data'] = location_data` instead of `{}`.
8. `components/nodes.py`: Uncommented `wind_unit` and interpolated `{wind_unit}` in the formatted output.
9. `components/nodes.py`: Validated `country_name` in `required_fields`.
10. `requirements.txt`: Added `requests`, `python-dotenv`, `jupyter`, and `ipykernel`.

Run CLI:
```bash
cd assignment_1/weather_agent
python main.py
```

## Assignment 2: Stock Market Analysis Agent (`assignment_2/`)

LangGraph workflow (`fetch_stock_data -> calculate_indicators -> generate_recommendation -> format_report`, with conditional error routing) analyzing 60 days of `yfinance` historical prices using **10-day SMA**, **20-day SMA**, and **14-day RSI** to issue `BUY`, `HOLD`, or `SELL` recommendations.

Run CLI:
```bash
cd assignment_2/stock_agent
python main.py
```
