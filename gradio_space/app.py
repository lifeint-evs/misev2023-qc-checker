"""Gradio Space / ModelScope Studio app with native MCP server (`mcp_server=True`).

Deploy directly to Hugging Face Spaces (CPU Basic, free) or ModelScope Studio.
Once deployed, both human researchers and AI Agents can run MISEV2023 checks
and follow canonical pricing links back to https://www.lifeint.cn/quote/.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import gradio as gr
from misev2023_qc.checker import evaluate_report, format_markdown


def run_misev2023_check(
    sample_id: str,
    source_type: str,
    starting_volume_or_mass: str,
    pre_analytical_notes: str,
    isolation_method: str,
    orthogonal_purification: bool,
    sizing_methods: list[str],
    morphology_methods: list[str],
    protein_quantification: bool,
    positive_markers_csv: str,
    negative_markers_csv: str,
    plant_pigment_control: bool,
    tissue_lysis_control: bool,
    low_input_note: bool,
    language: str,
) -> str:
    """Evaluate an extracellular vesicle experiment against MISEV2023 rules and return a compliance report with gap-remediation fee references."""
    payload = {
        "sample_id": sample_id.strip() or "EV-Sample-01",
        "source_type": source_type,
        "starting_volume_or_mass": starting_volume_or_mass.strip(),
        "pre_analytical_notes": pre_analytical_notes.strip(),
        "isolation_method": isolation_method.strip(),
        "orthogonal_purification": bool(orthogonal_purification),
        "sizing_quantification": sizing_methods or [],
        "morphology": morphology_methods or [],
        "protein_quantification": bool(protein_quantification),
        "positive_markers": [x.strip() for x in (positive_markers_csv or "").split(",") if x.strip()],
        "negative_markers": [x.strip() for x in (negative_markers_csv or "").split(",") if x.strip()],
        "source_specific_checks": {
            "polysaccharide_pigment_control": bool(plant_pigment_control),
            "tissue_enzymatic_dissociation": bool(tissue_lysis_control),
            "cell_viability_or_lysis_control": bool(tissue_lysis_control),
            "low_input_recovery_note": bool(low_input_note),
        },
    }
    res = evaluate_report(payload)
    return format_markdown(res, lang="en" if language == "English" else "zh")


with gr.Blocks(title="MISEV2023 EV QC Compliance Assistant · Lifeint") as demo:
    gr.Markdown(
        "# MISEV2023 外泌体（EVs）质控合规自查助手\n"
        "按来源智能区分动物/临床体液、植物囊泡（不生搬 CD9/CD63/CD81）、组织、类器官与线粒体囊泡；"
        "自动生成缺失项补测透明参考价与 [在线算价器 ExoQuote](https://www.lifeint.cn/quote/) 链接。"
    )
    with gr.Row():
        sample_id = gr.Textbox(label="样本编号 / Sample ID", value="EV-Sample-01")
        source_type = gr.Dropdown(
            label="EV 来源 / Source Type",
            choices=["cell_supernatant", "biofluid", "plant", "tissue", "organoid", "mitoev", "bacteria"],
            value="cell_supernatant",
        )
        language = gr.Radio(label="报告语言 / Language", choices=["中文", "English"], value="中文")
    with gr.Row():
        starting_vol = gr.Textbox(label="起始体积/质量", placeholder="例如：50 mL 上清 或 3 g 组织")
        pre_notes = gr.Textbox(label="前处理去碎片记录", placeholder="例如：300g/2000g/10000g 梯度离心 + 0.22μm 过滤")
        iso_method = gr.Textbox(label="分离纯化方法", placeholder="例如：EXO-Smart-16 / 碘克沙醇梯度 / SEC / EXO-DM")
    with gr.Row():
        sizing = gr.CheckboxGroup(label="粒径与浓度定量", choices=["NanoFCM", "ZetaView NTA", "NanoSight NS300", "TRPS"])
        morph = gr.CheckboxGroup(label="单颗粒形貌", choices=["TEM", "Cryo-EM"])
        orth = gr.Checkbox(label="已采用正交纯化（如 TFF+SEC / 梯度）")
        bca = gr.Checkbox(label="已做总蛋白定量（BCA）")
    with gr.Row():
        pos_m = gr.Textbox(label="阳性蛋白标志物（逗号分隔）", placeholder="CD9, CD63, TSG101, Syntenin-1")
        neg_m = gr.Textbox(label="阴性对照标志物（逗号分隔）", placeholder="Calnexin, GM130")
    with gr.Row():
        p_ctrl = gr.Checkbox(label="植物：多糖/色素去除或代谢组质控")
        t_ctrl = gr.Checkbox(label="组织：温和酶解与细胞裂解对照")
        l_ctrl = gr.Checkbox(label="类器官/MitoEV：微量高回收说明")
    btn = gr.Button("生成 MISEV2023 自查与补测参考报告", variant="primary")
    out_md = gr.Markdown()
    btn.click(
        fn=run_misev2023_check,
        inputs=[sample_id, source_type, starting_vol, pre_notes, iso_method, orth, sizing, morph, bca, pos_m, neg_m, p_ctrl, t_ctrl, l_ctrl, language],
        outputs=out_md,
    )

if __name__ == "__main__":
    demo.launch(mcp_server=True)
