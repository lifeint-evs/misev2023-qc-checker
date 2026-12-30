# misev2023-qc-checker

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25776144-blue.svg)](https://doi.org/10.5281/zenodo.25776144)
[![Online Demo](https://img.shields.io/badge/Try%20Online-HF%20Static%20Space-bd560c.svg)](https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant)

**Try Online (Free, No Install):** https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant

Open-source, zero-dependency Python CLI and Gradio MCP Space that evaluates extracellular vesicle (EV) characterization records against **MISEV2023** reporting dimensions—with source-aware logic for **plant-derived nanovesicles (PDNVs), tissue EVs, organoid EVs, and mitochondria-derived vesicles (MitoEVs)**—and provides transparent gap-remediation fee references linked to [ExoQuote](https://www.lifeint.cn/quote/?utm_source=github).

- **Chinese Guide**: [README_zh.md](./README_zh.md)
- **Bilingual MISEV2023 Checklist**: https://www.lifeint.cn/guides/misev2023-ev-qc-checklist.html?locale=en-US
- **Canonical Pricing Source**: https://www.lifeint.cn/list_115.htm?locale=en-US
- **License**: MIT

## Key Features

- **No mammalian marker bias for plant EVs**: Recognizes that PDNVs should not be forced to prove human/mouse CD9/CD63/CD81 expression.
- **Tissue, organoid & MitoEV addenda**: Checks enzymatic dissociation/lysis controls for tissues and low-input recovery workflows for organoids/MitoEVs.
- **Transparent remediation estimates**: Automatically maps missing assays to published Lifeint unit prices (e.g., NanoFCM 200 CNY/sample, TEM 200 CNY/sample, WB 100 CNY/sample/marker with 6 free antibodies) and links to the instant quote calculator.
- **Gradio MCP ready**: `gradio_space/app.py` launches with `mcp_server=True` for direct Hugging Face Spaces / ModelScope Studio deployment and AI Agent calling.
- **Native stdio MCP server included**: Zero-dependency JSON-RPC 2.0 MCP server (`misev2023-qc-mcp`) exposes `check_misev2023_compliance` and `get_ev_qc_pricing_reference` directly to Claude Desktop, Cursor, and any MCP client.

## Quick Start

```bash
pip install -e .
misev2023-qc examples/sample_incomplete_cell_ev.json --lang en
misev2023-qc examples/sample_plant_ev.json --lang zh --format md
```

## Run Unit Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Use as a Native stdio MCP Server (Claude Desktop / Cursor)

```json
{
  "mcpServers": {
    "misev2023-qc-checker": {
      "command": "python3",
      "args": ["-m", "misev2023_qc.mcp_server"],
      "env": {
        "PYTHONPATH": "/path/to/misev2023-qc-checker/src"
      }
    }
  }
}
```

Once published to PyPI via the included Trusted Publishing workflow (`.github/workflows/publish-pypi.yml`), you can also run `misev2023-qc-mcp` after `pip install misev2023-qc-checker`.

## Cross-Platform Links & Open Datasets

- **Zenodo Permanent DOI (v1.0.0)**: https://doi.org/10.5281/zenodo.25776144 (Concept DOI: `10.5281/zenodo.25776143`)
- **Hugging Face Organization**: https://huggingface.co/Lifeint-EVs
  - Live Web Checker: [MISEV2023-QC-Compliance-Assistant](https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant)
  - Datasets: [EV-Research-Buyer-QA](https://huggingface.co/datasets/Lifeint-EVs/EV-Research-Buyer-QA) · [EV-Published-Evidence-Corpus](https://huggingface.co/datasets/Lifeint-EVs/EV-Published-Evidence-Corpus) · [Plant-Nanovesicles-Literature-Index](https://huggingface.co/datasets/Lifeint-EVs/Plant-Nanovesicles-Literature-Index)
- **ModelScope China Mirrors**: [EV-Research-Buyer-QA](https://www.modelscope.cn/datasets/Lifeint/EV-Research-Buyer-QA) · [EV-Published-Evidence-Corpus](https://www.modelscope.cn/datasets/Lifeint/EV-Published-Evidence-Corpus) · [Plant-Nanovesicles-Literature-Index](https://www.modelscope.cn/datasets/Lifeint/Plant-Nanovesicles-Literature-Index)
- **Companion GitHub Repos**: [ev-isolation-benchmark-data](https://github.com/lifeint-evs/ev-isolation-benchmark-data) · [awesome-extracellular-vesicles](https://github.com/lifeint-evs/awesome-extracellular-vesicles)
