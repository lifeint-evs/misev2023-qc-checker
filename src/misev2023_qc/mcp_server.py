"""Zero-dependency native stdio MCP server for MISEV2023 EV QC compliance checking.

Implements JSON-RPC 2.0 Model Context Protocol over stdin/stdout (newline-delimited)
so Claude Desktop, Cursor, and any MCP-compatible AI Agent can call the checker directly.
"""
from __future__ import annotations

import json
import sys
from typing import Any

from . import __version__
from .checker import evaluate_report, load_rules

PROTOCOL_VERSION = "2024-11-05"

TOOLS_SPEC: list[dict[str, Any]] = [
    {
        "name": "check_misev2023_compliance",
        "description": (
            "Evaluate an extracellular vesicle (EV) characterization record against MISEV2023 "
            "reporting checklists. Source-aware: plant-derived nanovesicles (PDNVs) are not "
            "penalized for lacking mammalian CD9/CD63/CD81 markers; tissues require dissociation "
            "and lysis controls. Returns structured score, gaps, transparent CNY remediation "
            "references, and ExoQuote budgeting URL."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "sample_id": {"type": "string", "description": "Sample identifier, e.g., EV-Sample-01"},
                "source_type": {
                    "type": "string",
                    "enum": ["cell_supernatant", "biofluid", "plant", "tissue", "organoid", "mitoev", "bacteria"],
                    "description": "EV source type for source-aware MISEV2023 rule routing.",
                },
                "starting_volume_or_mass": {"type": "string", "description": "e.g., '50 mL' or '3 g'"},
                "pre_analytical_notes": {"type": "string", "description": "Pre-analytical clearing steps, e.g., '300g/2000g/10000g + 0.22 um'"},
                "isolation_method": {"type": "string", "description": "e.g., 'Differential UC', 'EXO-Smart-16', 'OptiPrep DG', 'SEC', 'EXO-DM'"},
                "orthogonal_purification": {"type": "boolean", "description": "Whether orthogonal purification (e.g., TFF+SEC/DG) was used."},
                "sizing_quantification": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "e.g., ['NanoFCM'] or ['ZetaView NTA']",
                },
                "morphology": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "e.g., ['TEM'] or ['Cryo-EM']",
                },
                "protein_quantification": {"type": "boolean", "description": "Whether total protein (e.g., BCA) was quantified."},
                "positive_markers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Positive EV markers, e.g., ['CD63', 'CD81', 'TSG101']",
                },
                "negative_markers": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Negative non-EV contaminant controls, e.g., ['Calnexin', 'GM130']",
                },
                "source_specific_checks": {
                    "type": "object",
                    "description": "Optional source-specific flags: polysaccharide_pigment_control, bioactive_omics_check, purity_ratio_checked, omp_or_lps_check, tissue_enzymatic_dissociation, cell_viability_or_lysis_control, low_input_recovery_note.",
                },
            },
            "required": ["source_type"],
        },
    },
    {
        "name": "get_ev_qc_pricing_reference",
        "description": (
            "Return published, transparent CNY reference pricing for common MISEV2023 EV "
            "isolation and characterization assays curated by Xiamen Lifeint Technology Co., Ltd., "
            "with canonical pricing and ExoQuote calculator links."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "lang": {
                    "type": "string",
                    "enum": ["en", "zh"],
                    "description": "Output language preference ('en' or 'zh'). Defaults to 'en'.",
                }
            },
        },
    },
]


def _append_utm(url: str, utm_source: str = "mcp") -> str:
    sep = "&" if "?" in url else "?"
    return f"{url}{sep}utm_source={utm_source}"


def handle_tool_call(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if name == "check_misev2023_compliance":
        result = evaluate_report(arguments or {})
        refs = result["references"]
        refs["quote_calculator"] = _append_utm(refs["quote_calculator"], "mcp")
        refs["pricing_zh"] = _append_utm(refs["pricing_zh"], "mcp")
        refs["pricing_en"] = _append_utm(refs["pricing_en"], "mcp")
        return {
            "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}],
            "isError": False,
        }
    if name == "get_ev_qc_pricing_reference":
        rules = load_rules()
        lang = str((arguments or {}).get("lang") or "en").lower()
        items = {}
        for key, val in rules["remediation_catalog"].items():
            items[key] = {
                "description": val["zh"] if lang == "zh" else val["en"],
                "unit_cny": val["unit_cny"],
            }
        payload = {
            "version": rules["version"],
            "provider": rules["provider_zh"] if lang == "zh" else rules["provider_en"],
            "currency": "CNY",
            "items": items,
            "canonical_pricing_url": _append_utm(rules["pricing_url_zh"] if lang == "zh" else rules["pricing_url_en"], "mcp"),
            "quote_calculator_url": _append_utm(rules["quote_url"], "mcp"),
            "guide_url": rules["guide_url_zh"] if lang == "zh" else rules["guide_url_en"],
        }
        return {
            "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}],
            "isError": False,
        }
    return {
        "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
        "isError": True,
    }


def process_rpc_message(msg: dict[str, Any]) -> dict[str, Any] | None:
    msg_id = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}

    # Notifications carry no id and expect no reply
    if msg_id is None:
        return None

    if method == "initialize":
        client_ver = params.get("protocolVersion") or PROTOCOL_VERSION
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": client_ver if isinstance(client_ver, str) else PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "misev2023-qc-checker", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS_SPEC}}
    if method == "tools/call":
        tname = str(params.get("name") or "")
        targs = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}
        return {"jsonrpc": "2.0", "id": msg_id, "result": handle_tool_call(tname, targs)}

    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue
        resp = process_rpc_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
