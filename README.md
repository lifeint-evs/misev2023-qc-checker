# misev2023-qc-checker

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776144.svg)](https://doi.org/10.5281/zenodo.25776144)

Open-source, zero-dependency Python CLI and Gradio MCP Space that evaluates extracellular vesicle (EV) characterization records against **MISEV2023** reporting dimensions—with source-aware logic for **plant-derived nanovesicles (PDNVs), tissue EVs, organoid EVs, and mitochondria-derived vesicles (MitoEVs)**—and provides transparent gap-remediation fee references linked to [ExoQuote](https://www.lifeint.cn/quote/).

- **Chinese Guide**: [README_zh.md](./README_zh.md)
- **Bilingual MISEV2023 Checklist**: https://www.lifeint.cn/guides/misev2023-ev-qc-checklist.html?locale=en-US
- **Canonical Pricing Source**: https://www.lifeint.cn/list_115.htm?locale=en-US
- **License**: MIT

## Key Features

- **No mammalian marker bias for plant EVs**: Recognizes that PDNVs should not be forced to prove human/mouse CD9/CD63/CD81 expression.
- **Tissue, organoid & MitoEV addenda**: Checks enzymatic dissociation/lysis controls for tissues and low-input recovery workflows for organoids/MitoEVs.
- **Transparent remediation estimates**: Automatically maps missing assays to published Lifeint unit prices (e.g., NanoFCM 200 CNY/sample, TEM 200 CNY/sample, WB 100 CNY/sample/marker with 6 free antibodies) and links to the instant quote calculator.
- **Gradio MCP ready**: `gradio_space/app.py` launches with `mcp_server=True` for direct Hugging Face Spaces / ModelScope Studio deployment and AI Agent calling.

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
