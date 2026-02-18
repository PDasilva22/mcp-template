"""FastMCP-based weather server example."""

from __future__ import annotations

from textwrap import dedent
from typing import Any, Dict, List, Optional

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")

NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "base-mcp/1.0 (+https://modelcontextprotocol.io)"


def format_alert(feature: Dict[str, Any]) -> str:
    """Format a National Weather Service alert into readable text."""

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


async def make_nws_request(url: str) -> Optional[Dict[str, Any]]:
    """Call the NWS API using the required headers."""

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
    data = await make_nws_request(url)
    if not data or "features" not in data:
        return "Unable to fetch alerts."

    if not data["features"]:
        return "No active alerts for this state."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)


@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Return a forecast for the provided coordinates."""

    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)
    if not points_data:
        return "Unable to fetch forecast grid metadata."

    properties = points_data.get("properties") or {}
    forecast_url = properties.get("forecast")
    if not forecast_url:
        return "The NWS response did not include a forecast endpoint."

    forecast_data = await make_nws_request(forecast_url)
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
    """Provide static documentation for the weather server."""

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
    """Expose alert data as a resource for templated retrieval."""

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
    """Prompt template that guides LLMs to assemble a structured weather brief."""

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


def main() -> None:
    """Run the MCP server over STDIO transport."""

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
