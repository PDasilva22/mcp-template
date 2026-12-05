"""Simple FastMCP weather server with optional HTTP transport."""

from __future__ import annotations

import argparse
from textwrap import dedent
from typing import Any, Dict, List, Optional, Sequence

import httpx
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("weather")

NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "base-mcp/1.0 (+https://modelcontextprotocol.io)"


def _format_alert(feature: Dict[str, Any]) -> str:
    properties = feature.get("properties", {})
    headline = properties.get("headline") or "Untitled alert"
    area = properties.get("areaDesc") or "Unspecified area"
    description = properties.get("description") or "No description available."
    severity = properties.get("severity") or "unknown"
    return (
        f"{headline}\n"
        f"Severity: {severity}\n"
        f"Area: {area}\n"
        f"Details: {description.strip()}"
    )


async def _make_nws_request(url: str) -> Optional[Dict[str, Any]]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/geo+json"}
    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            return None


@mcp.tool()
async def get_alerts(state: str) -> str:
    """Return active weather alerts for the given US state."""

    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await _make_nws_request(url)
    if not data or "features" not in data:
        return "Unable to fetch alerts."

    if not data["features"]:
        return "No active alerts for this state."

    alerts = [_format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)


@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Return a forecast for the provided coordinates."""

    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await _make_nws_request(points_url)
    if not points_data:
        return "Unable to fetch forecast grid metadata."

    properties = points_data.get("properties") or {}
    forecast_url = properties.get("forecast")
    if not forecast_url:
        return "The NWS response did not include a forecast endpoint."

    forecast_data = await _make_nws_request(forecast_url)
    if not forecast_data:
        return "Unable to fetch the detailed forecast."

    periods: List[Dict[str, Any]] = (
        (forecast_data.get("properties") or {}).get("periods") or []
    )
    if not periods:
        return "Forecast data did not include any periods."

    snippets = []
    for period in periods[:5]:
        snippets.append(
            (
                f"{period.get('name', 'Period')}:\n"
                f"Temperature: {period.get('temperature', '?')} deg {period.get('temperatureUnit', '')}\n"
                f"Wind: {period.get('windSpeed', '?')} {period.get('windDirection', '')}\n"
                f"Forecast: {period.get('detailedForecast', 'No details provided.')}"
            )
        )

    return "\n---\n".join(snippets)


@mcp.resource("weather://welcome")
def welcome_resource() -> str:
    return dedent(
        """
        # Weather MCP Server

        Available capabilities:
        - `get_alerts(state)`: lists active National Weather Service alerts
        - `get_forecast(latitude, longitude)`: summarizes the next forecast periods
        - `weather://alerts/{state}`: exposes the same alert feed as a resource

        Combine these outputs to brief users, plan events, or validate weather-sensitive workflows.
        """
    ).strip()


@mcp.resource("weather://alerts/{state}")
async def alerts_resource(state: str) -> str:
    normalized = state.upper()
    alert_text = await get_alerts(normalized)
    return dedent(
        f"""
        # Alerts for {normalized}

        {alert_text}
        """
    ).strip()


@mcp.prompt()
def weather_brief_prompt(
    state: str,
    latitude: float,
    longitude: float,
    activity: str = "outdoor event",
    audience: str = "general public",
) -> str:
    normalized = state.upper()
    return dedent(
        f"""
        You are preparing a weather brief for the {audience} about an upcoming {activity} in {normalized}.
        1. Call `get_forecast` with latitude {latitude} and longitude {longitude} to capture the next periods.
        2. Review `weather://alerts/{normalized}` to see if any watches or warnings apply.
        3. Summarize actionable risks, temperature swings, and wind trends for the next 24 hours.
        4. Close with clear guidance on whether to proceed, adjust, or postpone the {activity}.

        Present the final brief as short markdown sections titled "Forecast", "Alerts", and "Recommendation".
        """
    ).strip()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="weather-mcp",
        description="Run the weather MCP server over STDIO or HTTP",
    )
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="Transport to use (default: stdio)",
    )
    parser.add_argument("--host", default="127.0.0.1", help="HTTP host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="HTTP port (default: 8000)")
    parser.add_argument("--path", default="/mcp", help="HTTP path (default: /mcp)")
    parser.add_argument(
        "--stateless",
        action="store_true",
        help="Enable stateless_http mode for streamable HTTP",
    )
    parser.add_argument(
        "--json-response",
        action="store_true",
        help="Return compact JSON responses when using HTTP",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = _build_parser().parse_args(None if argv is None else list(argv))

    if args.transport == "streamable-http":
        mcp.run(
            transport="streamable-http",
            host=args.host,
            port=args.port,
            streamable_http_path=args.path,
            stateless_http=args.stateless,
            json_response=args.json_response,
        )
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
