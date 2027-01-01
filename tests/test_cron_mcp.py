"""Optional end-to-end stdio tests, without a scheduler or network."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest

import cron_core

SERVER = Path(cron_core.__file__).with_name("cron_mcp.py")


@unittest.skipUnless(importlib.util.find_spec("mcp"), "optional mcp package")
class ScheduleProtocol(unittest.IsolatedAsyncioTestCase):
    async def test_api(self):
        self.assertTrue(SERVER.exists())
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        cfg = StdioServerParameters(command=sys.executable, args=["-B", str(SERVER)])
        after = "2027-01-01T09:00:00"
        until = "2027-01-01T10:00:00"
        original, proposed = "*/15 * * * *", "0 */20 * * * *"
        async with stdio_client(cfg) as (rx, tx), ClientSession(rx, tx) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            self.assertEqual({t.name for t in tools}, {"cron_preview", "cron_compare"})
            for tool in tools:
                self.assertTrue(tool.annotations.readOnlyHint)
                self.assertFalse(tool.annotations.destructiveHint)
                self.assertFalse(tool.annotations.openWorldHint)
                self.assertFalse(tool.inputSchema["additionalProperties"])
            presets = json.loads((await client.read_resource("cron://presets")).contents[0].text)
            self.assertEqual(presets["weekdays"]["five"], "0 9 * * 1-5")
            self.assertEqual(presets["daily"]["six"], "0 0 9 * * *")

            async def call(tool, **kwargs):
                answer = await client.call_tool(tool, kwargs)
                self.assertFalse(answer.isError, answer.content)
                return answer.structuredContent

            for key, expression in presets.items():
                for mode in ("five", "six"):
                    result = await call("cron_preview", expression=expression[mode], after=after, count=2)
                    self.assertEqual(result["fields"], 5 if mode == "five" else 6)
                    self.assertEqual(len(result["runs"]), 2)
            leap = await call("cron_preview", expression="0 9 29 2 */7", after="2032-02-29T09:00")
            self.assertEqual(leap["runs"][-1], "2128-02-29T09:00:00")
            args = dict(original=original, proposed=proposed, after=after, until=until)
            delta = await call("cron_compare", **args, samples=1)
            self.assertEqual(delta["shared"]["samples"], [until])
            self.assertEqual(delta["added"]["count"], 2)
            self.assertEqual(len(delta["removed"]["samples"]), 1)
            for bad in [{"command": "irrelevant"}, {"samples": True}, {"samples": 21}, {"after": "now"},
                        {"after": after + "Z"}, {"after": after + "+01:00"}, {"until": after},
                        {"original": "1 * * * * NOT_A_FIELD"}, {"until": "2029-01-01T09:00"}]:
                answer = await client.call_tool("cron_compare", {**args, **bad})
                self.assertTrue(answer.isError)
                self.assertNotIn("NOT_A_FIELD", str(answer.content))
            result = await client.call_tool("cron_preview", {"expression": original})
            self.assertTrue(result.isError)
