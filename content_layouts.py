"""14 Reusable Pure-Native Academic Content Slide Layouts for OUC Kinetic V2.

All layouts strictly render inside the locked V2 content safe zone:
  x = 0.375 .. 12.958 in (width 12.583 in)
  y = 0.940 .. 6.980 in (height 6.040 in)

Every visual element (cards, flowcharts, optical schematics, engineering callout leader lines,
dimension spans, three-line/comparison/confusion/Gantt tables, and XY/column charts) is 100%
native editable PowerPoint content adhering strictly to the V2 4-color palette & Noto Sans SC / Arial font rules.
"""

from __future__ import annotations

from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from v2_components import (
    MUTED_BORDER,
    SAFE_B,
    SAFE_H,
    SAFE_L,
    SAFE_R,
    SAFE_T,
    SAFE_W,
    TEXT_BODY,
    TEXT_MUTED,
    TINT_COBALT_SOFT,
    TINT_CYAN_SOFT,
    TINT_YELLOW_SOFT,
    add_academic_table,
    add_badge,
    add_bracket_group,
    add_bullet_row,
    add_callout_leader,
    add_card,
    add_clustered_column_chart,
    add_confusion_matrix_table,
    add_dimension_span,
    add_flow_node,
    add_kpi_tile,
    add_line_connector,
    add_oval,
    add_polyline,
    add_rect,
    add_rich_paragraphs,
    add_section_kicker,
    add_takeaway_banner,
    add_text,
    add_xy_curve_chart,
)
from v2_config import (
    ABYSS_INK,
    COBALT_MID,
    DEEP_NAVY,
    GRID_ICE,
    ICE_CYAN,
    OCEAN_CYAN,
    OUC_COBALT,
    PAPER_BG,
    SIGNAL_YELLOW,
    SLATE_BLUE,
    SURFACE_WHITE,
)


# ---------------------------------------------------------------------------
# SLIDE 3 (TOC): 汇报目录与核心架构总览
# ---------------------------------------------------------------------------
def populate_toc_slide(slide) -> None:
    # Top mission framing strip
    add_takeaway_banner(
        slide, SAFE_L, SAFE_T, SAFE_W, 0.64,
        tag="汇报主线",
        body_runs=[
            ("围绕", 10.1, TEXT_BODY, False),
            ("「物理机理建模 -> 快照双通道测量 -> 跨模态联合分类 -> 跨海区实测验证」", 10.1, ABYSS_INK, True),
            ("主线，汇报海洋悬浮颗粒物光谱—偏振联合分类的研究设计、实验结果与后续规划。", 10.1, TEXT_BODY, False),
        ],
        dark=False, accent=OUC_COBALT,
    )

    # 5 architectural chapter columns
    chapters = [
        (
            "01", OUC_COBALT, "研究背景与目标", "BACKGROUND",
            ["海洋颗粒物多维光学观测瓶颈", "物理机理 vs 数据驱动对比", "多模态融合破局科学问题"],
            "P04 - P06",
        ),
        (
            "02", OCEAN_CYAN, "实验系统与数据", "SYSTEM & DATA",
            ["总体技术路线与三阶段框架", "快照式光谱—偏振双路光路", "多源样本库与五步预处理"],
            "P07 - P10",
        ),
        (
            "03", OUC_COBALT, "联合模型与机理", "METHODOLOGY",
            ["Stokes / Mueller 物理表征", "物理约束联合损失与参数表", "双分支交叉注意力与贝叶斯优化"],
            "P11 - P13",
        ),
        (
            "04", OCEAN_CYAN, "实验结果与泛化", "EXPERIMENTS",
            ["四类颗粒光谱与 DoLP 特征解耦", "消融性能大表与混淆矩阵", "黄渤海 / 东海 / 南海泛化验证"],
            "P14 - P17",
        ),
        (
            "05", SIGNAL_YELLOW, "创新点与计划", "INNOVATIONS",
            ["两大核心机理与迁移创新点", "下一阶段四项重点攻关任务", "研究进度甘特表与里程碑"],
            "P18 - P20",
        ),
    ]

    gap = 0.175
    cw = (SAFE_W - 4 * gap) / 5.0
    cy = 1.78
    ch = 3.92

    for idx, (code, accent, title_cn, title_en, items, pages) in enumerate(chapters):
        cx = SAFE_L + idx * (cw + gap)
        add_rect(slide, cx, cy, cw, ch, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
        add_rect(slide, cx, cy, cw, 0.065, fill=accent)

        # Giant architectural index number + page pill
        add_text(
            slide, cx + 0.14, cy + 0.14, 1.05, 0.56,
            text=code, size_pt=30.0, color=ABYSS_INK if accent == SIGNAL_YELLOW else accent,
            bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_badge(
            slide, cx + cw - 0.94, cy + 0.24, 0.80, 0.25, pages,
            fill=PAPER_BG, text_color=SLATE_BLUE, size_pt=8.2, line=GRID_ICE,
        )

        # Titles + chromatic hairline
        add_text(
            slide, cx + 0.14, cy + 0.74, cw - 0.28, 0.32,
            text=title_cn, size_pt=13.2, color=ABYSS_INK, bold=True,
            anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_text(
            slide, cx + 0.14, cy + 1.05, cw - 0.28, 0.22,
            text=title_en, size_pt=8.2, color=SLATE_BLUE, bold=True,
            char_space=50, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_rect(slide, cx + 0.14, cy + 1.33, cw - 0.28, 0.015, fill=GRID_ICE)
        add_rect(slide, cx + 0.14, cy + 1.33, 0.55, 0.025, fill=accent)

        # 3 concise topic rows
        iy = cy + 1.50
        for s_i, txt in enumerate(items, start=1):
            add_bullet_row(
                slide, cx + 0.06, iy, cw - 0.12, 0.62,
                marker=f"{s_i}", marker_fill=PAPER_BG, marker_txt_color=ABYSS_INK,
                runs=[(txt, 9.0, TEXT_BODY, False)],
            )
            iy += 0.68

        # Subtle bottom accent footer strip inside card
        add_rect(slide, cx, cy + ch - 0.24, cw, 0.24, fill=PAPER_BG)
        add_text(
            slide, cx + 0.14, cy + ch - 0.24, cw - 0.28, 0.24,
            text=f"SECTION {code}", size_pt=7.8, color=SLATE_BLUE, bold=True,
            char_space=60, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )

    # Bottom 4-metric overview ribbon
    by = 5.90
    bh = 1.04
    mgap = 0.18
    mw = (SAFE_W - 3 * mgap) / 4.0
    metrics = [
        ("400 - 750 nm", "高光谱连续波段覆盖", "128 通道 · 2.8 nm 谱分辨率", OUC_COBALT, True),
        ("4 x 4 Mueller", "全偏振快照矩阵表征", "0/45/90/135° 单帧同步解析", OCEAN_CYAN, False),
        ("19,250 组", "实验室 + 三海区样本库", "硅藻 / 甲藻 / 泥沙 / 微塑料", OUC_COBALT, False),
        ("96.4%", "联合分类总体准确率", "较单一光谱模态提升 +11.8%", SIGNAL_YELLOW, False),
    ]
    for i, (val, lbl, sub, acc, is_dk) in enumerate(metrics):
        add_kpi_tile(slide, SAFE_L + i * (mw + mgap), by, mw, bh, val, lbl, sub, accent=acc, dark=is_dk)


# ---------------------------------------------------------------------------
# SLIDE 5 (Layout A): 三栏对比 + 正负要点条 + 底部核心结论条
# ---------------------------------------------------------------------------
def populate_layout_3col_comparison(slide) -> None:
    # Framing statement bar
    add_rect(slide, SAFE_L, SAFE_T, SAFE_W, 0.56, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.85)
    add_rect(slide, SAFE_L, SAFE_T, 0.075, 0.56, fill=OUC_COBALT)
    add_rich_paragraphs(
        slide, SAFE_L + 0.18, SAFE_T + 0.04, SAFE_W - 0.30, 0.48,
        paragraphs=[[
            ("研究背景：", 10.6, ABYSS_INK, True),
            ("海洋悬浮颗粒物（浮游植物藻类、无机泥沙、有机碎屑与微塑料）直接主导水体固有光学特性与碳循环通量；现有单一维度观测手段各具局限，亟需多维光学联合分类。", 10.4, TEXT_BODY, False),
        ]],
        anchor=MSO_ANCHOR.MIDDLE, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    cols = [
        {
            "code": "01", "title": "传统水色遥感观测", "accent": SLATE_BLUE, "highlight": False,
            "summary": "利用多/高光谱反射率反演表层光学成分，适合大尺度宏观监测。",
            "pros": [
                ("广域长时序覆盖", "卫星产品体系成熟，可支撑区域与全球尺度长期监测。"),
                ("叶绿素谱峰敏感", "对含色素浮游植物的 443 / 675 nm 吸收特征响应显著。"),
            ],
            "cons": [
                ("探测深度与云雾受限", "光学有效穿透深度仅约 30 m，云遮挡导致时空缺测。"),
                ("同谱异物类间混叠", "泥沙、碎屑与透明微塑料光谱平坦，单凭光强难以区分。"),
            ],
            "spec": "观测维度：标量辐射强度 I(λ)  |  适用尺度：表层宏观",
        },
        {
            "code": "02", "title": "原位单维散射与流式仪", "accent": OCEAN_CYAN, "highlight": False,
            "summary": "依托船载浮标或水下光学探头获取垂向颗粒散射与荧光剖面。",
            "pros": [
                ("垂向高分辨剖面", "摆脱云层与太阳高度角限制，可捕捉次表层细微结构。"),
                ("单颗粒物理量直测", "流式成像与荧光探头可获取高信噪比局地真值参考。"),
            ],
            "cons": [
                ("空间稀疏与通量瓶颈", "受航次站位和采样通量约束，难以连续覆盖复杂海域。"),
                ("形态折射率信息缺失", "传统单角体散射难以解耦非球形颗粒与低折射率微塑料。"),
            ],
            "spec": "观测维度：单角散射 / 荧光  |  适用尺度：离散点位",
        },
        {
            "code": "03", "title": "光谱—偏振联合探测", "accent": OUC_COBALT, "highlight": True,
            "summary": "同步获取连续反射光谱与全偏振 Stokes 矢量，实现成分与形貌双重解耦。",
            "pros": [
                ("成分 + 形貌互补增益", "光谱锁定色素化学吸收，偏振精准敏感粒径、形状与折射率。"),
                ("透明/浑浊目标突破", "在 85°-105° 散射窗口下，微塑料与无机泥沙 DoLP 差异超 2 倍。"),
                ("快照同步实时采集", "单帧捕获双模态信息，兼顾原位高频流式监测与低运动伪影。"),
            ],
            "cons": [
                ("多维耦合建模挑战", "高维光谱—偏振特征存在复杂非线性耦合，跨水体泛化仍待攻关。"),
            ],
            "spec": "本文聚焦：400-750 nm × Stokes/Mueller 全偏振联合表征",
        },
    ]

    gap = 0.22
    cw = (SAFE_W - 2 * gap) / 3.0
    cy = 1.66
    ch = 4.24

    for idx, c in enumerate(cols):
        cx = SAFE_L + idx * (cw + gap)
        border_col = OUC_COBALT if c["highlight"] else MUTED_BORDER
        border_w = 1.5 if c["highlight"] else 1.0
        hdr_bg = TINT_COBALT_SOFT if c["highlight"] else PAPER_BG

        y_in = add_card(
            slide, cx, cy, cw, ch,
            fill=SURFACE_WHITE, border=border_col, border_pt=border_w,
            top_bar=c["accent"], top_bar_h=0.06,
            title=c["title"], badge=c["code"],
            badge_fill=ABYSS_INK if c["highlight"] else c["accent"],
            header_fill=hdr_bg, title_size=12.2,
        )
        if c["highlight"]:
            add_badge(
                slide, cx + cw - 0.86, cy + 0.135, 0.74, 0.24, "本文聚焦",
                fill=SIGNAL_YELLOW, text_color=ABYSS_INK, size_pt=8.2,
            )

        # Short description
        add_text(
            slide, cx + 0.12, y_in, cw - 0.24, 0.44,
            text=c["summary"], size_pt=9.1, color=SLATE_BLUE, bold=False,
            line_spacing=1.18, pad=(0.0, 0.0, 0.0, 0.0),
        )
        ry = y_in + 0.50

        # Pros
        for p_title, p_desc in c["pros"]:
            add_bullet_row(
                slide, cx + 0.12, ry, cw - 0.24, 0.64,
                marker="+", marker_fill=OUC_COBALT if c["highlight"] else OCEAN_CYAN,
                marker_txt_color=SURFACE_WHITE,
                runs=[(f"{p_title}：", 9.6, ABYSS_INK, True), (p_desc, 9.4, TEXT_BODY, False)],
                row_fill=TINT_CYAN_SOFT if c["highlight"] else None,
            )
            ry += 0.68

        # Cons / Challenge
        for n_title, n_desc in c["cons"]:
            is_ch = c["highlight"]
            add_bullet_row(
                slide, cx + 0.12, ry, cw - 0.24, 0.66,
                marker="!" if is_ch else "-",
                marker_fill=SIGNAL_YELLOW if is_ch else ABYSS_INK,
                marker_txt_color=ABYSS_INK if is_ch else SURFACE_WHITE,
                runs=[(f"{n_title}：", 9.6, ABYSS_INK, True), (n_desc, 9.4, TEXT_BODY, False)],
                row_fill=TINT_YELLOW_SOFT if is_ch else PAPER_BG,
            )
            ry += 0.70

        # Bottom spec strip (flush with outer card edges, zero white seam)
        add_rect(slide, cx, cy + ch - 0.34, cw, 0.34,
                 fill=ABYSS_INK if c["highlight"] else PAPER_BG,
                 line=border_col if c["highlight"] else None, line_pt=0.75)
        add_text(
            slide, cx + 0.12, cy + ch - 0.34, cw - 0.24, 0.33,
            text=c["spec"], size_pt=8.4,
            color=ICE_CYAN if c["highlight"] else SLATE_BLUE,
            bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )

    # Bottom Core Takeaway Banner
    add_takeaway_banner(
        slide, SAFE_L, 6.08, SAFE_W, 0.88,
        tag="核心结论",
        body_runs=[
            ("单一光学维度难以兼顾「生物色素吸收」与「微结构形貌/折射率」识别；", 10.6, PAPER_BG, False),
            ("构建快照式光谱—偏振双模态协同分类体系", 10.8, SIGNAL_YELLOW, True),
            ("，是破解复杂近海多类型悬浮颗粒物（尤其是微塑料与泥沙）类间混叠的关键突破口。", 10.6, SURFACE_WHITE, False),
        ],
        dark=True, accent=SIGNAL_YELLOW,
    )


# ---------------------------------------------------------------------------
# SLIDE 6 (Layout B): 双栏机理对比 + 箭头汇聚融合架构框图
# ---------------------------------------------------------------------------
def populate_layout_dual_mechanism_bridge(slide) -> None:
    card_w = 5.92
    gap_mid = SAFE_W - 2 * card_w  # 0.743 in
    left_x = SAFE_L
    right_x = SAFE_L + card_w + gap_mid
    top_y = SAFE_T
    card_h = 3.58

    # Left Card: Physical Mechanism Models
    y1 = add_card(
        slide, left_x, top_y, card_w, card_h,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OUC_COBALT, top_bar_h=0.06,
        title="光学物理机理建模路径", badge="PATH A", badge_fill=OUC_COBALT, header_fill=PAPER_BG,
    )
    # 3 model tag blocks
    pills_a = [("Mie 球形散射理论", "均质球体解析解"), ("T-matrix 非球形模型", "椭球/扁平藻类建模"), ("矢量辐射传输 VRT", "多散射 Mueller 仿真")]
    pw = (card_w - 0.44) / 3.0
    for i, (pt, ps) in enumerate(pills_a):
        px = left_x + 0.14 + i * (pw + 0.08)
        add_flow_node(slide, px, y1, pw, 0.62, pt, ps, fill=TINT_COBALT_SOFT, border=OUC_COBALT,
                      title_pt=9.2, sub_pt=8.0, border_pt=0.9)
    ry = y1 + 0.74
    add_bullet_row(
        slide, left_x + 0.14, ry, card_w - 0.28, 0.56, "+", OUC_COBALT, SURFACE_WHITE,
        [("强物理可解释性：", 9.4, ABYSS_INK, True), ("严格遵循麦克斯韦方程与能量守恒，在跨海区稀疏数据下保持稳定外推。", 9.0, TEXT_BODY, False)],
    )
    add_bullet_row(
        slide, left_x + 0.14, ry + 0.62, card_w - 0.28, 0.58, "-", ABYSS_INK, SURFACE_WHITE,
        [("假设严苛且计算病态：", 9.4, ABYSS_INK, True), ("自然颗粒形态高度异质，多参数非线性反演易陷局部极小且难实时化。", 9.0, TEXT_BODY, False)],
        row_fill=PAPER_BG,
    )
    add_bullet_row(
        slide, left_x + 0.14, ry + 1.26, card_w - 0.28, 0.56, "-", ABYSS_INK, SURFACE_WHITE,
        [("参数率定门槛高：", 9.4, ABYSS_INK, True), ("对复折射率虚部与粒径分布先验高度敏感，近岸浑浊水体直接套用误差高。", 9.0, TEXT_BODY, False)],
    )
    add_text(
        slide, left_x + 0.14, top_y + card_h - 0.30, card_w - 0.28, 0.24,
        text="代表文献：Chami et al. (2015) Opt. Express  |  Koestner et al. (2020) Appl. Opt.",
        size_pt=8.2, color=TEXT_MUTED, italic=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Right Card: Data-Driven Deep Learning Models
    y2 = add_card(
        slide, right_x, top_y, card_w, card_h,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OCEAN_CYAN, top_bar_h=0.06,
        title="数据驱动机器学习路径", badge="PATH B", badge_fill=OCEAN_CYAN, header_fill=PAPER_BG,
    )
    pills_b = [("1D-Spectral CNN", "端到端光谱特征提取"), ("Polar-ResNet", "多通道偏振空间编码"), ("Multimodal ViT", "跨模态全局自注意力")]
    for i, (pt, ps) in enumerate(pills_b):
        px = right_x + 0.14 + i * (pw + 0.08)
        add_flow_node(slide, px, y2, pw, 0.62, pt, ps, fill=TINT_CYAN_SOFT, border=OCEAN_CYAN,
                      title_pt=9.2, sub_pt=8.0, border_pt=0.9)
    ry = y2 + 0.74
    add_bullet_row(
        slide, right_x + 0.14, ry, card_w - 0.28, 0.56, "+", OCEAN_CYAN, SURFACE_WHITE,
        [("高维非线性表征强：", 9.4, ABYSS_INK, True), ("无需预设几何假设，端到端挖掘光谱与偏振特征并达毫秒级推理。", 9.0, TEXT_BODY, False)],
    )
    add_bullet_row(
        slide, right_x + 0.14, ry + 0.62, card_w - 0.28, 0.58, "-", ABYSS_INK, SURFACE_WHITE,
        [("缺乏物理机理约束：", 9.4, ABYSS_INK, True), ("纯黑盒映射易违背 Mueller 物理约束，对噪声与仪器漂移鲁棒性弱。", 9.0, TEXT_BODY, False)],
        row_fill=PAPER_BG,
    )
    add_bullet_row(
        slide, right_x + 0.14, ry + 1.26, card_w - 0.28, 0.56, "-", ABYSS_INK, SURFACE_WHITE,
        [("跨水体泛化易退化：", 9.4, ABYSS_INK, True), ("实验室样本训练模型迁移至高浊度近岸水体时，准确率常下降 10%-18%。", 9.0, TEXT_BODY, False)],
    )
    add_text(
        slide, right_x + 0.14, top_y + card_h - 0.30, card_w - 0.28, 0.24,
        text="代表文献：Li et al. (2023) Remote Sens. Environ.  |  Wang et al. (2025) IEEE TGRS",
        size_pt=8.2, color=TEXT_MUTED, italic=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Center VS divider motif
    mid_x = SAFE_L + card_w + gap_mid / 2.0
    add_line_connector(slide, mid_x, top_y + 0.45, mid_x, top_y + card_h - 0.30, color=GRID_ICE, width_pt=1.2, dash="dash")
    add_badge(slide, mid_x - 0.24, top_y + 1.56, 0.48, 0.44, "VS", fill=ABYSS_INK, text_color=SIGNAL_YELLOW, size_pt=11.0)

    # Converging connector arrows from both paths into the bottom bridge box (aligned dead-center with badges y=4.74)
    bridge_y = 5.02
    left_mid = left_x + card_w / 2.0
    right_mid = right_x + card_w / 2.0
    add_polyline(
        slide, [(left_mid, top_y + card_h), (left_mid, 4.74), (mid_x - 0.18, 4.74), (mid_x - 0.18, bridge_y)],
        color=OUC_COBALT, width_pt=1.8, tail_type="triangle", tail_sz="med",
    )
    add_polyline(
        slide, [(right_mid, top_y + card_h), (right_mid, 4.74), (mid_x + 0.18, 4.74), (mid_x + 0.18, bridge_y)],
        color=OCEAN_CYAN, width_pt=1.8, tail_type="triangle", tail_sz="med",
    )
    add_badge(slide, left_mid + 0.30, 4.62, 1.50, 0.24, "物理先验与正则约束", fill=TINT_COBALT_SOFT, text_color=OUC_COBALT, size_pt=8.4, line=OUC_COBALT)
    add_badge(slide, right_mid - 1.80, 4.62, 1.50, 0.24, "高维跨模态特征学习", fill=TINT_CYAN_SOFT, text_color=ABYSS_INK, size_pt=8.4, line=OCEAN_CYAN)

    # Bottom Fusion Paradigm Box
    bh = SAFE_B - bridge_y  # 1.96 in
    add_rect(slide, SAFE_L, bridge_y, SAFE_W, bh, fill=PAPER_BG, line=ABYSS_INK, line_pt=1.35)
    add_rect(slide, SAFE_L, bridge_y, SAFE_W, 0.42, fill=ABYSS_INK)
    add_rect(slide, SAFE_L, bridge_y, 0.085, 0.42, fill=SIGNAL_YELLOW)
    add_text(
        slide, SAFE_L + 0.20, bridge_y + 0.04, SAFE_W - 0.40, 0.34,
        text="本文破局思路：物理机理约束 + 光谱—偏振双驱动协同分类框架（Physics-Guided Multimodal Fusion）",
        size_pt=11.6, color=SURFACE_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # 4 connected architecture stages inside bottom bridge box
    steps = [
        ("STEP 1", "光谱—偏振同步感知", "400-750 nm + 4 态快照 Stokes", OUC_COBALT),
        ("STEP 2", "物理特征解耦嵌入", "DoLP / AoP / 归一化 Mueller 项", OCEAN_CYAN),
        ("STEP 3", "交叉注意力动态融合", "嵌入物理一致性正则损失 L_phys", OUC_COBALT),
        ("STEP 4", "跨水体鲁棒泛化", "黄渤海 / 东海 / 南海稳定迁移", SIGNAL_YELLOW),
    ]
    sw = 2.72
    sgap = (SAFE_W - 0.44 - 4 * sw) / 3.0
    sy = bridge_y + 0.58
    sh = 1.18
    for i, (sc, st, sd, acc) in enumerate(steps):
        sx = SAFE_L + 0.22 + i * (sw + sgap)
        add_flow_node(
            slide, sx, sy, sw, sh, title=st, subtitle=sd, step_code=sc,
            fill=SURFACE_WHITE, border=MUTED_BORDER, accent_top=acc,
            title_pt=10.4, sub_pt=8.6, border_pt=1.0,
        )
        if i < 3:
            add_line_connector(
                slide, sx + sw + 0.04, sy + sh / 2.0, sx + sw + sgap - 0.04, sy + sh / 2.0,
                color=OUC_COBALT, width_pt=1.8, tail_type="triangle", tail_sz="med",
            )


# ---------------------------------------------------------------------------
# SLIDE 8 (Layout C): 左侧研究目标 + 右侧三阶段技术路线图（虚线分组+反馈闭环）
# ---------------------------------------------------------------------------
def populate_layout_roadmap_pipeline(slide) -> None:
    # Left panel: Scientific Objectives
    lw = 3.45
    y_in = add_card(
        slide, SAFE_L, SAFE_T, lw, SAFE_H,
        fill=PAPER_BG, border=MUTED_BORDER, top_bar=ABYSS_INK, top_bar_h=0.065,
        title="研究目标与核心路径", badge="GOAL", badge_fill=ABYSS_INK, header_fill=SURFACE_WHITE,
        title_size=12.0,
    )
    add_text(
        slide, SAFE_L + 0.14, y_in, lw - 0.26, 1.04,
        text="面向复杂近海悬浮颗粒物精准分类需求，打破单一光学维度局限，融合快照偏振—光谱传感与物理约束深度学习，实现四类颗粒的高精度跨水体实时分类。",
        size_pt=9.1, color=TEXT_BODY, line_spacing=1.22, pad=(0.0, 0.0, 0.0, 0.0),
    )

    goals = [
        ("01", OUC_COBALT, "多维同步获取与定标", "搭建双通道快照系统，建成涵盖实验室标准与近海实测的 1.9 万组多维颗粒数据集。"),
        ("02", OCEAN_CYAN, "机理约束联合建模", "将 Mueller 物理约束嵌入双分支交叉注意力网络，并结合贝叶斯方法全局寻优。"),
        ("03", SIGNAL_YELLOW, "跨海区泛化评估验证", "在黄渤海、东海与南海多浊度工况下完成精度验证，目标总体准确率 ≥95%。"),
    ]
    gy = y_in + 1.18
    for code, acc, gt, gd in goals:
        add_rect(slide, SAFE_L + 0.14, gy, lw - 0.28, 1.30, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=0.9)
        add_rect(slide, SAFE_L + 0.14, gy, 0.065, 1.30, fill=acc)
        add_badge(
            slide, SAFE_L + 0.28, gy + 0.12, 0.36, 0.24, code,
            fill=ABYSS_INK, text_color=SIGNAL_YELLOW if acc == SIGNAL_YELLOW else SURFACE_WHITE, size_pt=8.8,
        )
        add_text(
            slide, SAFE_L + 0.72, gy + 0.11, lw - 0.92, 0.26,
            text=gt, size_pt=10.4, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_text(
            slide, SAFE_L + 0.28, gy + 0.42, lw - 0.42, 0.80,
            text=gd, size_pt=8.7, color=TEXT_BODY, line_spacing=1.18, pad=(0.0, 0.0, 0.0, 0.0),
        )
        gy += 1.44

    # Right panel: Technical Roadmap Diagram
    rx = SAFE_L + lw + 0.22
    rw = SAFE_R - rx  # 8.913 in
    add_rect(slide, rx, SAFE_T, rw, SAFE_H, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
    y_diag = add_section_kicker(slide, rx + 0.18, SAFE_T + 0.10, rw - 0.36, "TECHNICAL ROADMAP", "总体研究技术路线图", OUC_COBALT)

    stages = [
        (
            "STAGE 01", "多维光学数据采集与标准化构建", OUC_COBALT, TINT_COBALT_SOFT,
            [
                ("双通道快照采集", "400-750 nm 光谱\n+ DoFP 偏振阵列"),
                ("系统辐射与偏振定标", "白板归一 / 空水基线\nMueller 残差 <0.012"),
                ("多源标注颗粒库", "4 大类 19,250 样本\n实验室 + 近海实测"),
            ],
        ),
        (
            "STAGE 02", "光谱—偏振机理约束模型与协同优化", OCEAN_CYAN, TINT_CYAN_SOFT,
            [
                ("物理先验特征提取", "色素吸收峰 + DoLP\n+ 归一化 Mueller 项"),
                ("双分支交叉注意力", "1D-ResNet + Polar-MLP\n+ 物理正则项 L_phys"),
                ("贝叶斯超参闭环优化", "高斯过程代理建模\nEI 函数 50 轮寻优"),
            ],
        ),
        (
            "STAGE 03", "多维度精度验证与跨海区泛化评估", ABYSS_INK, PAPER_BG,
            [
                ("消融与鲁棒性测试", "单模态 vs 融合对比\n噪声 / 浊度扰动评估"),
                ("三海区交叉验证", "黄渤海 / 东海 / 南海\nLOOCV 留一航次测试"),
                ("原位实时监测评估", "12.4 ms 单帧推理\n流式细胞仪真值比对"),
            ],
        ),
    ]

    box_l = rx + 0.20
    box_w = rw - 0.88  # leave 0.68 in on right for crisp vertical feedback loop!
    stage_h = 1.52
    stage_gap = 0.24

    stage_centers_y = []
    for s_idx, (scode, stitle, acc, tint, nodes) in enumerate(stages):
        sy = y_diag + 0.20 + s_idx * (stage_h + stage_gap)
        stage_centers_y.append(sy + stage_h / 2.0)

        # Dashed outer stage group box
        add_rect(slide, box_l, sy, box_w, stage_h, fill=tint, line=acc, line_pt=1.2, dash="dash")
        add_badge(slide, box_l + 0.12, sy - 0.11, 0.84, 0.22, scode, fill=acc, text_color=SURFACE_WHITE, size_pt=8.0)
        add_text(
            slide, box_l + 1.04, sy + 0.02, box_w - 1.20, 0.26,
            text=stitle, size_pt=10.2, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )

        # 3 nodes horizontally connected
        nw = 2.30
        ngap = (box_w - 0.32 - 3 * nw) / 2.0
        ny = sy + 0.34
        nh = 1.08
        for n_i, (nt, nd) in enumerate(nodes):
            nx = box_l + 0.16 + n_i * (nw + ngap)
            add_flow_node(
                slide, nx, ny, nw, nh, title=nt, subtitle=nd,
                fill=SURFACE_WHITE, border=acc, accent_top=acc,
                title_pt=9.8, sub_pt=8.3, border_pt=1.0,
            )
            if n_i < 2:
                add_line_connector(
                    slide, nx + nw + 0.03, ny + nh / 2.0, nx + nw + ngap - 0.03, ny + nh / 2.0,
                    color=acc, width_pt=1.6, tail_type="triangle", tail_sz="sm",
                )

        # Vertical stage-to-stage connector arrow
        if s_idx < 2:
            mid_bx = box_l + box_w / 2.0
            add_line_connector(
                slide, mid_bx, sy + stage_h + 0.02, mid_bx, sy + stage_h + stage_gap - 0.02,
                color=ABYSS_INK, width_pt=1.8, tail_type="triangle", tail_sz="med",
            )

    # Right-side feedback loop polyline from Stage 3 back up to Stage 2
    fb_x = box_l + box_w + 0.34
    add_polyline(
        slide,
        [
            (box_l + box_w, stage_centers_y[2]),
            (fb_x, stage_centers_y[2]),
            (fb_x, stage_centers_y[1]),
            (box_l + box_w + 0.02, stage_centers_y[1]),
        ],
        color=SIGNAL_YELLOW, width_pt=2.0, dash="dash", tail_type="triangle", tail_sz="med",
    )
    add_rect(slide, fb_x - 0.18, (stage_centers_y[1] + stage_centers_y[2]) / 2.0 - 0.65, 0.36, 1.30,
             fill=ABYSS_INK, line=SIGNAL_YELLOW, line_pt=1.0)
    add_text(
        slide, fb_x - 0.16, (stage_centers_y[1] + stage_centers_y[2]) / 2.0 - 0.62, 0.32, 1.24,
        text="误差\n反馈\n闭环\n调优", size_pt=8.4, color=SIGNAL_YELLOW, bold=True,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.08, pad=(0.0, 0.0, 0.0, 0.0),
    )


# ---------------------------------------------------------------------------
# SLIDE 9 (Layout D): 光学实验装置原理图 + 6 组工程引出标示线 + 硬件规格三线表
# ---------------------------------------------------------------------------
def populate_layout_optical_schematic_callouts(slide) -> None:
    # Left Optical Bench Canvas
    bench_w = 8.95
    add_rect(slide, SAFE_L, SAFE_T, bench_w, SAFE_H, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
    add_section_kicker(
        slide, SAFE_L + 0.18, SAFE_T + 0.10, bench_w - 0.36,
        "DUAL-CHANNEL SNAPSHOT OPTICAL SCHEMATIC", "快照式光谱—偏振双通道测量光路与工程标示线", OUC_COBALT,
    )

    # Subtle optical bench rail background zone
    add_rect(slide, SAFE_L + 0.22, 1.50, bench_w - 0.44, 4.98, fill="#FAFBFD", line=GRID_ICE, line_pt=0.8)

    # Central horizontal optical axis (y = 3.76 in)
    ay = 3.76
    add_line_connector(slide, SAFE_L + 0.40, ay, SAFE_L + bench_w - 0.40, ay, color=GRID_ICE, width_pt=0.9, dash="dashDot")

    # Component 1: Broadband Light Source
    c1_l, c1_w, c1_h = 0.80, 1.08, 0.72
    add_flow_node(
        slide, c1_l, ay - c1_h / 2.0, c1_w, c1_h,
        title="宽谱光源", subtitle="400-750 nm",
        fill=ABYSS_INK, border=ABYSS_INK, accent_top=SIGNAL_YELLOW,
        title_color=SURFACE_WHITE, sub_color=ICE_CYAN, title_pt=9.6, sub_pt=7.8,
    )

    # Beam 1 -> 2
    add_line_connector(slide, c1_l + c1_w, ay, 2.38, ay, color=SIGNAL_YELLOW, width_pt=2.2, tail_type="stealth", tail_sz="sm")

    # Component 2: Polarization State Generator (PSG)
    c2_l, c2_w, c2_h = 2.40, 0.96, 0.78
    add_flow_node(
        slide, c2_l, ay - c2_h / 2.0, c2_w, c2_h,
        title="起偏准直", subtitle="PSG 调制",
        fill=TINT_COBALT_SOFT, border=OUC_COBALT, accent_top=OUC_COBALT,
        title_pt=9.4, sub_pt=7.8,
    )

    # Beam 2 -> 3
    add_line_connector(slide, c2_l + c2_w, ay, 3.92, ay, color=OUC_COBALT, width_pt=2.2, tail_type="stealth", tail_sz="sm")

    # Component 3: Laminar Flow Sample Cell (with micro particle dots!)
    c3_l, c3_w, c3_h = 3.94, 1.32, 1.06
    add_rect(slide, c3_l, ay - c3_h / 2.0, c3_w, c3_h, fill=TINT_CYAN_SOFT, line=OCEAN_CYAN, line_pt=1.6)
    add_text(
        slide, c3_l + 0.04, ay - c3_h / 2.0 + 0.05, c3_w - 0.08, 0.26,
        text="悬浮颗粒样品池", size_pt=9.0, color=ABYSS_INK, bold=True, align=PP_ALIGN.CENTER, pad=(0.0, 0.0, 0.0, 0.0),
    )
    for dx, dy, dc in ((0.30, 0.05, OUC_COBALT), (0.62, -0.06, ABYSS_INK), (0.94, 0.08, SIGNAL_YELLOW), (0.48, 0.24, OCEAN_CYAN), (0.82, 0.22, OUC_COBALT)):
        add_oval(slide, c3_l + dx, ay + dy, 0.085, fill=dc, line=None)
    # Laminar vertical flow indicator arrow through sample cell
    add_line_connector(slide, c3_l + c3_w / 2.0, ay + c3_h / 2.0 + 0.34, c3_l + c3_w / 2.0, ay + c3_h / 2.0 + 0.04,
                       color=SLATE_BLUE, width_pt=1.3, tail_type="triangle", tail_sz="sm")
    add_text(slide, c3_l - 0.08, ay + c3_h / 2.0 + 0.34, c3_w + 0.16, 0.22,
             text="恒流进样泵入", size_pt=8.0, color=SLATE_BLUE, bold=True, align=PP_ALIGN.CENTER)

    # Beam 3 -> 4 (Scattered light)
    add_line_connector(slide, c3_l + c3_w, ay, 5.84, ay, color=OCEAN_CYAN, width_pt=2.3, tail_type="stealth", tail_sz="sm")

    # Component 4: Non-Polarizing Beam Splitter (NPBS 50:50)
    c4_l, c4_s = 5.86, 0.78
    add_rect(slide, c4_l, ay - c4_s / 2.0, c4_s, c4_s, fill=SURFACE_WHITE, line=ABYSS_INK, line_pt=1.5)
    add_line_connector(slide, c4_l + 0.05, ay + c4_s / 2.0 - 0.05, c4_l + c4_s - 0.05, ay - c4_s / 2.0 + 0.05,
                       color=OCEAN_CYAN, width_pt=1.5, dash="dash")
    add_rect(slide, c4_l + (c4_s - 0.52) / 2.0, ay - 0.11, 0.52, 0.22, fill=SURFACE_WHITE, line=None)
    add_text(slide, c4_l, ay - 0.14, c4_s, 0.28, text="NPBS", size_pt=8.4, color=ABYSS_INK, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0))

    # Transmitted Path -> Component 5: Hyperspectral Spectrometer
    add_line_connector(slide, c4_l + c4_s, ay, 7.36, ay, color=OUC_COBALT, width_pt=2.2, tail_type="triangle", tail_sz="med")
    c5_l, c5_w, c5_h = 7.38, 1.52, 0.78
    add_flow_node(
        slide, c5_l, ay - c5_h / 2.0, c5_w, c5_h,
        title="高光谱通道", subtitle="128 波段 · 2.8 nm",
        fill=SURFACE_WHITE, border=OUC_COBALT, accent_top=OUC_COBALT,
        title_pt=9.6, sub_pt=8.0, border_pt=1.4,
    )

    # Reflected Path (Down) -> Component 6: Snapshot DoFP Polarimetric Camera
    c4_cx = c4_l + c4_s / 2.0
    add_line_connector(slide, c4_cx, ay + c4_s / 2.0, c4_cx, 4.98, color=OCEAN_CYAN, width_pt=2.2, tail_type="triangle", tail_sz="med")
    c6_w, c6_h = 1.66, 0.78
    add_flow_node(
        slide, c4_cx - c6_w / 2.0, 5.00, c6_w, c6_h,
        title="快照偏振阵列", subtitle="DoFP 0/45/90/135°",
        fill=SURFACE_WHITE, border=OCEAN_CYAN, accent_top=OCEAN_CYAN,
        title_pt=9.6, sub_pt=8.0, border_pt=1.4,
    )

    # Synchronous Trigger Dashed Line linking Spectrometer & Polar Camera
    add_polyline(
        slide, [(c5_l + c5_w / 2.0, ay + c5_h / 2.0), (c5_l + c5_w / 2.0, 5.39), (c4_cx + c6_w / 2.0 + 0.04, 5.39)],
        color=SIGNAL_YELLOW, width_pt=1.6, dash="dash", head_type="oval", tail_type="triangle", head_sz="sm", tail_sz="sm",
    )
    add_badge(slide, 7.20, 5.52, 1.72, 0.24, "FPGA 硬件同步触发 (<10 μs)", fill=ABYSS_INK, text_color=SIGNAL_YELLOW, size_pt=7.8)

    # 5 Precision Engineering Callout Leader Lines (标示线) — zero crossing, single-line crisp shelves!
    add_callout_leader(
        slide, anchor_pt=(1.34, ay - c1_h / 2.0), elbow_pt=(1.50, 2.06), shelf_end_x=3.60,
        title="01 稳定卤钨/LED 混合光源", subtitle="光强漂移 <0.3%/h · 恒流稳压",
        color=OUC_COBALT, dot_color=SIGNAL_YELLOW, title_size=8.8, sub_size=7.6,
    )
    add_callout_leader(
        slide, anchor_pt=(2.88, ay - c2_h / 2.0), elbow_pt=(2.96, 2.72), shelf_end_x=4.60,
        title="02 偏振态发生器 (PSG)", subtitle="消光比 >1000:1 · 四态调制",
        color=OUC_COBALT, title_size=8.8, sub_size=7.4,
    )
    add_callout_leader(
        slide, anchor_pt=(4.60, ay - c3_h / 2.0), elbow_pt=(4.95, 2.06), shelf_end_x=7.28,
        title="03 光学级石英微流控样品池", subtitle="30°-150° 多角度散射窗口 · 防壁面反射",
        color=OCEAN_CYAN, title_size=8.8, sub_size=7.6,
    )
    add_callout_leader(
        slide, anchor_pt=(6.25, ay - c4_s / 2.0), elbow_pt=(6.78, 2.78), shelf_end_x=8.98,
        title="04 消偏振分光棱镜 (50:50)", subtitle="宽波段退偏率 <1.2% · 双路无畸变分光",
        color=ABYSS_INK, title_size=8.8, sub_size=7.6,
    )
    add_callout_leader(
        slide, anchor_pt=(2.88, ay + c2_h / 2.0), elbow_pt=(2.60, 5.26), shelf_end_x=0.66,
        title="05 暗室杂散光抑制腔", subtitle="全黑遮光封装 · 本底噪声降 28 dB",
        color=SLATE_BLUE, dash="dash", label_above=True, title_size=8.8, sub_size=7.4,
    )

    # Bottom CAD Dimension Span Bar across the full optical bench
    add_dimension_span(
        slide, 0.80, 8.90, 6.26,
        label="光学系统总基准光程 L = 420 mm（全模块紧凑集成 · 适配船载与水下舱体）",
        color=OUC_COBALT, label_above=True,
    )

    # Right Hardware Specification Column
    rx = SAFE_L + bench_w + 0.22
    rw = SAFE_R - rx  # 3.413 in
    add_section_kicker(slide, rx, SAFE_T, rw, "HARDWARE SPECS", "核心硬件指标参数", OCEAN_CYAN)

    add_academic_table(
        slide, rx, SAFE_T + 0.44,
        col_widths=[1.38, rw - 1.38],
        headers=["系统参数", "设计指标"],
        rows=[
            ["光谱响应范围", "400 - 750 nm"],
            ["光谱通道 / 分辨", "128 波段 / 2.8 nm"],
            ["偏振解析机制", "四向微偏振片快照"],
            ["散射角覆盖", "30° - 150° (步进 5°)"],
            ["单帧同步耗时", "12.4 ms (≤30 Hz)"],
            ["检出粒径范围", "2.0 - 100.0 μm"],
            ["辐射定标误差", "< 1.5% (全波段)"],
            ["Mueller 残差", "< 0.012 (空水标定)"],
        ],
        row_h=0.38, header_h=0.38, style="three_line",
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT],
        highlight_rows=[4, 7], font_size=9.2, header_size=9.5,
    )

    # Bottom Calibration Summary Card on Right (clean 0.30 in separation below table)
    cy_cal = 5.10
    add_card(
        slide, rx, cy_cal, rw, SAFE_B - cy_cal,
        fill=ABYSS_INK, border=ABYSS_INK, top_bar=SIGNAL_YELLOW, top_bar_h=0.055,
    )
    add_text(
        slide, rx + 0.15, cy_cal + 0.14, rw - 0.30, 0.28,
        text="双路协同校准优势", size_pt=11.0, color=SIGNAL_YELLOW, bold=True, pad=(0.0, 0.0, 0.0, 0.0),
    )
    add_rich_paragraphs(
        slide, rx + 0.15, cy_cal + 0.46, rw - 0.30, 1.38,
        paragraphs=[
            [("1. 零机械旋转延迟：", 9.3, SURFACE_WHITE, True), ("分焦平面快照方案彻底避免分时旋转偏振片导致的流动颗粒错帧。", 9.0, PAPER_BG, False)],
            [("2. 硬件级时空对齐：", 9.3, ICE_CYAN, True), ("单一主轴分光确保光谱与偏振探测视野重合度 >99.2%。", 9.0, PAPER_BG, False)],
        ],
        line_spacing=1.20, space_after_pt=5.0, pad=(0.0, 0.0, 0.0, 0.0),
    )


# ---------------------------------------------------------------------------
# SLIDE 10 (Layout E): 五步预处理流水线 + 双栏数据源档案卡 + 质控误差三线表
# ---------------------------------------------------------------------------
def populate_layout_data_pipeline_sources(slide) -> None:
    # Top 5-Step Horizontal Pipeline Band
    add_rect(slide, SAFE_L, SAFE_T, SAFE_W, 1.82, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.95)
    y_p = add_section_kicker(
        slide, SAFE_L + 0.16, SAFE_T + 0.08, SAFE_W - 0.32,
        "STANDARDIZED PREPROCESSING PIPELINE", "多维光谱—偏振数据五步标准化预处理流水线", OUC_COBALT,
    )

    pipe_steps = [
        ("01", "辐射与暗电流定标", "白板参考 + 暗帧扣除\n消除光源谱响应漂移", OUC_COBALT),
        ("02", "Mueller 矩阵校准", "空水基线与标准微球\n求解系统仪器矩阵", OCEAN_CYAN),
        ("03", "气泡与异常值剔除", "3-sigma 离群检出\n剔除微气泡污染帧", OUC_COBALT),
        ("04", "多维波段与角度对齐", "统一 128 维光谱谱线\n+ 16 维偏振特征矢量", OCEAN_CYAN),
        ("05", "分层归一与数据集切分", "Z-score 特征标准化\n按 7:1.5:1.5 严格分层", SIGNAL_YELLOW),
    ]
    nw = 2.18
    ngap = (SAFE_W - 0.36 - 5 * nw) / 4.0
    ny = y_p + 0.04
    nh = 1.18
    for i, (code, title, desc, acc) in enumerate(pipe_steps):
        nx = SAFE_L + 0.18 + i * (nw + ngap)
        add_flow_node(
            slide, nx, ny, nw, nh, title=title, subtitle=desc, step_code=code,
            fill=SURFACE_WHITE, border=MUTED_BORDER, accent_top=acc,
            title_pt=9.6, sub_pt=8.1, border_pt=0.95,
        )
        if i < 4:
            add_line_connector(
                slide, nx + nw + 0.03, ny + nh / 2.0, nx + nw + ngap - 0.03, ny + nh / 2.0,
                color=OUC_COBALT, width_pt=1.65, tail_type="triangle", tail_sz="sm",
            )

    # Bottom Dual-Column Zone
    bot_y = 2.94
    bot_h = SAFE_B - bot_y  # 4.04 in
    left_w = 6.18
    right_x = SAFE_L + left_w + 0.24
    right_w = SAFE_R - right_x  # 6.163 in

    # Left: Two Source Archive Cards stacked
    src_h = (bot_h - 0.18) / 2.0
    sources = [
        (
            "01", OUC_COBALT, "实验室标准单颗粒与纯培养样本库", "LABORATORY BENCHMARK",
            [
                ("颗粒类别：", "硅藻（三角褐指藻）、甲藻（东海原甲藻）、标准石英泥沙、PE / PS / PP 微塑料微球。"),
                ("采集规格：", "粒径 2 - 100 μm 精确筛分；覆盖 30° - 150° 多散射角，共获取 12,400 组高纯度真值样本。"),
                ("核心作用：", "建立高信噪比物理基准谱库，率定 Mueller 物理先验约束与基础分类边界。"),
            ],
        ),
        (
            "02", OCEAN_CYAN, "近海多航次原位采样自然混合水体库", "IN-SITU MARINE SAMPLES",
            [
                ("采样海域：", "黄渤海、东海近岸与南海北部共 3 航次 48 站位，覆盖寡营养至高浊度复杂水体。"),
                ("真值标定：", "同步采用流式细胞仪、激光粒度仪与显微拉曼完成人工复核，入库 6,850 组有效实测样本。"),
                ("核心作用：", "评估自然水体悬浮颗粒混合干扰下的模型鲁棒性及跨海域零样本迁移能力。"),
            ],
        ),
    ]

    for idx, (code, acc, title, sub_en, lines) in enumerate(sources):
        sy = bot_y + idx * (src_h + 0.18)
        add_rect(slide, SAFE_L, sy, left_w, src_h, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
        # Left architectural dark-navy vertical index strip (mirroring senior sister's clean vertical badge)
        add_rect(slide, SAFE_L, sy, 0.54, src_h, fill=ABYSS_INK)
        add_rect(slide, SAFE_L + 0.54, sy, 0.06, src_h, fill=acc)
        add_text(
            slide, SAFE_L, sy + 0.16, 0.54, 0.44, text=code, size_pt=17.0,
            color=SURFACE_WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        )
        add_text(
            slide, SAFE_L + 0.04, sy + 0.66, 0.46, src_h - 0.78,
            text="标准\n谱库" if idx == 0 else "原位\n水样",
            size_pt=9.5, color=ICE_CYAN if idx == 0 else SIGNAL_YELLOW, bold=True,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15,
        )

        # Header & 3 structured description lines
        tx = SAFE_L + 0.74
        tw = left_w - 0.88
        add_rich_paragraphs(
            slide, tx, sy + 0.10, tw, 0.34,
            paragraphs=[[(title, 11.4, ABYSS_INK, True), (f"   // {sub_en}", 8.0, SLATE_BLUE, True)]],
            anchor=MSO_ANCHOR.MIDDLE, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_rect(slide, tx, sy + 0.46, tw, 0.012, fill=GRID_ICE)

        add_rich_paragraphs(
            slide, tx, sy + 0.52, tw, src_h - 0.58,
            paragraphs=[[(k, 9.4, ABYSS_INK, True), (v, 9.3, TEXT_BODY, False)] for k, v in lines],
            line_spacing=1.18, space_after_pt=4.0, pad=(0.0, 0.0, 0.02, 0.0),
        )

    # Right: Academic Three-Line Quality Control Table + Coverage Summary
    y_rt = add_section_kicker(slide, right_x, bot_y, right_w, "DATASET QUALITY SUMMARY", "多源样本质量控制与定标误差统计", OCEAN_CYAN)
    add_academic_table(
        slide, right_x, y_rt + 0.04,
        col_widths=[1.48, 1.05, 1.05, 1.29, 1.293],
        headers=["颗粒子集", "有效样本", "质控保留率", "光谱 RMSD", "偏振残差"],
        rows=[
            ["硅藻 (Diatom)", "4,320", "96.8%", "0.014", "0.009"],
            ["甲藻 (Dinofl.)", "3,980", "95.4%", "0.016", "0.010"],
            ["无机泥沙 (Sed.)", "4,610", "97.2%", "0.011", "0.008"],
            ["微塑料 (MPs)", "3,890", "94.9%", "0.018", "0.011"],
            ["近海混合实测", "2,450", "91.6%", "0.023", "0.012"],
            ["全库汇总 / 均值", "19,250", "95.5%", "0.016", "0.010"],
        ],
        row_h=0.35, header_h=0.38, style="three_line",
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_rows=[5], font_size=9.4, header_size=9.6,
    )

    # Bottom visual quality summary box under table (clean 0.27 in separation!)
    qy = 6.14
    add_rect(slide, right_x, qy, right_w, SAFE_B - qy, fill=TINT_COBALT_SOFT, line=OUC_COBALT, line_pt=0.95)
    add_rect(slide, right_x, qy, 0.075, SAFE_B - qy, fill=OUC_COBALT)
    add_rich_paragraphs(
        slide, right_x + 0.18, qy + 0.06, right_w - 0.28, SAFE_B - qy - 0.12,
        paragraphs=[
            [("质控与样本均衡说明：", 9.6, ABYSS_INK, True), ("四类核心颗粒有效样本均超 3,800 组，最大类间比 <1.19；全波段光谱定标 RMSD ≤0.023，偏振残差 ≤0.012，满足联合建模信噪比要求。", 9.1, TEXT_BODY, False)],
        ],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.18, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )


# ---------------------------------------------------------------------------
# SLIDE 12 (Layout F): 数学公式推导 + 彩标引出注解 + 10 行学术三线参数表
# ---------------------------------------------------------------------------
def populate_layout_formula_params_table(slide) -> None:
    left_w = 6.32
    right_x = SAFE_L + left_w + 0.24
    right_w = SAFE_R - right_x  # 6.023 in

    # Left Column: Physical Equations & Annotated Callouts
    y_l = add_section_kicker(slide, SAFE_L, SAFE_T, left_w, "PHYSICAL & MATHEMATICAL MODEL", "光谱—偏振物理表征方程与约束损失", OUC_COBALT)

    # Equation Block 1: Stokes & DoLP/AoP
    f1_y, f1_h = y_l + 0.04, 1.38
    add_rect(slide, SAFE_L, f1_y, left_w, f1_h, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
    add_rect(slide, SAFE_L, f1_y, 0.065, f1_h, fill=OUC_COBALT)
    add_badge(slide, SAFE_L + 0.16, f1_y + 0.10, 0.42, 0.22, "EQ.1", fill=OUC_COBALT, size_pt=8.0)
    add_text(slide, SAFE_L + 0.66, f1_y + 0.09, left_w - 0.80, 0.24,
             text="快照四通道 Stokes 矢量与偏振特征解析", size_pt=10.4, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, SAFE_L + 0.16, f1_y + 0.40, left_w - 0.32, 0.86, fill=PAPER_BG, line=GRID_ICE, line_pt=0.75)
    add_rich_paragraphs(
        slide, SAFE_L + 0.26, f1_y + 0.44, left_w - 0.52, 0.78,
        paragraphs=[
            [("I = I₀ + I₉₀ ,    Q = I₀ − I₉₀ ,    U = I₄₅ − I₁₃₅", 11.2, ABYSS_INK, True)],
            [("DoLP(λ,θ) = √(Q² + U²) / I ,     AoP(λ,θ) = 0.5 · arctan2(U, Q)", 11.0, OUC_COBALT, True)],
        ],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.24, space_after_pt=4.0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Equation Block 2: Normalized Mueller Matrix with 2 precision callouts!
    f2_y, f2_h = f1_y + f1_h + 0.16, 1.72
    add_rect(slide, SAFE_L, f2_y, left_w, f2_h, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
    add_rect(slide, SAFE_L, f2_y, 0.065, f2_h, fill=OCEAN_CYAN)
    add_badge(slide, SAFE_L + 0.16, f2_y + 0.10, 0.42, 0.22, "EQ.2", fill=OCEAN_CYAN, size_pt=8.0)
    add_text(slide, SAFE_L + 0.66, f2_y + 0.09, left_w - 0.80, 0.24,
             text="归一化 Mueller 散射矩阵与微物理敏感耦合项", size_pt=10.4, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    add_rect(slide, SAFE_L + 0.16, f2_y + 0.40, left_w - 0.32, 0.52, fill=PAPER_BG, line=GRID_ICE, line_pt=0.75)
    add_rich_paragraphs(
        slide, SAFE_L + 0.20, f2_y + 0.44, left_w - 0.40, 0.44,
        paragraphs=[[
            ("S_out(", 11.2, ABYSS_INK, True),
            ("λ, θ", 11.2, OUC_COBALT, True),
            (") = M(", 11.2, ABYSS_INK, True),
            ("r_eff, n, α", 11.2, OCEAN_CYAN, True),
            (") · S_in ,    m_ij = M_ij / M₁₁", 11.2, ABYSS_INK, True),
        ]],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )
    # 2 Callout annotations pointing right into the formula terms
    add_callout_leader(
        slide, anchor_pt=(SAFE_L + 1.56, f2_y + 0.90), elbow_pt=(SAFE_L + 1.25, f2_y + 1.24), shelf_end_x=SAFE_L + 3.00,
        title="多波段与散射角坐标", subtitle="同步捕获吸收谱峰与角度偏振",
        color=OUC_COBALT, label_above=False, title_size=8.8, sub_size=7.8,
    )
    add_callout_leader(
        slide, anchor_pt=(SAFE_L + 2.74, f2_y + 0.90), elbow_pt=(SAFE_L + 3.30, f2_y + 1.24), shelf_end_x=SAFE_L + 5.22,
        title="颗粒微物理结构指纹", subtitle="粒径 r_eff · 折射率 n · 非球形度 α",
        color=OCEAN_CYAN, label_above=False, title_size=8.8, sub_size=7.8,
    )

    # Equation Block 3: Physics-Constrained Joint Loss with 3 term breakdown cards
    f3_y = f2_y + f2_h + 0.16
    f3_h = SAFE_B - f3_y  # ~2.22 in
    add_rect(slide, SAFE_L, f3_y, left_w, f3_h, fill=SURFACE_WHITE, line=OUC_COBALT, line_pt=1.2)
    add_rect(slide, SAFE_L, f3_y, 0.065, f3_h, fill=SIGNAL_YELLOW)
    add_badge(slide, SAFE_L + 0.16, f3_y + 0.10, 0.42, 0.22, "EQ.3", fill=ABYSS_INK, text_color=SIGNAL_YELLOW, size_pt=8.0)
    add_text(slide, SAFE_L + 0.66, f3_y + 0.09, left_w - 0.80, 0.24,
             text="物理可实现性约束的联合优化损失函数", size_pt=10.4, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, SAFE_L + 0.16, f3_y + 0.40, left_w - 0.32, 0.50, fill=TINT_COBALT_SOFT, line=OUC_COBALT, line_pt=0.85)
    add_rich_paragraphs(
        slide, SAFE_L + 0.20, f3_y + 0.44, left_w - 0.40, 0.42,
        paragraphs=[[
            ("L_total  =  ", 11.4, ABYSS_INK, True),
            ("L_CE(y, ŷ)", 11.4, OUC_COBALT, True),
            ("  +  λ₁ · ", 11.4, ABYSS_INK, True),
            ("L_phys(m_ij)", 11.4, OCEAN_CYAN, True),
            ("  +  λ₂ · ", 11.4, ABYSS_INK, True),
            ("L_align(z_s, z_p)", 11.4, ABYSS_INK, True),
        ]],
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # 3 term breakdown cards linked precisely from each formula term to card center
    terms = [
        ("L_CE 分类交叉熵", "驱动四类颗粒物\n后验概率精准分离", OUC_COBALT, SAFE_L + 1.82),
        ("L_phys 物理约束", "强制 Tr(MᵀM) ≤ 4M₁₁²\n抑制非物理预测畸变", OCEAN_CYAN, SAFE_L + 3.44),
        ("L_align 跨模态对齐", "拉近同类光谱/偏振\n嵌入，增强跨水体泛化", SIGNAL_YELLOW, SAFE_L + 5.06),
    ]
    tw = (left_w - 0.56) / 3.0
    ty = f3_y + 1.14
    th = f3_h - 1.26
    mid_link_y = f3_y + 1.02
    for idx, (tt, td, acc, src_x) in enumerate(terms):
        tx = SAFE_L + 0.16 + idx * (tw + 0.12)
        cx_card = tx + tw / 2.0
        add_polyline(
            slide, [(src_x, f3_y + 0.90), (src_x, mid_link_y), (cx_card, mid_link_y), (cx_card, ty)],
            color=acc, width_pt=1.35, head_type="oval", head_sz="sm",
        )
        add_rect(slide, tx, ty, tw, th, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.8)
        add_rect(slide, tx, ty, tw, 0.045, fill=acc)
        add_text(slide, tx + 0.06, ty + 0.08, tw - 0.12, 0.24, text=tt, size_pt=9.0, color=ABYSS_INK, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, tx + 0.06, ty + 0.34, tw - 0.12, th - 0.38, text=td, size_pt=8.2, color=TEXT_BODY, align=PP_ALIGN.CENTER, line_spacing=1.14)

    # Right Column: 10-Row Standard Academic Three-Line Parameter Table
    y_r = add_section_kicker(slide, right_x, SAFE_T, right_w, "PARAMETER DEFINITIONS", "模型关键物理与优化参数定义表（三线表）", OCEAN_CYAN)
    add_academic_table(
        slide, right_x, y_r + 0.04,
        col_widths=[1.08, 2.28, 1.72, 0.943],
        headers=["符号", "物理与模型含义", "典型范围 / 取值", "单位"],
        rows=[
            ["λ", "连续探测光谱波长", "400 - 750", "nm"],
            ["θ", "颗粒物前向/后向散射角", "30 - 150", "deg"],
            ["I, Q, U", "快照线偏振 Stokes 分量", "实时归一化", "a.u."],
            ["DoLP", "线偏振度（微塑料敏感量）", "0.00 - 1.00", "1"],
            ["AoP", "偏振方位角（形态取向）", "-90 - +90", "deg"],
            ["m₁₂, m₂₂", "归一化 Mueller 关键元素", "-1.00 - +1.00", "1"],
            ["n_r, n_i", "颗粒复折射率实部 / 虚部", "1.03 - 1.59", "1"],
            ["r_eff", "悬浮颗粒等效粒径", "2.0 - 100.0", "μm"],
            ["λ₁, λ₂", "物理约束 / 跨模态正则权重", "0.05 - 0.80", "1"],
            ["τ", "跨模态对比学习温度系数", "0.07 (贝叶斯寻优)", "1"],
        ],
        row_h=0.455, header_h=0.42, style="three_line",
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        highlight_rows=[3, 5, 8], font_size=9.2, header_size=9.6,
    )

    add_text(
        slide, right_x, SAFE_B - 0.28, right_w, 0.24,
        text="注：m₂₂ 偏离 1.0 的程度直接表征颗粒非球形退偏特性；λ₁, λ₂ 与 τ 由贝叶斯优化在验证集上自动协同率定。",
        size_pt=8.2, color=TEXT_MUTED, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
    )


# ---------------------------------------------------------------------------
# SLIDE 13 (Layout G): 双分支融合网络架构 + 贝叶斯闭环优化框图 + 三栏验证协议卡
# ---------------------------------------------------------------------------
def populate_layout_model_bayesian_loop(slide) -> None:
    # Top Architecture & Closed-Loop Optimization Diagram
    diag_h = 3.74
    add_rect(slide, SAFE_L, SAFE_T, SAFE_W, diag_h, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=1.0)
    add_section_kicker(
        slide, SAFE_L + 0.18, SAFE_T + 0.10, SAFE_W - 0.36,
        "DUAL-BRANCH FUSION & BAYESIAN OPTIMIZATION LOOP", "光谱—偏振双分支交叉注意力网络与贝叶斯协同优化闭环", OUC_COBALT,
    )

    # Branch 1 (Top): Spectral Stream
    b1_y = 2.10
    add_flow_node(slide, 0.62, b1_y, 1.88, 0.84, "光谱输入分支", "128 维反射率谱线\n400-750 nm",
                  fill=PAPER_BG, border=OUC_COBALT, accent_top=OUC_COBALT, title_pt=9.6, sub_pt=8.0)
    add_line_connector(slide, 2.50, b1_y + 0.42, 2.86, b1_y + 0.42, color=OUC_COBALT, width_pt=1.7, tail_type="triangle", tail_sz="sm")
    add_flow_node(slide, 2.88, b1_y, 2.28, 0.84, "1D-ResNet 多尺度编码", "3/5/7 卷积核提取吸收峰\n输出嵌入 z_spec (128D)",
                  fill=TINT_COBALT_SOFT, border=OUC_COBALT, title_pt=9.6, sub_pt=8.0)

    # Branch 2 (Bottom): Polarimetric Stream
    b2_y = 3.30
    add_flow_node(slide, 0.62, b2_y, 1.88, 0.84, "偏振输入分支", "16 维 DoLP / AoP\n与归一化 Mueller 项",
                  fill=PAPER_BG, border=OCEAN_CYAN, accent_top=OCEAN_CYAN, title_pt=9.6, sub_pt=8.0)
    add_line_connector(slide, 2.50, b2_y + 0.42, 2.86, b2_y + 0.42, color=OCEAN_CYAN, width_pt=1.7, tail_type="triangle", tail_sz="sm")
    add_flow_node(slide, 2.88, b2_y, 2.28, 0.84, "物理感知 MLP + SE", "通道注意力加权敏感角\n输出嵌入 z_pol (128D)",
                  fill=TINT_CYAN_SOFT, border=OCEAN_CYAN, title_pt=9.6, sub_pt=8.0)

    # Merge arrows into Center Cross-Attention Fusion
    fus_x, fus_y, fus_w, fus_h = 5.74, 2.34, 2.38, 1.56
    add_polyline(slide, [(5.16, b1_y + 0.42), (5.44, b1_y + 0.42), (5.44, fus_y + 0.45), (fus_x - 0.02, fus_y + 0.45)],
                 color=OUC_COBALT, width_pt=1.7, tail_type="triangle", tail_sz="sm")
    add_polyline(slide, [(5.16, b2_y + 0.42), (5.44, b2_y + 0.42), (5.44, fus_y + 1.12), (fus_x - 0.02, fus_y + 1.12)],
                 color=OCEAN_CYAN, width_pt=1.7, tail_type="triangle", tail_sz="sm")

    add_flow_node(
        slide, fus_x, fus_y, fus_w, fus_h,
        title="双向交叉注意力融合",
        subtitle="Cross-Modal Attention\n+ 门控置信权重动态分配\n+ 物理一致性正则 L_phys",
        fill=ABYSS_INK, border=ABYSS_INK, accent_top=SIGNAL_YELLOW,
        title_color=SURFACE_WHITE, sub_color=ICE_CYAN, title_pt=10.4, sub_pt=8.4,
    )

    # Output Classifier Block
    out_x, out_y, out_w, out_h = 8.54, 2.50, 1.66, 1.24
    add_line_connector(slide, fus_x + fus_w, fus_y + fus_h / 2.0, out_x - 0.02, out_y + out_h / 2.0,
                       color=ABYSS_INK, width_pt=1.8, tail_type="triangle", tail_sz="med")
    add_flow_node(
        slide, out_x, out_y, out_w, out_h,
        title="颗粒分类输出",
        subtitle="Softmax 四类概率\n硅藻 / 甲藻\n泥沙 / 微塑料",
        fill=SURFACE_WHITE, border=OUC_COBALT, accent_top=OUC_COBALT,
        title_pt=9.8, sub_pt=8.2, border_pt=1.35,
    )

    # Right Bayesian Optimizer Module + Dashed Feedback Return Loop!
    bo_x, bo_y, bo_w, bo_h = 10.62, 2.24, 2.08, 1.76
    add_line_connector(slide, out_x + out_w, out_y + out_h / 2.0, bo_x - 0.02, bo_y + bo_h / 2.0,
                       color=SIGNAL_YELLOW, width_pt=1.8, tail_type="triangle", tail_sz="sm")
    add_flow_node(
        slide, bo_x, bo_y, bo_w, bo_h,
        title="贝叶斯优化闭环",
        subtitle="1. 高斯过程代理模型\n2. EI 采集函数搜索\n3. 最小化验证集损失\nV(θ_net, λ₁, λ₂)",
        step_code="BO",
        fill=TINT_YELLOW_SOFT, border=SIGNAL_YELLOW, accent_top=ABYSS_INK,
        title_pt=9.8, sub_pt=8.1, border_pt=1.35,
    )

    # Top return feedback polyline from BO back to Cross-Attention Fusion
    add_polyline(
        slide,
        [
            (bo_x + bo_w / 2.0, bo_y),
            (bo_x + bo_w / 2.0, 1.64),
            (fus_x + fus_w / 2.0, 1.64),
            (fus_x + fus_w / 2.0, fus_y - 0.02),
        ],
        color=OUC_COBALT, width_pt=1.7, dash="dash", tail_type="triangle", tail_sz="med",
    )
    add_badge(
        slide, 7.62, 1.50, 3.06, 0.26,
        "迭代回传最优超参：学习率 · 头数 · 物理权重 λ₁, λ₂",
        fill=SURFACE_WHITE, text_color=OUC_COBALT, size_pt=8.2, line=OUC_COBALT,
    )

    # Bottom 3-Column Training & Validation Protocol Cards
    cy = 4.86
    ch = SAFE_B - cy  # 2.12 in
    gap = 0.22
    cw = (SAFE_W - 2 * gap) / 3.0

    protocols = [
        (
            "01", OUC_COBALT, "严谨数据划分与防泄漏协议",
            [
                ("标准颗粒库：", "按颗粒类别与粒径分层 7 : 1.5 : 1.5 划分训练 / 验证 / 测试集。"),
                ("跨海区验证：", "采用留一航次交叉验证（LOOCV），确保目标海区训练零参与。"),
            ],
        ),
        (
            "02", OCEAN_CYAN, "贝叶斯全局寻优与收敛效率",
            [
                ("代理建模策略：", "避免高维非线性网格穷举，利用高斯过程估计后验均值与不确定性。"),
                ("优化效率提升：", "仅需 50 轮评估即收敛至全局最优组合，寻优耗时较网格搜索降 78%。"),
            ],
        ),
        (
            "03", SIGNAL_YELLOW, "四维定量评估指标体系",
            [
                ("分类精度指标：", "总体准确率 OA、Macro-F1（抗类不平衡）与 Cohen's Kappa 系数。"),
                ("工程实时指标：", "记录单帧 GPU / 边缘端推理耗时（ms），验证 30 Hz 在线监测可行性。"),
            ],
        ),
    ]

    for i, (code, acc, title, pts) in enumerate(protocols):
        cx = SAFE_L + i * (cw + gap)
        y_in = add_card(
            slide, cx, cy, cw, ch,
            fill=PAPER_BG if i == 1 else SURFACE_WHITE, border=MUTED_BORDER,
            top_bar=acc, top_bar_h=0.055, title=title, badge=code,
            badge_fill=ABYSS_INK, badge_text_color=SIGNAL_YELLOW if acc == SIGNAL_YELLOW else SURFACE_WHITE,
            title_size=11.0,
        )
        add_rich_paragraphs(
            slide, cx + 0.14, y_in + 0.02, cw - 0.28, ch - (y_in - cy) - 0.10,
            paragraphs=[[(k, 9.5, ABYSS_INK, True), (v, 9.3, TEXT_BODY, False)] for k, v in pts],
            line_spacing=1.20, space_after_pt=6.0, pad=(0.0, 0.0, 0.0, 0.0),
        )


# ---------------------------------------------------------------------------
# SLIDE 15 (Layout H): 双原生可编辑 XY 平滑曲线图 + 工程标示线精准指峰 + 结论条
# ---------------------------------------------------------------------------
def populate_layout_dual_curves_callouts(slide) -> None:
    gap = 0.24
    cw = (SAFE_W - gap) / 2.0  # 6.1715 in
    ch = 5.04

    # Left Card: Spectral Reflectance Curves (400-750 nm)
    lx = SAFE_L
    y_l = add_card(
        slide, lx, SAFE_T, cw, ch,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OUC_COBALT, top_bar_h=0.06,
        title="A. 四类海洋颗粒物归一化光谱反射率 (400 - 750 nm)", badge="SPECTRAL",
        badge_fill=OUC_COBALT, header_fill=PAPER_BG, title_size=11.0,
    )

    spec_series = [
        (
            "硅藻",
            [(400, 0.26), (440, 0.18), (480, 0.25), (520, 0.42), (560, 0.56), (600, 0.46),
             (640, 0.36), (675, 0.19), (705, 0.48), (750, 0.41)],
            OUC_COBALT, None,
        ),
        (
            "甲藻",
            [(400, 0.22), (440, 0.15), (480, 0.20), (520, 0.31), (560, 0.49), (600, 0.52),
             (640, 0.39), (675, 0.21), (705, 0.54), (750, 0.45)],
            OCEAN_CYAN, None,
        ),
        (
            "无机泥沙",
            [(400, 0.38), (440, 0.45), (480, 0.53), (520, 0.62), (560, 0.70), (600, 0.74),
             (640, 0.76), (675, 0.75), (705, 0.73), (750, 0.70)],
            SIGNAL_YELLOW, None,
        ),
        (
            "微塑料",
            [(400, 0.44), (440, 0.50), (480, 0.56), (520, 0.64), (560, 0.71), (600, 0.75),
             (640, 0.77), (675, 0.78), (705, 0.77), (750, 0.75)],
            ABYSS_INK, "dash",
        ),
    ]
    add_xy_curve_chart(
        slide, lx + 0.14, y_l + 0.04, cw - 0.28, ch - 0.88,
        series_list=spec_series,
        x_min=400, x_max=750, x_step=50, y_min=0.0, y_max=1.0, y_step=0.2,
        x_fmt="0", y_fmt="0.0",
    )
    add_text(slide, lx + 0.14, SAFE_T + ch - 0.30, cw - 0.28, 0.24,
             text="波长 λ (nm)    |    右键图表「编辑数据」可直接替换实测光谱曲线",
             size_pt=8.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Overlaid Native Callout Leader Lines pointing directly at exact spectral features!
    add_callout_leader(
        slide, anchor_pt=(lx + 3.42, 2.84), elbow_pt=(lx + 2.86, 2.34), shelf_end_x=lx + 1.02,
        title="泥沙 / 微塑料同谱混叠区", subtitle="560-720 nm 曲线贴近，单光谱易误判",
        color=ABYSS_INK, dot_color=SIGNAL_YELLOW, title_size=8.6, sub_size=7.6,
    )
    add_callout_leader(
        slide, anchor_pt=(lx + 4.64, 4.70), elbow_pt=(lx + 4.30, 5.04), shelf_end_x=lx + 2.35,
        title="675 nm 叶绿素 a 吸收谷", subtitle="藻类与非藻类颗粒核心光谱判据",
        color=OUC_COBALT, label_above=True, title_size=8.6, sub_size=7.6,
    )

    # Right Card: DoLP vs Scattering Angle (30-150 deg)
    rx = SAFE_L + cw + gap
    y_r = add_card(
        slide, rx, SAFE_T, cw, ch,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OCEAN_CYAN, top_bar_h=0.06,
        title="B. 线偏振度 DoLP 随散射角响应曲线 (30° - 150°)", badge="POLARIMETRY",
        badge_fill=OCEAN_CYAN, header_fill=PAPER_BG, title_size=11.0,
    )

    pol_series = [
        (
            "微塑料",
            [(30, 0.18), (50, 0.42), (70, 0.69), (85, 0.82), (95, 0.85), (105, 0.81),
             (120, 0.62), (135, 0.39), (150, 0.21)],
            ABYSS_INK, "dash",
        ),
        (
            "硅藻",
            [(30, 0.14), (50, 0.33), (70, 0.54), (85, 0.66), (95, 0.68), (105, 0.62),
             (120, 0.46), (135, 0.28), (150, 0.15)],
            OUC_COBALT, None,
        ),
        (
            "甲藻",
            [(30, 0.12), (50, 0.27), (70, 0.44), (85, 0.54), (95, 0.56), (105, 0.51),
             (120, 0.37), (135, 0.23), (150, 0.12)],
            OCEAN_CYAN, None,
        ),
        (
            "无机泥沙",
            [(30, 0.08), (50, 0.19), (70, 0.32), (85, 0.39), (95, 0.41), (105, 0.38),
             (120, 0.28), (135, 0.18), (150, 0.09)],
            SIGNAL_YELLOW, None,
        ),
    ]
    add_xy_curve_chart(
        slide, rx + 0.14, y_r + 0.04, cw - 0.28, ch - 0.88,
        series_list=pol_series,
        x_min=30, x_max=150, x_step=20, y_min=0.0, y_max=1.0, y_step=0.2,
        x_fmt='0"°"', y_fmt="0.0",
    )
    add_text(slide, rx + 0.14, SAFE_T + ch - 0.30, cw - 0.28, 0.24,
             text="散射角 θ (deg)    |    85° - 105° 窗口呈现显著偏振解耦梯度",
             size_pt=8.2, color=TEXT_MUTED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # Overlaid Native Callout Leader Lines cleanly positioned inside chart bounds (zero curve crossing!)
    add_callout_leader(
        slide, anchor_pt=(rx + 3.36, 2.47), elbow_pt=(rx + 3.80, 2.22), shelf_end_x=rx + 5.70,
        title="95° 偏振解耦黄金窗口", subtitle="微塑料 DoLP 0.85 vs 泥沙 0.41",
        color=OCEAN_CYAN, dot_color=ABYSS_INK, title_size=8.6, sub_size=7.6,
    )
    add_callout_leader(
        slide, anchor_pt=(rx + 3.36, 3.98), elbow_pt=(rx + 3.22, 4.88), shelf_end_x=rx + 1.20,
        title="高退偏无机泥沙下界", subtitle="不规则矿物质强退偏，DoLP 峰值 ≤0.41",
        color=OUC_COBALT, dot_color=SIGNAL_YELLOW, label_above=True, title_size=8.6, sub_size=7.6,
    )

    # Bottom Synthesis Takeaway Bar
    add_takeaway_banner(
        slide, SAFE_L, 6.14, SAFE_W, 0.84,
        tag="模态互补",
        body_runs=[
            ("光谱与偏振呈现严格物理互补：", 10.2, SIGNAL_YELLOW, True),
            ("光谱以 675 nm 吸收谷完成「藻类 vs 非藻类」初筛；偏振在 85°-105° 将微塑料(0.85)与泥沙(0.41)拉开超 2 倍差距，消除单模态盲区。", 10.1, SURFACE_WHITE, False),
        ],
        dark=True, accent=OCEAN_CYAN,
    )


# ---------------------------------------------------------------------------
# SLIDE 16 (Layout I): 4 枚大字 KPI 卡 + 消融实验高亮大表 + 原生热力混淆矩阵
# ---------------------------------------------------------------------------
def populate_layout_kpi_ablation_confusion(slide) -> None:
    # Top 4 KPI Tiles
    kgap = 0.194
    kw = (SAFE_W - 3 * kgap) / 4.0
    kh = 1.08
    kpis = [
        ("96.4%", "总体分类准确率 (OA)", "较单一光谱基线提升 +11.8%", OCEAN_CYAN, True),
        ("0.958", "宏平均 Macro-F1", "四类颗粒物均衡无偏分类", OUC_COBALT, False),
        ("0.947", "Cohen's Kappa 系数", "跨样本强一致性统计验证", OCEAN_CYAN, False),
        ("12.4 ms", "单帧联合推理耗时", "支持 30 Hz 原位流式在线监测", SIGNAL_YELLOW, False),
    ]
    for i, (val, lbl, sub, acc, dk) in enumerate(kpis):
        add_kpi_tile(slide, SAFE_L + i * (kw + kgap), SAFE_T, kw, kh, val, lbl, sub, accent=acc, dark=dk)

    # Bottom Zone: Left Ablation Table + Right Confusion Matrix
    bot_y = 2.22
    left_w = 7.22
    right_x = SAFE_L + left_w + 0.24
    right_w = SAFE_R - right_x  # 5.123 in

    y_lt = add_section_kicker(slide, SAFE_L, bot_y, left_w, "ABLATION & MODEL BENCHMARK", "多模型消融实验与核心分类指标对比表", OUC_COBALT)
    add_academic_table(
        slide, SAFE_L, y_lt + 0.04,
        col_widths=[2.48, 0.92, 0.98, 0.98, 0.92, 0.94],
        headers=["模型与模态配置", "OA (%)", "Macro-F1", "微塑料 F1", "Kappa", "耗时 (ms)"],
        rows=[
            ["仅光谱 1D-CNN", "84.6", "0.831", "0.742", "0.794", "6.8"],
            ["仅偏振 Polar-MLP", "81.9", "0.805", "0.886", "0.758", "5.2"],
            ["SVM 传统手工特征", "87.4", "0.862", "0.849", "0.832", "4.5"],
            ["双模态特征直接拼接", "91.8", "0.910", "0.903", "0.891", "9.6"],
            ["交叉注意力 (无物理项)", "94.3", "0.937", "0.932", "0.924", "11.8"],
            ["本文完整模型 (+L_phys+BO)", "96.4", "0.958", "0.961", "0.947", "12.4"],
        ],
        row_h=0.45, header_h=0.42, style="modern",
        col_aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_rows=[5],
        highlight_cells=[(5, 1), (5, 3)],
        font_size=9.3, header_size=9.4,
    )

    # Ablation Key Insight Box below Left Table
    ay_box = 5.90
    add_rect(slide, SAFE_L, ay_box, left_w, SAFE_B - ay_box, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.95)
    add_rect(slide, SAFE_L, ay_box, 0.075, SAFE_B - ay_box, fill=SIGNAL_YELLOW)
    add_rich_paragraphs(
        slide, SAFE_L + 0.18, ay_box + 0.08, left_w - 0.28, SAFE_B - ay_box - 0.16,
        paragraphs=[
            [("消融核心发现：", 9.8, ABYSS_INK, True), ("1) 仅偏振在微塑料上 F1 达 0.886（高出单光谱 +0.144），印证形貌与折射率解耦贡献；", 9.3, TEXT_BODY, False)],
            [("2) 引入双向交叉注意力与 Mueller 物理约束 L_phys 后，总准确率再提 +4.6%，微塑料 F1 达 ", 9.3, TEXT_BODY, False), ("0.961", 9.6, OUC_COBALT, True), ("。", 9.3, TEXT_BODY, False)],
        ],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20, space_after_pt=3.0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Right: Native Editable Confusion Matrix Heatmap Table (baseline-aligned with left ablation table!)
    y_rt = add_section_kicker(slide, right_x, bot_y, right_w, "CONFUSION MATRIX", "四类颗粒物归一化混淆矩阵 (%)", OCEAN_CYAN)
    add_confusion_matrix_table(
        slide, right_x, y_rt + 0.04, right_w, 3.12,
        labels=["硅藻", "甲藻", "泥沙", "微塑料"],
        matrix=[
            [97.2, 2.1, 0.4, 0.3],
            [2.6, 95.6, 1.1, 0.7],
            [0.5, 0.9, 96.8, 1.8],
            [0.4, 0.8, 2.8, 96.0],
        ],
        font_size=9.8,
    )

    # Color scale legend strip under confusion matrix (exact y=5.90 baseline match with left insight box!)
    ly = 5.90
    add_rect(slide, right_x, ly, right_w, SAFE_B - ly, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=0.9)
    add_text(slide, right_x + 0.12, ly + 0.08, right_w - 0.24, 0.22,
             text="矩阵色阶说明（原生可编辑表格，点击单元格即可改数）", size_pt=8.4, color=SLATE_BLUE, bold=True)
    leg_items = [(OUC_COBALT, "高命中 ≥95%"), ("#D6EEFA", "轻微混淆 2-5%"), (PAPER_BG, "极低误判 <2%")]
    lw_leg = (right_w - 0.36) / 3.0
    for idx, (col, lbl) in enumerate(leg_items):
        lx_i = right_x + 0.12 + idx * (lw_leg + 0.06)
        add_rect(slide, lx_i, ly + 0.44, 0.20, 0.20, fill=col, line=MUTED_BORDER, line_pt=0.6)
        add_text(slide, lx_i + 0.26, ly + 0.41, lw_leg - 0.26, 0.26, text=lbl, size_pt=8.4, color=ABYSS_INK, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, right_x + 0.12, ly + 0.74, right_w - 0.24, 0.24,
             text="残余误判主要集中于藻种间 (2.6%) 及高浊微塑料/泥沙 (2.8%)。", size_pt=8.2, color=TEXT_BODY)


# ---------------------------------------------------------------------------
# SLIDE 17 (Layout J): 跨海区簇状柱状图 + 区域验证三线表 + 误差红线标尺卡
# ---------------------------------------------------------------------------
def populate_layout_cross_sea_validation(slide) -> None:
    left_w = 5.82
    right_x = SAFE_L + left_w + 0.24
    right_w = SAFE_R - right_x  # 6.523 in

    # Left: Native Clustered Column Chart Card
    y_l = add_card(
        slide, SAFE_L, SAFE_T, left_w, SAFE_H,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OUC_COBALT, top_bar_h=0.06,
        title="三海区实测分类准确率对比 (%)", badge="BENCHMARK",
        badge_fill=OUC_COBALT, header_fill=PAPER_BG, title_size=11.4,
    )

    add_clustered_column_chart(
        slide, SAFE_L + 0.14, y_l + 0.08, left_w - 0.28, 4.24,
        categories=["黄渤海\n(高浊度)", "东海近岸\n(河口混合)", "南海北部\n(寡营养)"],
        series_list=[
            ("仅光谱 1D-CNN", [83.4, 81.8, 87.2], "#8CA4C0"),
            ("仅偏振 MLP", [80.2, 82.5, 84.1], OCEAN_CYAN),
            ("本文联合模型", [95.1, 95.8, 97.2], OUC_COBALT),
        ],
        y_min=70.0, y_max=100.0, y_step=5.0, num_fmt="0", show_labels=True,
    )

    # Bottom insight note inside left card
    add_rect(slide, SAFE_L + 0.16, 5.88, left_w - 0.32, 0.94, fill=TINT_COBALT_SOFT, line=OUC_COBALT, line_pt=0.85)
    add_rich_paragraphs(
        slide, SAFE_L + 0.28, 5.94, left_w - 0.56, 0.82,
        paragraphs=[[
            ("跨海区增益分析：", 9.4, ABYSS_INK, True),
            ("在泥沙背景最强的黄渤海与东海近岸，本文联合模型较单光谱分别大幅提升 ", 9.1, TEXT_BODY, False),
            ("+11.7% 与 +14.0%", 9.4, OUC_COBALT, True),
            ("；在清澈寡营养南海北部准确率达 97.2%。", 9.1, TEXT_BODY, False),
        ]],
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.20, space_after_pt=0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Right-Top: Cross-Sea Validation Three-Line Table
    y_rt = add_section_kicker(slide, right_x, SAFE_T, right_w, "MULTI-REGION VALIDATION", "跨海区实测水样规格与泛化精度对照表", OCEAN_CYAN)
    add_academic_table(
        slide, right_x, y_rt + 0.04,
        col_widths=[1.05, 1.56, 1.72, 1.05, 1.143],
        headers=["验证海区", "地理位置范围", "主导水体特征", "实测 OA", "浓度 MAE"],
        rows=[
            ["黄渤海", "118°-124°E\n35°-40°N", "高浊浅海\n泥沙主导", "95.1%", "0.038"],
            ["东海近岸", "121°-126°E\n26°-33°N", "河口羽流\n藻沙混合", "95.8%", "0.031"],
            ["南海北部", "108°-120°E\n14°-23°N", "寡营养深水\n藻类与微塑料", "97.2%", "0.022"],
            ["三海区均值", "3 航次\n48 实测站位", "零重训直接迁移\nLOOCV 验证", "96.0%", "0.030"],
        ],
        row_h=0.58, header_h=0.40, style="three_line",
        col_aligns=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.RIGHT],
        highlight_rows=[3], highlight_cells=[(2, 3)],
        font_size=9.1, header_size=9.4,
    )

    # Right-Bottom: Visual Error Control Redline Gauge & 3-Source Ground Truth Card
    ey = 4.38
    eh = SAFE_B - ey  # 2.60 in
    y_ec = add_card(
        slide, right_x, ey, right_w, eh,
        fill=PAPER_BG, border=MUTED_BORDER, top_bar=ABYSS_INK, top_bar_h=0.055,
        title="泛化误差红线控制与三源真值交叉验证", badge="TARGET ≤ 10%",
        badge_fill=SIGNAL_YELLOW, badge_text_color=ABYSS_INK, header_fill=SURFACE_WHITE, title_size=10.8,
    )

    # Visual horizontal error bar gauge (0% to 15% scale, redline at 10%, actual max error 4.9%)
    gx, gw, gy_bar = right_x + 0.22, right_w - 0.44, y_ec + 0.36
    add_rect(slide, gx, gy_bar, gw, 0.26, fill=SURFACE_WHITE, line=MUTED_BORDER, line_pt=0.9)
    # Filled actual max error bar (4.9 / 15.0)
    fill_w = gw * (4.9 / 15.0)
    add_rect(slide, gx, gy_bar, fill_w, 0.26, fill=OUC_COBALT)
    add_text(slide, gx + 0.08, gy_bar, fill_w - 0.12, 0.26, text="实测最大误判率 4.9%",
             size_pt=8.4, color=SURFACE_WHITE, bold=True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0))
    # Safe margin zone up to 10%
    red_x = gx + gw * (10.0 / 15.0)
    add_line_connector(slide, red_x, gy_bar - 0.16, red_x, gy_bar + 0.40, color=SIGNAL_YELLOW, width_pt=2.0, dash="dash")
    add_badge(slide, red_x - 0.68, gy_bar - 0.34, 1.36, 0.20, "误差控制红线 10.0%", fill=ABYSS_INK, text_color=SIGNAL_YELLOW, size_pt=7.6)
    add_text(slide, gx + fill_w + 0.08, gy_bar, red_x - (gx + fill_w) - 0.12, 0.26,
             text="安全裕度 5.1%", size_pt=8.2, color=OUC_COBALT, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # 3 Ground-Truth Verification Source Mini Cards
    vy = gy_bar + 0.56
    vw = (right_w - 0.64) / 3.0
    vh = 0.88
    v_srcs = [
        ("流式细胞仪", "藻类丰度与种属真值\n相关系数 r = 0.96", OUC_COBALT),
        ("显微拉曼光谱", "微塑料材质复核标定\n一致率 96.0%", OCEAN_CYAN),
        ("船载激光粒度仪", "泥沙等效粒径分布验证\nRMSE = 0.041", ABYSS_INK),
    ]
    for i, (vt, vd, acc) in enumerate(v_srcs):
        vx = right_x + 0.20 + i * (vw + 0.12)
        add_flow_node(slide, vx, vy, vw, vh, title=vt, subtitle=vd,
                      fill=SURFACE_WHITE, border=MUTED_BORDER, accent_top=acc,
                      title_pt=9.4, sub_pt=8.0, border_pt=0.9)


# ---------------------------------------------------------------------------
# SLIDE 19 (Layout K): 双柱核心创新点卡 + 2x2 下一步工作计划矩阵
# ---------------------------------------------------------------------------
def populate_layout_innovations_nextsteps(slide) -> None:
    # Top Half: Two Core Innovation Pillars
    gap = 0.26
    pw = (SAFE_W - gap) / 2.0
    ph = 2.74

    innovations = [
        (
            "INNOVATION 01", OUC_COBALT, "提出机理约束的光谱—偏振联合分类表征方法",
            [
                ("针对痛点", "现有单光谱方法难以识别无色素微塑料与泥沙，纯黑盒融合易违背散射物理边界。", ABYSS_INK),
                ("创新方案", "将快照 Stokes / 归一化 Mueller 矩阵与高光谱通过双向交叉注意力耦合，并引入物理可实现性损失 L_phys。", OUC_COBALT),
                ("量化收益", "微塑料分类 F1 由 0.742 提升至 0.961，整体准确率达 96.4%，推理耗时仅 12.4 ms。", OCEAN_CYAN),
            ],
        ),
        (
            "INNOVATION 02", OCEAN_CYAN, "构建跨水体小样本自适应迁移验证框架",
            [
                ("针对痛点", "实验室纯培养模型直接迁移至高浊度近岸混合水体时，特征域偏移导致精度骤降。", ABYSS_INK),
                ("创新方案", "结合跨模态对比对齐项 L_align 与贝叶斯协同超参率定，保留跨海域不变的光学偏振物理先验。", OCEAN_CYAN),
                ("量化收益", "在黄渤海、东海、南海三海区零重训迁移测试中，平均准确率保持 96.0%，最大误判率仅 4.9%。", OUC_COBALT),
            ],
        ),
    ]

    for i, (badge, acc, title, rows) in enumerate(innovations):
        px = SAFE_L + i * (pw + gap)
        y_in = add_card(
            slide, px, SAFE_T, pw, ph,
            fill=SURFACE_WHITE, border=acc, border_pt=1.25,
            top_bar=acc, top_bar_h=0.065, title=title, badge=badge,
            badge_fill=ABYSS_INK, badge_text_color=SURFACE_WHITE, header_fill=PAPER_BG, title_size=11.6,
        )
        ry = y_in + 0.06
        for tag, txt, tcol in rows:
            add_badge(slide, px + 0.16, ry + 0.02, 0.78, 0.24, tag, fill=tcol, text_color=SURFACE_WHITE, size_pt=8.2)
            add_text(
                slide, px + 1.04, ry + 0.015, pw - 1.20, 0.64,
                text=txt, size_pt=9.4, color=TEXT_BODY, line_spacing=1.18, pad=(0.0, 0.0, 0.01, 0.0),
            )
            ry += 0.70

    # Bottom Half: 2x2 Next Steps Bento Matrix
    ns_y = 3.88
    y_grid = add_section_kicker(slide, SAFE_L, ns_y, SAFE_W, "NEXT-STAGE ROADMAP", "下一步重点研究计划（2×2 行动矩阵）", SIGNAL_YELLOW)

    cards = [
        ("01", OUC_COBALT, "复杂粒径与亚微米颗粒细分", "扩展至 0.5 - 2.0 μm 亚微米级胶体颗粒与多粒径分布同步反演，开展参数全局敏感性分析。"),
        ("02", OCEAN_CYAN, "双通道样机小型化与水下封装", "推进光学系统紧凑集成与 100 m 级耐压水密舱设计，适配边缘计算板卡实现水下原位部署。"),
        ("03", OUC_COBALT, "全季节航次补样与动态率定", "补充冬季高风浪与夏季赤潮季实测样本，探索季节动态超参自适应微调策略以消除极端年份偏差。"),
        ("04", SIGNAL_YELLOW, "高水平论文发表与专利凝练", "整理三海区实测数据集与算法开源代码，完成 2 篇 SCI 一区论文投稿并申报核心光学装置发明专利。"),
    ]
    bw = (SAFE_W - 0.24) / 2.0
    bh = (SAFE_B - y_grid - 0.20) / 2.0
    for idx, (code, acc, title, desc) in enumerate(cards):
        col = idx % 2
        row = idx // 2
        bx = SAFE_L + col * (bw + 0.24)
        by = y_grid + 0.04 + row * (bh + 0.14)
        add_rect(slide, bx, by, bw, bh, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.95)
        add_rect(slide, bx, by, 0.07, bh, fill=acc)
        add_badge(
            slide, bx + 0.18, by + 0.14, 0.36, 0.26, code,
            fill=ABYSS_INK, text_color=SIGNAL_YELLOW if acc == SIGNAL_YELLOW else SURFACE_WHITE, size_pt=9.0,
        )
        add_text(
            slide, bx + 0.64, by + 0.12, bw - 0.80, 0.30,
            text=title, size_pt=11.0, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0),
        )
        add_text(
            slide, bx + 0.18, by + 0.48, bw - 0.34, bh - 0.56,
            text=desc, size_pt=9.3, color=TEXT_BODY, line_spacing=1.18, pad=(0.0, 0.0, 0.0, 0.0),
        )


# ---------------------------------------------------------------------------
# SLIDE 20 (Layout L): 原生甘特进度安排表 + 当前进度线 + 底部里程碑时间轴
# ---------------------------------------------------------------------------
def populate_layout_gantt_schedule(slide) -> None:
    y_t = add_section_kicker(slide, SAFE_L, SAFE_T, SAFE_W, "PROJECT SCHEDULE & GANTT", "研究进度安排与阶段执行甘特表（2025.10 - 2026.12）", OUC_COBALT)

    # Native Table Skeleton (9 cols: Phase | Task | Time | Q4'25 | Q1'26 | Q2'26 | Q3'26 | Q4'26 | Status)
    col_w = [1.65, 3.60, 1.32, 0.96, 0.96, 0.96, 0.96, 0.96, 1.213]
    headers = ["研究阶段", "具体研究任务与交付成果", "时间节点", "25 Q4", "26 Q1", "26 Q2", "26 Q3", "26 Q4", "状态"]

    tasks = [
        ("一、系统与数据", "双通道快照光路搭建与辐射/偏振定标", "25.10-25.12", 0.0, 1.0, "已完成", OUC_COBALT),
        ("一、系统与数据", "标准颗粒库采集与五步预处理管线构建", "26.01-26.03", 1.0, 2.0, "已完成", OUC_COBALT),
        ("二、联合建模", "Stokes / Mueller 物理表征与损失项设计", "26.02-26.05", 1.35, 2.65, "已完成", OUC_COBALT),
        ("二、联合建模", "双分支交叉注意力网络与贝叶斯协同优化", "26.04-26.08", 2.0, 3.60, "进行中", OCEAN_CYAN),
        ("三、验证与应用", "三海区实测水样采集与真值交叉比对", "26.07-26.10", 3.0, 4.25, "进行中", OCEAN_CYAN),
        ("三、验证与应用", "水下耐压封装样机联调与实时性测试", "26.09-26.11", 3.7, 4.65, "规划中", SLATE_BLUE),
        ("四、成果总结", "SCI 论文撰写、专利申报与学位论文答辩", "26.10-26.12", 4.0, 5.0, "规划中", SIGNAL_YELLOW),
    ]

    tbl_y = y_t + 0.06
    hdr_h = 0.42
    row_h = 0.54
    table_rows = [[t[0], t[1], t[2], "", "", "", "", "", ""] for t in tasks]

    add_academic_table(
        slide, SAFE_L, tbl_y,
        col_widths=col_w, headers=headers, rows=table_rows,
        row_h=row_h, header_h=hdr_h, style="modern",
        col_aligns=[
            PP_ALIGN.LEFT, PP_ALIGN.LEFT, PP_ALIGN.CENTER,
            PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER,
            PP_ALIGN.CENTER,
        ],
        font_size=9.2, header_size=9.4,
    )

    # Overlay Crisp Native Horizontal Gantt Bars & Status Pills cleanly inside columns!
    q_origin_x = SAFE_L + sum(col_w[:3])
    q_unit = col_w[3]  # 0.96 in per quarter
    status_x = SAFE_L + sum(col_w[:8])
    status_w = col_w[8]

    # Subtle vertical quarter gridlines across the 5 Gantt columns
    for qi in range(1, 5):
        gx = q_origin_x + qi * q_unit
        add_line_connector(slide, gx, tbl_y + hdr_h, gx, tbl_y + hdr_h + len(tasks) * row_h, color=GRID_ICE, width_pt=0.7)

    for idx, (_, _, _, s_q, e_q, status, bar_col) in enumerate(tasks):
        ry_mid = tbl_y + hdr_h + idx * row_h + row_h / 2.0
        bx = q_origin_x + s_q * q_unit + 0.04
        bw = (e_q - s_q) * q_unit - 0.08
        add_rect(slide, bx, ry_mid - 0.11, bw, 0.22, fill=bar_col)
        # End-cap highlight on ongoing bar extending past current progress line
        if status == "进行中" and e_q > 3.70:
            add_rect(slide, bx + bw - 0.08, ry_mid - 0.11, 0.08, 0.22, fill=SIGNAL_YELLOW)

        # Status badge in last column
        if status == "已完成":
            s_fill, s_txt = TINT_COBALT_SOFT, OUC_COBALT
        elif status == "进行中":
            s_fill, s_txt = TINT_CYAN_SOFT, ABYSS_INK
        else:
            s_fill, s_txt = PAPER_BG, SLATE_BLUE
        add_badge(
            slide, status_x + 0.16, ry_mid - 0.13, status_w - 0.32, 0.26, status,
            fill=s_fill, text_color=s_txt, size_pt=8.4, line=bar_col if status != "规划中" else MUTED_BORDER,
        )

    # Vertical "Current Progress" dashed marker line at 2026.08 (q = 3.60), badge perched cleanly above kicker hairline!
    now_x = q_origin_x + 3.60 * q_unit
    add_line_connector(slide, now_x, tbl_y + hdr_h - 0.04, now_x, tbl_y + hdr_h + len(tasks) * row_h + 0.04,
                       color=SIGNAL_YELLOW, width_pt=1.8, dash="dash")
    add_badge(slide, now_x - 0.60, SAFE_T + 0.03, 1.20, 0.24, "当前进度 26.08", fill=ABYSS_INK, text_color=SIGNAL_YELLOW, size_pt=8.0)

    # Bottom Milestone Timeline Strip
    my = 5.84
    mh = SAFE_B - my  # 1.14 in
    add_rect(slide, SAFE_L, my, SAFE_W, mh, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.95)
    add_rect(slide, SAFE_L, my, 0.08, mh, fill=ABYSS_INK)

    spine_y = my + 0.42
    add_line_connector(slide, SAFE_L + 0.85, spine_y, SAFE_R - 0.85, spine_y, color=OUC_COBALT, width_pt=2.0)

    milestones = [
        ("2025.12", "M1 样机与定标完成", "双路误差 <0.012", OUC_COBALT),
        ("2026.04", "M2 联合算法定型", "标准库 OA 96.4%", OUC_COBALT),
        ("2026.08", "M3 中期汇报与海试", "三海区迁移验证中", SIGNAL_YELLOW),
        ("2026.12", "M4 结题与成果答辩", "2 篇 SCI + 1 专利", OCEAN_CYAN),
    ]
    step_x = (SAFE_W - 1.80) / 3.0
    for i, (dt, mt, md, col) in enumerate(milestones):
        mx = SAFE_L + 0.90 + i * step_x
        add_oval(slide, mx, spine_y, 0.22, fill=SURFACE_WHITE, line=col, line_pt=2.2)
        add_oval(slide, mx, spine_y, 0.10, fill=col)
        add_text(slide, mx - 0.90, my + 0.06, 1.80, 0.24, text=dt, size_pt=8.8, color=ABYSS_INK, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, mx - 1.25, spine_y + 0.14, 2.50, 0.24, text=mt, size_pt=9.4, color=ABYSS_INK, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, mx - 1.25, spine_y + 0.38, 2.50, 0.22, text=md, size_pt=8.2, color=SLATE_BLUE, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------------------
# SLIDE 21 (KIT): 模板组件速取板 — 图形 / 标示线 / 表格 / 文本样式百宝箱
# ---------------------------------------------------------------------------
def populate_layout_component_kit(slide) -> None:
    gap = 0.22
    qw = (SAFE_W - gap) / 2.0  # 6.1815 in
    qh = (SAFE_H - gap) / 2.0  # 2.91 in

    q1_x, q1_y = SAFE_L, SAFE_T
    q2_x, q2_y = SAFE_L + qw + gap, SAFE_T
    q3_x, q3_y = SAFE_L, SAFE_T + qh + gap
    q4_x, q4_y = SAFE_L + qw + gap, SAFE_T + qh + gap

    # Quadrant 1 (Top-Left): Engineering Callouts, Dimension Bars, Brackets & Connectors
    y1 = add_card(
        slide, q1_x, q1_y, qw, qh,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OUC_COBALT, top_bar_h=0.055,
        title="工程标示线 · 尺寸标尺 · 连接箭头（直接复制复用）", badge="01 LINES",
        badge_fill=OUC_COBALT, header_fill=PAPER_BG, title_size=10.6,
    )
    # 1. Bent dot leader callout
    add_callout_leader(
        slide, anchor_pt=(q1_x + 0.42, y1 + 0.56), elbow_pt=(q1_x + 0.82, y1 + 0.24), shelf_end_x=q1_x + 2.86,
        title="圆点折线引出标示线", subtitle="适用于光路、曲线峰值与结构图注解",
        color=OUC_COBALT, dot_color=SIGNAL_YELLOW, title_size=8.8, sub_size=7.6,
    )
    # 2. Dashed arrow callout
    add_line_connector(slide, q1_x + 3.20, y1 + 0.34, q1_x + 4.46, y1 + 0.34,
                       color=OCEAN_CYAN, width_pt=1.6, dash="dash", head_type="oval", tail_type="triangle", head_sz="sm", tail_sz="sm")
    add_text(slide, q1_x + 4.54, y1 + 0.16, 1.50, 0.36, text="虚线箭头引出线\n(反馈 / 辅助流)", size_pt=8.2, color=ABYSS_INK, bold=True)

    # 3. Double-arrow dimension span
    add_dimension_span(slide, q1_x + 0.36, q1_x + 3.00, y1 + 1.18, label="双向工程尺寸 / 波长窗口标尺 Δλ = 350 nm", color=OUC_COBALT)

    # 4. Grouping bracket
    add_bracket_group(slide, q1_x + 3.30, q1_x + 5.90, y_open=y1 + 1.00, y_tip=y1 + 1.32, label="直角括号分组标示线", color=ABYSS_INK)

    # 5. Flow connectors row (all 3 captions pixel-aligned on y1 + 2.00!)
    add_line_connector(slide, q1_x + 0.36, y1 + 1.88, q1_x + 1.92, y1 + 1.88, color=ABYSS_INK, width_pt=1.8, tail_type="triangle", tail_sz="med")
    add_text(slide, q1_x + 0.36, y1 + 2.00, 1.56, 0.24, text="主流程实心箭头", size_pt=8.0, color=SLATE_BLUE, align=PP_ALIGN.CENTER)

    add_polyline(slide, [(q1_x + 2.30, y1 + 1.96), (q1_x + 2.30, y1 + 1.72), (q1_x + 3.92, y1 + 1.72), (q1_x + 3.92, y1 + 1.96)],
                 color=OCEAN_CYAN, width_pt=1.6, tail_type="triangle", tail_sz="sm")
    add_text(slide, q1_x + 2.30, y1 + 2.00, 1.62, 0.24, text="正交折线连接器", size_pt=8.0, color=SLATE_BLUE, align=PP_ALIGN.CENTER)

    add_line_connector(slide, q1_x + 4.26, y1 + 1.88, q1_x + 5.88, y1 + 1.88,
                       color=SIGNAL_YELLOW, width_pt=2.0, dash="dash", tail_type="stealth", tail_sz="med")
    add_text(slide, q1_x + 4.26, y1 + 2.00, 1.62, 0.24, text="迭代反馈虚线箭头", size_pt=8.0, color=SLATE_BLUE, align=PP_ALIGN.CENTER)

    # Quadrant 2 (Top-Right): Text Hierarchy, Tags & Pros/Cons Strips
    y2 = add_card(
        slide, q2_x, q2_y, qw, qh,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OCEAN_CYAN, top_bar_h=0.055,
        title="文本层级 · 状态徽标 · 正负要点与结论条", badge="02 TEXT",
        badge_fill=OCEAN_CYAN, header_fill=PAPER_BG, title_size=10.6,
    )
    add_rich_paragraphs(
        slide, q2_x + 0.16, y2 + 0.02, qw - 0.32, 0.72,
        paragraphs=[
            [("模块二级标题  Noto Sans SC 12.5 pt Bold", 12.0, ABYSS_INK, True), ("   //  ENGLISH TAG 8.5 pt", 8.5, SLATE_BLUE, True)],
            [("正文层级 10 pt（1.2× 行距），关键数据用 ", 9.3, TEXT_BODY, False), ("钴蓝加粗 96.4%", 9.3, OUC_COBALT, True), (" 凸显，附注引文用 8.2 pt 灰蓝。", 8.4, TEXT_MUTED, False)],
        ],
        line_spacing=1.18, space_after_pt=4.0, pad=(0.0, 0.0, 0.0, 0.0),
    )

    # Row of 5 reusable status/category pills
    pills = [
        ("核心创新", ABYSS_INK, SIGNAL_YELLOW),
        ("已完成", TINT_COBALT_SOFT, OUC_COBALT),
        ("进行中", TINT_CYAN_SOFT, ABYSS_INK),
        ("最优指标", SIGNAL_YELLOW, ABYSS_INK),
        ("待优化", PAPER_BG, SLATE_BLUE),
    ]
    px = q2_x + 0.16
    for txt, pf, pt in pills:
        add_badge(slide, px, y2 + 0.78, 1.06, 0.26, txt, fill=pf, text_color=pt, size_pt=8.4, line=MUTED_BORDER if pf in (PAPER_BG, TINT_COBALT_SOFT, TINT_CYAN_SOFT) else None)
        px += 1.18

    # Reusable + / - bullet strips (vertically centered, crisp compact height!)
    add_bullet_row(
        slide, q2_x + 0.16, y2 + 1.16, (qw - 0.44) / 2.0, 0.36, "+", OUC_COBALT, SURFACE_WHITE,
        [("优势要点条：", 8.8, ABYSS_INK, True), ("正色方块标示收益", 8.5, TEXT_BODY, False)],
        row_fill=TINT_CYAN_SOFT, center_v=True,
    )
    add_bullet_row(
        slide, q2_x + 0.28 + (qw - 0.44) / 2.0, y2 + 1.16, (qw - 0.44) / 2.0, 0.36, "-", ABYSS_INK, SURFACE_WHITE,
        [("局限要点条：", 8.8, ABYSS_INK, True), ("深蓝方块标示瓶颈", 8.5, TEXT_BODY, False)],
        row_fill=PAPER_BG, center_v=True,
    )

    # Compact dark takeaway banner preset
    add_takeaway_banner(
        slide, q2_x + 0.16, y2 + 1.66, qw - 0.32, 0.54,
        tag="结论横幅",
        body_runs=[("深海墨蓝底 + 亮黄竖线，", 9.0, SIGNAL_YELLOW, True), ("用于每页底部 1 句话总结核心科学结论。", 9.0, SURFACE_WHITE, False)],
        dark=True, accent=SIGNAL_YELLOW,
    )

    # Quadrant 3 (Bottom-Left): Reusable Diagram Blocks, KPI Tiles & Target Progress Bar
    y3 = add_card(
        slide, q3_x, q3_y, qw, qh,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=OUC_COBALT, top_bar_h=0.055,
        title="流程模块卡 · 双风格 KPI 指标卡 · 达标进度条", badge="03 GRAPHICS",
        badge_fill=OUC_COBALT, header_fill=PAPER_BG, title_size=10.6,
    )
    # Dashed group with 2 linked flow nodes (expanded node height 0.72 in for generous inner clearance)
    add_rect(slide, q3_x + 0.16, y3 + 0.02, qw - 0.32, 0.86, fill=TINT_COBALT_SOFT, line=OUC_COBALT, line_pt=1.0, dash="dash")
    add_flow_node(slide, q3_x + 0.30, y3 + 0.09, 2.24, 0.72, "模块节点 A", "带顶部色条与步骤标", step_code="S1",
                  fill=SURFACE_WHITE, border=OUC_COBALT, accent_top=OUC_COBALT, title_pt=8.8, sub_pt=7.6)
    add_line_connector(slide, q3_x + 2.58, y3 + 0.45, q3_x + 3.40, y3 + 0.45, color=OUC_COBALT, width_pt=1.8, tail_type="triangle", tail_sz="sm")
    add_flow_node(slide, q3_x + 3.44, y3 + 0.09, 2.40, 0.72, "深色核心节点 B", "突出核心算法 / 融合层",
                  fill=ABYSS_INK, border=ABYSS_INK, accent_top=SIGNAL_YELLOW, title_color=SURFACE_WHITE, sub_color=ICE_CYAN, title_pt=8.8, sub_pt=7.6)

    # Dual Mini KPI Cards (Light + Dark, compact 0.88 in height)
    add_kpi_tile(slide, q3_x + 0.16, y3 + 0.96, 2.84, 0.88, "96.4%", "浅底 KPI 指标卡", "常规页面核心数值凸显", accent=OUC_COBALT, dark=False)
    add_kpi_tile(slide, q3_x + 3.16, y3 + 0.96, 2.86, 0.88, "+11.8%", "深底重点 KPI 指标卡", "首项主结论高对比展示", accent=OCEAN_CYAN, dark=True)

    # Target Progress Bar Strip (delivers the promised 达标进度条 component!)
    pbar_x, pbar_y, pbar_w = q3_x + 0.16, y3 + 1.96, qw - 0.32
    add_rect(slide, pbar_x, pbar_y, pbar_w, 0.26, fill=PAPER_BG, line=MUTED_BORDER, line_pt=0.85)
    add_rect(slide, pbar_x, pbar_y, pbar_w * 0.78, 0.26, fill=OUC_COBALT)
    add_text(slide, pbar_x + 0.10, pbar_y, pbar_w * 0.76, 0.26,
             text="达标进度条组件示例：当前完成度 78%（含右侧目标阈值线）",
             size_pt=8.0, color=SURFACE_WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0))
    thr_x = pbar_x + pbar_w * 0.88
    add_line_connector(slide, thr_x, pbar_y - 0.05, thr_x, pbar_y + 0.31, color=SIGNAL_YELLOW, width_pt=1.8, dash="dash")
    add_text(slide, thr_x + 0.06, pbar_y, pbar_w * 0.12 - 0.06, 0.26,
             text="目标线", size_pt=7.6, color=ABYSS_INK, bold=True, anchor=MSO_ANCHOR.MIDDLE, pad=(0.0, 0.0, 0.0, 0.0))

    # Quadrant 4 (Bottom-Right): Two Compact Academic Table Presets
    y4 = add_card(
        slide, q4_x, q4_y, qw, qh,
        fill=SURFACE_WHITE, border=MUTED_BORDER, top_bar=SIGNAL_YELLOW, top_bar_h=0.055,
        title="学术表格双范式（标准三线表 + 性能高亮表）", badge="04 TABLES",
        badge_fill=ABYSS_INK, badge_text_color=SIGNAL_YELLOW, header_fill=PAPER_BG, title_size=10.6,
    )
    half_tw = (qw - 0.44) / 2.0
    add_text(slide, q4_x + 0.16, y4 + 0.02, half_tw, 0.22, text="范式 A：标准学术三线表", size_pt=8.8, color=OUC_COBALT, bold=True)
    add_academic_table(
        slide, q4_x + 0.16, y4 + 0.28,
        col_widths=[0.88, 1.02, half_tw - 1.90],
        headers=["参数", "范围", "单位"],
        rows=[
            ["λ", "400-750", "nm"],
            ["DoLP", "0.0-1.0", "1"],
            ["r_eff", "2-100", "μm"],
            ["MAE", "0.030", "mg/L"],
        ],
        row_h=0.36, header_h=0.34, style="three_line",
        font_size=8.6, header_size=8.8,
    )

    t2_x = q4_x + 0.28 + half_tw
    add_text(slide, t2_x, y4 + 0.02, half_tw, 0.22, text="范式 B：深表头高亮对比表", size_pt=8.8, color=ABYSS_INK, bold=True)
    add_academic_table(
        slide, t2_x, y4 + 0.28,
        col_widths=[1.12, 0.88, half_tw - 2.00],
        headers=["方法", "OA%", "F1"],
        rows=[
            ["基线 A", "84.6", "0.83"],
            ["基线 B", "91.8", "0.91"],
            ["改进版", "94.3", "0.94"],
            ["本文", "96.4", "0.96"],
        ],
        row_h=0.36, header_h=0.34, style="modern",
        highlight_rows=[3], highlight_cells=[(3, 1)],
        font_size=8.6, header_size=8.8,
    )
