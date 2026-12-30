"""Unit tests for the zero-dependency native stdio MCP server."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from misev2023_qc.mcp_server import process_rpc_message

SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")


class Misev2023McpServerTest(unittest.TestCase):
    def test_initialize_and_tools_list(self) -> None:
        init_resp = process_rpc_message({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {"protocolVersion": "2024-11-05"},
        })
        assert init_resp is not None
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "misev2023-qc-checker")
        self.assertEqual(init_resp["result"]["serverInfo"]["version"], "1.0.0")

        notif = process_rpc_message({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertIsNone(notif)

        list_resp = process_rpc_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert list_resp is not None
        names = [t["name"] for t in list_resp["result"]["tools"]]
        self.assertIn("check_misev2023_compliance", names)
        self.assertIn("get_ev_qc_pricing_reference", names)

    def test_tool_call_plant_and_pricing_with_utm(self) -> None:
        plant_resp = process_rpc_message({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "check_misev2023_compliance",
                "arguments": {
                    "sample_id": "PDNV-MCP-01",
                    "source_type": "plant",
                    "starting_volume_or_mass": "500 g fresh root",
                    "pre_analytical_notes": "Differential centrifugation + 0.22 um",
                    "isolation_method": "Sucrose cushion + OptiPrep DG",
                    "sizing_quantification": ["NanoFCM"],
                    "morphology": ["TEM"],
                    "protein_quantification": True,
                    "source_specific_checks": {"polysaccharide_pigment_control": True},
                },
            },
        })
        assert plant_resp is not None
        self.assertFalse(plant_resp["result"]["isError"])
        data = json.loads(plant_resp["result"]["content"][0]["text"])
        self.assertEqual(data["score"], 100)
        self.assertIn("utm_source=mcp", data["references"]["quote_calculator"])

        price_resp = process_rpc_message({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "get_ev_qc_pricing_reference", "arguments": {"lang": "en"}},
        })
        assert price_resp is not None
        pdata = json.loads(price_resp["result"]["content"][0]["text"])
        self.assertEqual(pdata["currency"], "CNY")
        self.assertIn("nanofcm", pdata["items"])
        self.assertIn("utm_source=mcp", pdata["quote_calculator_url"])

    def test_stdio_subprocess_roundtrip(self) -> None:
        payload = "\n".join([
            json.dumps({"jsonrpc": "2.0", "id": 10, "method": "ping"}),
            json.dumps({"jsonrpc": "2.0", "id": 11, "method": "unknown/method"}),
        ]) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "misev2023_qc.mcp_server"],
            input=payload,
            capture_output=True,
            text=True,
            env={"PYTHONPATH": SRC_DIR, "PATH": "/usr/bin:/bin:/usr/local/bin"},
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [json.loads(ln) for ln in proc.stdout.strip().splitlines()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["id"], 10)
        self.assertEqual(lines[0]["result"], {})
        self.assertEqual(lines[1]["error"]["code"], -32601)


if __name__ == "__main__":
    unittest.main()
