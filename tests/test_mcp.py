"""MCP server tests. The unit part needs nothing; the stdio part runs only when the `mcp` extra is installed."""
import asyncio
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from clarent import mcp_server  # noqa: E402

try:
    import mcp  # noqa: F401
    from mcp.client.session import ClientSession
    from mcp.client.stdio import StdioServerParameters, stdio_client
    HAVE_MCP = True
except ImportError:
    HAVE_MCP = False


class RunMethod(unittest.TestCase):
    def test_runs_a_method_from_the_given_directory(self):
        r = mcp_server.run_method("ach", ["score", "methods/ach/examples/flaky-test.json"], cwd=str(ROOT))
        self.assertEqual(r["exit_code"], 0, r["stderr"])
        self.assertIn("# ACH:", r["stdout"])

    def test_refuses_bad_calls(self):
        self.assertEqual(mcp_server.run_method("nope", [])["exit_code"], 2)
        self.assertEqual(mcp_server.run_method("ach", "score x")["exit_code"], 2)
        self.assertEqual(mcp_server.run_method("ach", [], cwd=str(ROOT / "missing"))["exit_code"], 2)

    def test_lang_is_passed_through(self):
        r = mcp_server.run_method("ach", ["score", "methods/ach/examples/flaky-test.json"], cwd=str(ROOT), lang="es")
        self.assertIn("Conclusión", r["stdout"])

    def test_description_has_the_subcommands(self):
        m = next(m for m in mcp_server.registry.discover() if m.id == "spc")
        self.assertIn("chart", mcp_server.tool_description(m))

    def test_kt_is_a_tool_with_its_subcommands(self):
        m = next(m for m in mcp_server.registry.discover() if m.id == "kt")
        desc = mcp_server.tool_description(m)
        self.assertIn("analyze", desc)
        self.assertIn("to-ach", desc)


@unittest.skipUnless(HAVE_MCP, "the mcp extra is not installed")
class Stdio(unittest.TestCase):
    def test_lists_every_method_and_calls_one(self):
        async def go():
            env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
            params = StdioServerParameters(command=sys.executable, args=["-m", "clarent", "mcp"], env=env)
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as s:
                    await s.initialize()
                    names = {t.name for t in (await s.list_tools()).tools}
                    res = await s.call_tool("spc", {"args": ["falsealarm", "--series", "50"], "cwd": str(ROOT)})
                    return names, res
        names, res = asyncio.run(go())
        ids = {m.id.replace("-", "_") for m in mcp_server.registry.discover()}
        self.assertTrue(ids | {"list_methods"} <= names)
        text = res.structured_content if res.structured_content else json.loads(res.content[0].text)
        payload = text.get("result", text)
        self.assertEqual(payload["exit_code"], 0)
        self.assertIn("false-alarm rate", payload["stdout"])


if __name__ == "__main__":
    unittest.main()
