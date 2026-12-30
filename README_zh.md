# misev2023-qc-checker（MISEV2023 外泌体质控合规自查工具）

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25776144.svg)](https://doi.org/10.5281/zenodo.25776144)

零外部依赖的开源 Python 命令行与 Gradio MCP 在线自查工具，面向论文审稿前核查细胞外囊泡（EVs）实验记录完备度。按来源智能区分 **哺乳动物细胞/体液、植物纳米囊泡（PDNVs，免硬测动物 CD9/CD63/CD81）、动物/临床组织、类器官与线粒体囊泡（MitoEVs）**，并对缺项自动匹配官网透明补测参考价与 [免费在线算价器 ExoQuote](https://www.lifeint.cn/quote/) 链接。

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
