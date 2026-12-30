"""Core MISEV2023 compliance evaluation engine (zero third-party dependencies)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

RULES_PATH = Path(__file__).resolve().parent / "data" / "misev2023_rules.json"


def load_rules() -> dict[str, Any]:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def _norm_set(values: Any) -> set[str]:
    if not values:
        return set()
    return {str(v).strip().upper() for v in values if str(v).strip()}


def evaluate_report(payload: dict[str, Any]) -> dict[str, Any]:
    rules = load_rules()
    cat = rules["remediation_catalog"]

    sample_id = str(payload.get("sample_id") or "EV-Sample-01").strip()
    source = str(payload.get("source_type") or "cell_supernatant").strip().lower()
    if source not in ("cell_supernatant", "biofluid", "plant", "tissue", "organoid", "mitoev", "bacteria"):
        source = "cell_supernatant"

    has_volume = bool(payload.get("starting_volume_or_mass"))
    has_pre = bool(payload.get("pre_analytical_notes"))
    isolation_method = str(payload.get("isolation_method") or "").strip()
    has_orthogonal = bool(payload.get("orthogonal_purification"))
    sizing_methods = _norm_set(payload.get("sizing_quantification"))
    morphology_methods = _norm_set(payload.get("morphology"))
    has_protein_quant = bool(payload.get("protein_quantification"))
    pos_markers = _norm_set(payload.get("positive_markers"))
    neg_markers = _norm_set(payload.get("negative_markers"))
    special = payload.get("source_specific_checks") if isinstance(payload.get("source_specific_checks"), dict) else {}

    checks: list[dict[str, Any]] = []
    gaps: list[dict[str, Any]] = []

    def add_check(key: str, title_zh: str, title_en: str, weight: int, passed: bool,
                  note_zh: str, note_en: str, rem_key: str | None = None, est_mult: int = 1) -> None:
        earned = weight if passed else 0
        checks.append({
            "key": key,
            "title_zh": title_zh,
            "title_en": title_en,
            "weight": weight,
            "earned": earned,
            "passed": passed,
            "note_zh": note_zh,
            "note_en": note_en,
        })
        if not passed:
            rem = cat.get(rem_key) if rem_key else None
            gaps.append({
                "key": key,
                "title_zh": title_zh,
                "title_en": title_en,
                "action_zh": note_zh,
                "action_en": note_en,
                "service_ref_zh": rem["zh"] if rem else "",
                "service_ref_en": rem["en"] if rem else "",
                "estimated_cny": (rem["unit_cny"] * est_mult) if rem else 0,
            })

    # 1. Source & Pre-analytical (15 pts)
    add_check(
        "source_pre_analytical",
        "样本来源、起始量与前处理记录",
        "Source, starting amount & pre-analytical reporting",
        15,
        has_volume and has_pre,
        "已完整记录起始体积/质量及去细胞碎片前处理" if (has_volume and has_pre) else "需补齐起始体积/重量与离心/过滤去除细胞碎片前处理步骤",
        "Starting amount and pre-analytical clearing recorded" if (has_volume and has_pre) else "Document starting volume/mass and debris-clearing pre-analytical steps",
        None,
    )

    # 2. Separation & Concentration (15 pts)
    add_check(
        "separation_reporting",
        "分离纯化工艺与参数说明",
        "Separation & concentration method reporting",
        15,
        bool(isolation_method),
        f"已明确记录分离法：{isolation_method}" if isolation_method else "需明确分离纯化方式、参数与回收体积",
        f"Isolation method specified: {isolation_method}" if isolation_method else "Specify EV isolation method, parameters, and final recovery volume",
        "exo_smart_16" if source in ("biofluid", "organoid", "mitoev") else "density_gradient",
    )

    # 3. Particle Quantification & Sizing (20 pts)
    has_sizing = len(sizing_methods) > 0
    add_check(
        "particle_sizing",
        "单颗粒粒径分布与浓度定量",
        "Particle size distribution & concentration quantification",
        20,
        has_sizing,
        f"已完成：{', '.join(sorted(sizing_methods))}" if has_sizing else "缺少粒径与颗粒浓度定量（推荐 NanoFCM 或 ZetaView NTA）",
        f"Reported: {', '.join(sorted(sizing_methods))}" if has_sizing else "Missing particle size & concentration assay (NanoFCM or NTA recommended)",
        "nanofcm",
    )

    # 4. Single-Particle Morphology (15 pts)
    has_morph = len(morphology_methods) > 0
    add_check(
        "morphology",
        "单颗粒形貌影像（TEM / Cryo-EM）",
        "Single-particle morphology (TEM / Cryo-EM)",
        15,
        has_morph,
        f"已完成：{', '.join(sorted(morphology_methods))}" if has_morph else "缺少 TEM 负染或 Cryo-EM 单颗粒双层膜形貌图",
        f"Reported: {', '.join(sorted(morphology_methods))}" if has_morph else "Missing negative-stain TEM or Cryo-EM single-particle micrograph",
        "tem",
    )

    # 5. Protein/Cargo Markers & Purity (20 pts) — source-aware!
    if source == "plant":
        # Crucial scientific rule: DO NOT force mammalian CD9/CD63/CD81 on plant nanovesicles!
        has_plant_char = bool(special.get("polysaccharide_pigment_control")) or bool(special.get("bioactive_omics_check"))
        add_check(
            "plant_purity_markers",
            "植物囊泡专属表征（免硬测动物 CD9/CD63/CD81）",
            "Plant-specific characterization (no mammalian CD9/CD63/CD81 requirement)",
            12,
            has_plant_char,
            "已记录植物色素/多糖去除质控或非靶代谢/蛋白组特征验证" if has_plant_char else "植物囊泡无需硬测动物四跨膜蛋白，建议补充多糖/色素去除质控与非靶代谢组或蛋白组验证",
            "Plant pigment/polysaccharide control or omics profile reported" if has_plant_char else "Do not force mammalian CD9/CD63/CD81; add polysaccharide/pigment removal QC and metabolomics/proteomics profiling",
            "plant_metabolomics",
        )
        add_check(
            "protein_or_purity_quant",
            "总蛋白定量与颗粒/蛋白纯度比值",
            "Total protein quantification & particle-to-protein purity",
            8,
            has_protein_quant or bool(special.get("purity_ratio_checked")),
            "已记录总蛋白定量或纯度评估" if (has_protein_quant or bool(special.get("purity_ratio_checked"))) else "建议补充 BCA 总蛋白定量或纯度检测以评估共分离杂质",
            "Total protein or purity ratio recorded" if (has_protein_quant or bool(special.get("purity_ratio_checked"))) else "Add BCA protein quantification or EV purity assay to evaluate co-isolated impurities",
            "bca",
        )
    elif source == "bacteria":
        has_bact_ctrl = bool(special.get("omp_or_lps_check")) or len(pos_markers) > 0
        add_check(
            "bacterial_markers",
            "细菌囊泡（BEV/OMV）特征标志物与纯度控制",
            "Bacterial EV / OMV marker & impurity verification",
            20,
            has_bact_ctrl and has_protein_quant,
            "已记录细菌囊泡标志物与蛋白定量" if (has_bact_ctrl and has_protein_quant) else "建议补充 OMV 特征蛋白/LPS 评估与 BCA 定量（可选 16S/mNGS 核查）",
            "Bacterial EV marker and protein quant reported" if (has_bact_ctrl and has_protein_quant) else "Add OMV marker/LPS verification and BCA protein quantification",
            "bca",
        )
    else:
        cat1_hits = pos_markers & set(rules["mammalian_cat1_markers"])
        cat2_hits = pos_markers & set(rules["mammalian_cat2_markers"])
        neg_hits = neg_markers & set(rules["mammalian_cat3_negative_markers"])
        add_check(
            "cat1_cat2_positive",
            "MISEV2023 阳性蛋白标志物（Cat 1 跨膜 + Cat 2 胞质）",
            "Positive protein markers (MISEV2023 Cat 1 + Cat 2)",
            12,
            bool(cat1_hits) and bool(cat2_hits),
            f"已覆盖 Cat 1 ({','.join(sorted(cat1_hits))}) 与 Cat 2 ({','.join(sorted(cat2_hits))})" if (cat1_hits and cat2_hits) else "缺少至少 1 个跨膜阳性（如 CD9/CD63/CD81）与 1 个胞质阳性（如 TSG101/ALIX/Syntenin-1）",
            f"Covered Cat 1 ({','.join(sorted(cat1_hits))}) and Cat 2 ({','.join(sorted(cat2_hits))})" if (cat1_hits and cat2_hits) else "Include at least one Cat 1 transmembrane (CD9/CD63/CD81) and one Cat 2 cytosolic marker (TSG101/ALIX/Syntenin-1)",
            "wb_marker",
            est_mult=2 if (not cat1_hits and not cat2_hits) else 1,
        )
        add_check(
            "cat3_negative_control",
            "MISEV2023 非 EV 阴性对照标志物（Cat 3）",
            "Negative non-EV contaminant marker (MISEV2023 Cat 3)",
            8,
            bool(neg_hits),
            f"已覆盖阴性对照：{', '.join(sorted(neg_hits))}" if neg_hits else "缺少非 EV 污染物阴性对照（如 Calnexin、GM130、ApoB 或 Albumin）",
            f"Negative control covered: {', '.join(sorted(neg_hits))}" if neg_hits else "Include at least one negative co-isolated marker (e.g., Calnexin, GM130, ApoB, or Albumin)",
            "wb_marker",
            est_mult=1,
        )

    # 6. Source-Specific & Orthogonal Addendum (15 pts)
    if source == "tissue":
        ok_sp = bool(special.get("tissue_enzymatic_dissociation")) and bool(special.get("cell_viability_or_lysis_control"))
        add_check(
            "tissue_addendum",
            "组织外泌体专属：酶解方案与细胞裂解污染对照",
            "Tissue EV addendum: enzymatic protocol & lysis contamination control",
            15,
            ok_sp,
            "已记录组织温和酶解与裂解控制方案" if ok_sp else "组织 EV 审稿高频追问：需记录酶解条件及避免组织碎裂释放胞内囊泡的质控对照",
            "Tissue enzymatic protocol and lysis control documented" if ok_sp else "Document gentle enzymatic dissociation and cell lysis controls for tissue EVs",
            "density_gradient",
        )
    elif source in ("organoid", "mitoev"):
        ok_sp = bool(special.get("low_input_recovery_note")) or has_orthogonal
        add_check(
            "micro_ev_addendum",
            "类器官 / 线粒体囊泡：微量高回收与正交纯化说明",
            "Organoid / MitoEV addendum: low-input recovery & orthogonal purification",
            15,
            ok_sp,
            "已说明微量回收工艺或正交纯化策略" if ok_sp else "低丰度样本建议记录微量高回收工艺（如 EXO-Smart-16 磁珠、EXODUS 或正交 SEC/梯度）",
            "Low-input recovery or orthogonal purification documented" if ok_sp else "Document high-recovery micro-volume workflow (e.g., EXO-Smart-16, EXODUS, or orthogonal SEC/DG)",
            "exodus" if source == "mitoev" else "exo_smart_16",
        )
    else:
        ok_sp = has_orthogonal or has_protein_quant
        add_check(
            "purity_orthogonal",
            "纯度定量 / 正交纯化增强证据",
            "Purity ratio or orthogonal purification evidence",
            15,
            ok_sp,
            "已具备蛋白定量或正交纯化增强记录" if ok_sp else "高分期刊建议补充颗粒/蛋白纯度比值（BCA 或纯度检测）或正交纯化步骤",
            "Protein quant or orthogonal purification recorded" if ok_sp else "Consider adding particle-to-protein purity check (BCA or purity assay) or orthogonal purification",
            "purity",
        )

    score = sum(c["earned"] for c in checks)
    total = sum(c["weight"] for c in checks)
    est_total_cny = sum(g["estimated_cny"] for g in gaps)
    if score >= 90:
        grade = "A"
    elif score >= 75:
        grade = "B"
    elif score >= 55:
        grade = "C"
    else:
        grade = "D"

    return {
        "sample_id": sample_id,
        "source_type": source,
        "score": score,
        "max_score": total,
        "grade": grade,
        "rules_version": rules["version"],
        "checks": checks,
        "gaps": gaps,
        "estimated_remediation_cny": est_total_cny,
        "references": {
            "guide_zh": rules["guide_url_zh"],
            "guide_en": rules["guide_url_en"],
            "pricing_zh": rules["pricing_url_zh"],
            "pricing_en": rules["pricing_url_en"],
            "quote_calculator": rules["quote_url"],
            "provider_zh": rules["provider_zh"],
            "provider_en": rules["provider_en"],
        },
    }


def format_markdown(result: dict[str, Any], lang: str = "zh") -> str:
    refs = result["references"]
    if lang == "en":
        lines = [
            f"# MISEV2023 Compliance Check Report: {result['sample_id']}",
            "",
            f"- **Source Type**: `{result['source_type']}`",
            f"- **Score**: **{result['score']} / {result['max_score']}** (Grade **{result['grade']}**)",
            f"- **Checklist Version**: `{result['rules_version']}`",
            "",
            "## Dimension Breakdown",
            "",
            "| Status | Check Item | Score | Notes |",
            "| :--- | :--- | ---: | :--- |",
        ]
        for c in result["checks"]:
            st = "PASS" if c["passed"] else "GAP"
            lines.append(f"| {st} | {c['title_en']} | {c['earned']}/{c['weight']} | {c['note_en']} |")
        if result["gaps"]:
            lines.extend(["", "## Missing Items & Transparent Remediation Reference (CNY)", ""])
            for g in result["gaps"]:
                ref = f" — Reference service: {g['service_ref_en']}" if g["service_ref_en"] else ""
                lines.append(f"- **{g['title_en']}**: {g['action_en']}{ref}")
            if result["estimated_remediation_cny"] > 0:
                lines.extend(["", f"**Estimated Single-Sample Remediation Subtotal**: **{result['estimated_remediation_cny']} CNY** (exact batch quote: {refs['quote_calculator']})"])
        lines.extend([
            "",
            "## References & Online Tools",
            f"- Bilingual MISEV2023 Guide: {refs['guide_en']}",
            f"- Canonical Transparent Pricing ({refs['provider_en']}): {refs['pricing_en']}",
            f"- Self-Service Quote Calculator (ExoQuote): {refs['quote_calculator']}",
        ])
        return "\n".join(lines) + "\n"

    lines = [
        f"# MISEV2023 质控合规自查报告：{result['sample_id']}",
        "",
        f"- **样本来源类型**：`{result['source_type']}`",
        f"- **合规得分**：**{result['score']} / {result['max_score']}**（评级 **{result['grade']}**）",
        f"- **规则版本**：`{result['rules_version']}`",
        "",
        "## 分项核查明细",
        "",
        "| 状态 | 核查项 | 得分 | 说明 |",
        "| :--- | :--- | ---: | :--- |",
    ]
    for c in result["checks"]:
        st = "通过" if c["passed"] else "缺项"
        lines.append(f"| {st} | {c['title_zh']} | {c['earned']}/{c['weight']} | {c['note_zh']} |")
    if result["gaps"]:
        lines.extend(["", "## 缺失项补测建议与官网透明参考价", ""])
        for g in result["gaps"]:
            ref = f" — 对应参考服务：{g['service_ref_zh']}" if g["service_ref_zh"] else ""
            lines.append(f"- **{g['title_zh']}**：{g['action_zh']}{ref}")
        if result["estimated_remediation_cny"] > 0:
            lines.extend(["", f"**单样补测参考小计**：约 **{result['estimated_remediation_cny']} 元/样**（多样本与组合精确算价：{refs['quote_calculator']}）"])
    lines.extend([
        "",
        "## 公开指南与自助报价入口",
        f"- MISEV2023 双语质控指南：{refs['guide_zh']}",
        f"- 官方现行透明价目表（{refs['provider_zh']}）：{refs['pricing_zh']}",
        f"- 免费在线智能报价器（ExoQuote）：{refs['quote_calculator']}",
    ])
    return "\n".join(lines) + "\n"
