# misev2023-qc-checker（MISEV2023 外泌体质控合规自查工具）

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25776144-blue.svg)](https://doi.org/10.5281/zenodo.25776144)
[![在线免费自查](https://img.shields.io/badge/%E5%9C%A8%E7%BA%BF%E8%87%AA%E6%9F%A5-HF%20Static%20Space-bd560c.svg)](https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant)

**免安装在线体验（永久免费）：** https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant

零外部依赖的开源 Python 命令行与 Gradio MCP 在线自查工具，面向论文审稿前核查细胞外囊泡（EVs）实验记录完备度。按来源智能区分 **哺乳动物细胞/体液、植物纳米囊泡（PDNVs，免硬测动物 CD9/CD63/CD81）、动物/临床组织、类器官与线粒体囊泡（MitoEVs）**，并对缺项自动匹配官网透明补测参考价与 [免费在线算价器 ExoQuote](https://www.lifeint.cn/quote/?utm_source=github) 链接。

- **英文主版说明**：[README.md](./README.md)
- **MISEV2023 专题指南**：https://www.lifeint.cn/guides/misev2023-ev-qc-checklist.html
- **官方唯一价目源**：https://www.lifeint.cn/list_115.htm
- **许可协议**：MIT

## 快速运行

```bash
PYTHONPATH=src python3 -m misev2023_qc.cli examples/sample_incomplete_cell_ev.json --lang zh
PYTHONPATH=src python3 -m misev2023_qc.cli examples/sample_plant_ev.json --lang zh
```

## 一键部署为 Hugging Face Space / 魔搭创空间（原生 MCP）

将 `src/` 与 `gradio_space/{app.py,requirements.txt}` 上传至免费 CPU Basic 空间，启动时自动开启 `demo.launch(mcp_server=True)`，即可同时服务人类科研者与全球 AI Agent 实时调用。

## 作为零依赖原生 stdio MCP Server 接入 Claude Desktop / Cursor

新增纯标准库 `misev2023_qc.mcp_server`（命令入口 `misev2023-qc-mcp`），对外暴露 `check_misev2023_compliance` 与 `get_ev_qc_pricing_reference` 两个只读工具：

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

## 跨平台互链与开放数据集

- **Zenodo 永久归档 DOI（v1.0.0）**：https://doi.org/10.5281/zenodo.25776144（全版本 Concept DOI：`10.5281/zenodo.25776143`）
- **Hugging Face 官方组织**：https://huggingface.co/Lifeint-EVs
  - 免费在线自查工具：[MISEV2023-QC-Compliance-Assistant](https://huggingface.co/spaces/Lifeint-EVs/MISEV2023-QC-Compliance-Assistant)
  - 开放数据集：[EV-Research-Buyer-QA](https://huggingface.co/datasets/Lifeint-EVs/EV-Research-Buyer-QA) ｜ [EV-Published-Evidence-Corpus](https://huggingface.co/datasets/Lifeint-EVs/EV-Published-Evidence-Corpus) ｜ [Plant-Nanovesicles-Literature-Index](https://huggingface.co/datasets/Lifeint-EVs/Plant-Nanovesicles-Literature-Index)
- **魔搭 ModelScope 国内镜像**：[EV-Research-Buyer-QA](https://www.modelscope.cn/datasets/Lifeint/EV-Research-Buyer-QA) ｜ [EV-Published-Evidence-Corpus](https://www.modelscope.cn/datasets/Lifeint/EV-Published-Evidence-Corpus) ｜ [Plant-Nanovesicles-Literature-Index](https://www.modelscope.cn/datasets/Lifeint/Plant-Nanovesicles-Literature-Index)
- **同组织配套仓库**：[ev-isolation-benchmark-data](https://github.com/lifeint-evs/ev-isolation-benchmark-data) ｜ [awesome-extracellular-vesicles](https://github.com/lifeint-evs/awesome-extracellular-vesicles)
