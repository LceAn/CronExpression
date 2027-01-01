"""Optional local stdio bridge. Evaluate expressions without scheduling jobs."""
from datetime import datetime
import json
import re
from typing import Annotated, Any

from cron_core import PRESETS, compare_runs, preview

try:
    from mcp.server.fastmcp import FastMCP
    from mcp.types import ToolAnnotations
    from pydantic import Field
except ModuleNotFoundError as exc:
    raise SystemExit("Install the optional SDK with python -m pip install -r requirements-mcp.txt") from exc


Expression = Annotated[str, Field(min_length=1, max_length=1024, description="Numeric five- or six-field cron")]
LocalTime = Annotated[str, Field(min_length=16, max_length=26, description="Local YYYY-MM-DDTHH:MM[:SS], no offset")]
Result = dict[str, Any]
READ = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=False, idempotentHint=True)


def local(text):
    if not re.fullmatch(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d(?:\.\d{1,6})?)?", text, re.ASCII):
        raise ValueError("Expected a local time")
    return datetime.fromisoformat(text)


class CalendarServer(FastMCP):
    async def list_tools(self):
        tools = await super().list_tools()
        for tool in tools:
            tool.inputSchema["additionalProperties"] = False
        return tools

    async def call_tool(self, name, arguments):
        fields = {tool.name: tool.inputSchema["properties"] for tool in await self.list_tools()}
        if name not in fields or set(arguments or {}) - fields[name].keys():
            raise ValueError("Unexpected tool or field. Check the advertised schema.")
        return await super().call_tool(name, arguments)


app = CalendarServer("cron_expression_mcp", instructions=(
    "Local wall-clock calculations only. Require explicit timestamps. No time-zone or DST conversion. "
    "For five fields the seconds value is zero. Day and weekday use OR if neither starts with a star, "
    "otherwise both must match. Counts cover (after, until]. No job or system state is changed."))


@app.tool(annotations=READ)
def cron_preview(expression: Expression, after: LocalTime,
                 count: Annotated[int, Field(ge=1, le=100, strict=True)] = 3) -> Result:
    """List runs strictly after a local reference time, field count and day matching rule."""
    try:
        return preview(expression, local(after), count)
    except ValueError as exc:
        raise ValueError("Check numeric cron fields, possible dates and the local reference time.") from exc


@app.tool(annotations=READ)
def cron_compare(original: Expression, proposed: Expression, after: LocalTime, until: LocalTime,
                 samples: Annotated[int, Field(ge=1, le=20, strict=True)] = 3) -> Result:
    """Count shared, added and removed trigger times over up to 366 days. Only samples are truncated."""
    try:
        return compare_runs(original, proposed, local(after), local(until), samples)
    except ValueError as exc:
        raise ValueError("Check both expressions and the positive local window of at most 366 days.") from exc


@app.resource("cron://presets", mime_type="application/json")
def presets() -> str:
    """Four examples in both supported formats, keyed by preset name."""
    return json.dumps({k: {"five": " ".join(v[1:]), "six": " ".join(v)} for k, v in PRESETS.items()})


if __name__ == "__main__":
    app.run(transport="stdio")
