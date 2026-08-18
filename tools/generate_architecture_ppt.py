# ruff: noqa: E501

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "AI测评榜单服务项目架构设计.pptx"

NAVY = RGBColor(14, 39, 73)
BLUE = RGBColor(26, 96, 168)
CYAN = RGBColor(32, 151, 190)
GREEN = RGBColor(45, 145, 106)
ORANGE = RGBColor(221, 137, 55)
RED = RGBColor(186, 67, 67)
LIGHT_BLUE = RGBColor(230, 240, 250)
LIGHT_CYAN = RGBColor(229, 246, 249)
LIGHT_GREEN = RGBColor(231, 246, 239)
LIGHT_ORANGE = RGBColor(251, 241, 228)
LIGHT_GRAY = RGBColor(244, 247, 250)
MID_GRAY = RGBColor(105, 119, 135)
DARK = RGBColor(32, 43, 56)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(202, 211, 220)

FONT = "Microsoft YaHei"
SLIDE_W = 13.333
SLIDE_H = 7.5


def set_background(slide, color=WHITE):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    *,
    size=16,
    color=DARK,
    bold=False,
    align=PP_ALIGN.LEFT,
    valign=MSO_ANCHOR.MIDDLE,
    margin=0.06,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = align
    run = paragraph.runs[0]
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_multiline(
    slide,
    x,
    y,
    w,
    h,
    lines,
    *,
    size=13,
    color=DARK,
    bullet=False,
    spacing=4,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.05)
    frame.margin_bottom = Inches(0.05)
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"• {line}" if bullet else line
        paragraph.space_after = Pt(spacing)
        for run in paragraph.runs:
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.color.rgb = color
    return box


def add_box(
    slide,
    x,
    y,
    w,
    h,
    text,
    *,
    fill=LIGHT_BLUE,
    line=BLUE,
    text_color=DARK,
    size=14,
    bold=False,
    radius=True,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(1)
    frame = shape.text_frame
    frame.clear()
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.04)
    frame.margin_bottom = Inches(0.04)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = PP_ALIGN.CENTER
    run = paragraph.runs[0]
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = text_color
    return shape


def add_chevron(slide, x, y, w=0.35, h=0.45, color=BLUE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.CHEVRON, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_header(slide, title, subtitle=None, section=None):
    add_text(slide, 0.6, 0.22, 10.7, 0.48, title, size=24, color=NAVY, bold=True)
    if subtitle:
        add_text(slide, 0.62, 0.72, 11.4, 0.28, subtitle, size=10.5, color=MID_GRAY)
    if section:
        add_box(
            slide,
            11.65,
            0.27,
            1.05,
            0.34,
            section,
            fill=NAVY,
            line=NAVY,
            text_color=WHITE,
            size=10,
            bold=True,
        )
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.05), Inches(12.1), Inches(0.025)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()


def add_footer(slide, page):
    add_text(
        slide,
        0.62,
        7.14,
        5.0,
        0.18,
        "BankBench｜AI测评榜单服务架构设计",
        size=8,
        color=MID_GRAY,
    )
    add_text(
        slide,
        12.15,
        7.14,
        0.5,
        0.18,
        str(page),
        size=8,
        color=MID_GRAY,
        align=PP_ALIGN.RIGHT,
    )


def add_card(slide, x, y, w, h, title, body, color=BLUE, light=LIGHT_BLUE):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = light
    shape.line.color.rgb = BORDER
    add_text(slide, x + 0.18, y + 0.12, w - 0.36, 0.34, title, size=14, color=color, bold=True)
    add_multiline(
        slide,
        x + 0.15,
        y + 0.53,
        w - 0.3,
        h - 0.62,
        body,
        size=10.5,
        color=DARK,
        bullet=True,
        spacing=2,
    )


def add_layer(slide, y, title, items, color, light):
    add_box(
        slide,
        0.75,
        y,
        1.35,
        0.62,
        title,
        fill=color,
        line=color,
        text_color=WHITE,
        size=12,
        bold=True,
    )
    item_w = 9.85 / len(items)
    for index, item in enumerate(items):
        add_box(
            slide,
            2.35 + index * item_w,
            y,
            item_w - 0.12,
            0.62,
            item,
            fill=light,
            line=color,
            size=11,
            bold=True,
        )


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    # 1. 封面
    slide = prs.slides.add_slide(blank)
    set_background(slide, NAVY)
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.35), Inches(0.12), Inches(3.5)
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = CYAN
    accent.line.fill.background()
    add_text(
        slide,
        1.15,
        1.42,
        10.8,
        0.85,
        "AI测评榜单服务项目架构设计",
        size=30,
        color=WHITE,
        bold=True,
    )
    add_text(
        slide,
        1.18,
        2.38,
        8.8,
        0.45,
        "BankBench｜银行 AI 测评中心英雄榜单平台",
        size=17,
        color=RGBColor(185, 218, 239),
    )
    add_box(
        slide,
        1.18,
        3.35,
        2.45,
        0.52,
        "轻量化",
        fill=RGBColor(28, 68, 109),
        line=CYAN,
        text_color=WHITE,
        bold=True,
    )
    add_box(
        slide,
        3.85,
        3.35,
        2.45,
        0.52,
        "可插拔",
        fill=RGBColor(28, 68, 109),
        line=CYAN,
        text_color=WHITE,
        bold=True,
    )
    add_box(
        slide,
        6.52,
        3.35,
        2.45,
        0.52,
        "多数据库",
        fill=RGBColor(28, 68, 109),
        line=CYAN,
        text_color=WHITE,
        bold=True,
    )
    add_text(slide, 1.18, 5.65, 5.0, 0.32, "架构版本：V1.0", size=11, color=WHITE)
    add_text(slide, 1.18, 6.05, 5.0, 0.32, "日期：2026年8月", size=11, color=WHITE)

    # 2. 目录
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "目录", "从现状出发，形成可落地的目标架构与实施路径", "总览")
    agenda = [
        ("01", "架构现状", "应用架构｜技术架构"),
        ("02", "目标架构", "应用架构｜技术架构｜安全设计｜部署架构"),
        ("03", "实施路径", "阶段目标｜交付物｜验收门槛"),
    ]
    for index, (number, title, desc) in enumerate(agenda):
        y = 1.55 + index * 1.65
        add_box(
            slide,
            0.9,
            y,
            1.0,
            0.82,
            number,
            fill=NAVY,
            line=NAVY,
            text_color=WHITE,
            size=20,
            bold=True,
        )
        add_text(slide, 2.2, y, 3.0, 0.4, title, size=18, color=NAVY, bold=True)
        add_text(slide, 2.2, y + 0.45, 7.5, 0.3, desc, size=12, color=MID_GRAY)
        if index < 2:
            line = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(2.2),
                Inches(y + 1.05),
                Inches(9.4),
                Inches(0.015),
            )
            line.fill.solid()
            line.fill.fore_color.rgb = BORDER
            line.line.fill.background()
    add_footer(slide, 2)

    # 3. 架构现状
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "1. 架构现状", "已形成可运行的轻量化 MVP，核心 API 与三类数据库均完成验证", "现状")
    cards = [
        ("5", "公开查询接口", "首页、场景、能力、任务列表、模型榜单"),
        ("12+", "内部管理接口", "批量导入、软删除、动态扩展"),
        ("3", "数据库方言", "SQLite / MySQL / PostgreSQL"),
        ("21", "初始业务表", "动态扩展后自动增加物理榜单表"),
    ]
    for index, (number, title, desc) in enumerate(cards):
        x = 0.72 + index * 3.08
        add_box(slide, x, 1.35, 2.75, 1.1, number, fill=NAVY, line=NAVY, text_color=WHITE, size=26, bold=True)
        add_text(slide, x, 2.52, 2.75, 0.3, title, size=13, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, x, 2.86, 2.75, 0.5, desc, size=9.5, color=MID_GRAY, align=PP_ALIGN.CENTER)
    add_card(
        slide,
        0.75,
        3.75,
        3.75,
        2.5,
        "已具备",
        ["模块化单体骨架", "统一响应与参数校验", "管理员数据导入与审计", "跨数据库初始化脚本"],
        GREEN,
        LIGHT_GREEN,
    )
    add_card(
        slide,
        4.78,
        3.75,
        3.75,
        2.5,
        "当前约束",
        ["SQLite 单进程适合测试", "静态 Token 仅限开发", "缓存与迁移能力尚未生产化", "动态表扩展需受控"],
        ORANGE,
        LIGHT_ORANGE,
    )
    add_card(
        slide,
        8.56,
        3.75,
        3.98,
        2.5,
        "演进重点",
        ["接入统一身份认证", "选择生产数据库并高可用部署", "补齐可观测与发布流水线", "完成备份恢复与容灾演练"],
        BLUE,
        LIGHT_BLUE,
    )
    add_footer(slide, 3)

    # 4. 现状应用架构
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "1.1 现状应用架构", "前台只读展示、后台超级管理员导入，业务集中在一个模块化服务中", "现状")
    add_box(slide, 0.65, 1.55, 1.75, 0.75, "榜单前端\n英雄榜单页面", fill=LIGHT_CYAN, line=CYAN, bold=True)
    add_box(slide, 0.65, 3.05, 1.75, 0.75, "超级管理员\n内部导入程序", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_chevron(slide, 2.6, 1.7)
    add_chevron(slide, 2.6, 3.2, color=ORANGE)
    add_box(slide, 3.15, 1.3, 2.05, 1.1, "公开 API /v1\n只读查询", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_box(slide, 3.15, 2.9, 2.05, 1.1, "内部 API /v2\n认证 + 写操作", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_chevron(slide, 5.4, 2.1, color=NAVY)
    add_box(slide, 5.95, 1.3, 2.2, 2.7, "FastAPI 模块化单体\n\nOverview\nScenarios\nCapabilities\nModel Tasks\nAudit", fill=LIGHT_GREEN, line=GREEN, bold=True)
    add_chevron(slide, 8.35, 2.1, color=NAVY)
    add_box(slide, 8.9, 1.3, 1.7, 2.7, "SQLAlchemy\nRepository\n\n事务\n软删除\n排序\n动态建表", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_chevron(slide, 10.8, 2.1, color=NAVY)
    add_box(slide, 11.3, 1.3, 1.35, 0.7, "SQLite", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_box(slide, 11.3, 2.2, 1.35, 0.7, "MySQL", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_box(slide, 11.3, 3.1, 1.35, 0.7, "PostgreSQL", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_card(slide, 1.05, 4.75, 3.35, 1.55, "架构特点", ["部署单元少", "交付速度快", "适合 MVP 与试点"], GREEN, LIGHT_GREEN)
    add_card(slide, 4.98, 4.75, 3.35, 1.55, "数据特点", ["不同能力独立表结构", "场景/任务一榜一表", "榜单实时排序"], BLUE, LIGHT_BLUE)
    add_card(slide, 8.9, 4.75, 3.35, 1.55, "现状风险", ["静态认证", "单节点", "运维能力不足"], ORANGE, LIGHT_ORANGE)
    add_footer(slide, 4)

    # 5. 现状技术架构
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "1.2 现状技术架构", "Python 3.12 技术栈已完成三数据库可运行验证", "现状")
    layers = [
        ("接口层", ["FastAPI", "OpenAPI / Swagger", "Pydantic 2"], BLUE, LIGHT_BLUE),
        ("业务层", ["Service", "领域校验", "统一异常"], GREEN, LIGHT_GREEN),
        ("数据层", ["SQLAlchemy 2.0", "Repository", "方言适配"], CYAN, LIGHT_CYAN),
        ("数据库", ["SQLite 3", "MySQL 8.0", "PostgreSQL 14+"], ORANGE, LIGHT_ORANGE),
        ("工程质量", ["pytest", "Ruff", "mypy", "示例验证脚本"], NAVY, LIGHT_GRAY),
    ]
    for index, (title, items, color, light) in enumerate(layers):
        add_layer(slide, 1.35 + index * 1.03, title, items, color, light)
    add_text(
        slide,
        0.78,
        6.55,
        11.8,
        0.32,
        "技术判断：同步 SQLAlchemy 足以支撑初期规模；生产化重点不是异步改造，而是认证、迁移、高可用与可观测。",
        size=11,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, 5)

    # 6. 目标架构原则
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2. 目标架构", "保持轻量化内核，按需插入生产能力，避免过早微服务化", "目标")
    principles = [
        ("P1", "模块化单体优先", ["一个部署单元", "清晰领域边界", "未来可拆分"]),
        ("P2", "配置驱动切换", ["统一 DATABASE_URL", "方言差异隔离", "契约测试兜底"]),
        ("P3", "生产能力可插拔", ["认证 Provider", "缓存 Provider", "存储 Adapter"]),
        ("P4", "安全默认开启", ["最小权限", "全链路审计", "敏感信息不落日志"]),
        ("P5", "可运维可演进", ["版本化迁移", "指标与日志", "备份恢复演练"]),
    ]
    for index, (number, title, body) in enumerate(principles):
        x = 0.62 + index * 2.53
        add_box(slide, x, 1.45, 2.22, 0.55, number, fill=NAVY, line=NAVY, text_color=WHITE, bold=True)
        add_text(slide, x, 2.12, 2.22, 0.42, title, size=14, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
        add_multiline(slide, x + 0.12, 2.65, 1.98, 1.45, body, size=10.5, bullet=True)
    add_box(slide, 0.85, 4.6, 11.65, 1.2, "目标状态", fill=LIGHT_BLUE, line=BLUE, size=15, bold=True)
    add_text(
        slide,
        1.12,
        5.03,
        11.1,
        0.48,
        "统一入口 + 双 API 域 + 模块化业务服务 + 可插拔基础设施 + 高可用数据库 + 全链路安全与可观测",
        size=16,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, 6)

    # 7. 目标应用架构图
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2.1 目标应用架构｜关键图 1", "围绕四类榜单域构建模块化单体，公共查询与内部管理隔离", "目标")
    add_box(slide, 0.55, 1.4, 1.55, 0.66, "榜单用户", fill=LIGHT_CYAN, line=CYAN, bold=True)
    add_box(slide, 0.55, 2.35, 1.55, 0.66, "超级管理员", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_box(slide, 0.55, 3.3, 1.55, 0.66, "内部导入任务", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_chevron(slide, 2.25, 2.25, color=NAVY)
    add_box(slide, 2.75, 1.35, 1.7, 2.7, "统一接入\n\nAPI Gateway\n路由 / 限流\nTLS / WAF\nRequest-ID", fill=NAVY, line=NAVY, text_color=WHITE, bold=True)
    add_chevron(slide, 4.65, 2.25, color=NAVY)
    add_box(slide, 5.15, 1.35, 1.65, 1.05, "公共查询域\n/backend/v1", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_box(slide, 5.15, 2.95, 1.65, 1.05, "内部管理域\n/backend/v2", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_chevron(slide, 7.0, 2.25, color=NAVY)
    modules = [
        ("首页域", 7.55, 1.25, BLUE, LIGHT_BLUE),
        ("场景榜单域", 9.25, 1.25, GREEN, LIGHT_GREEN),
        ("能力榜单域", 7.55, 2.35, CYAN, LIGHT_CYAN),
        ("模型榜单域", 9.25, 2.35, ORANGE, LIGHT_ORANGE),
        ("审计与幂等", 7.55, 3.45, NAVY, LIGHT_GRAY),
        ("配置与扩展", 9.25, 3.45, MID_GRAY, LIGHT_GRAY),
    ]
    for text, x, y, color, light in modules:
        add_box(slide, x, y, 1.45, 0.72, text, fill=light, line=color, bold=True, size=11.5)
    add_chevron(slide, 10.95, 2.25, color=NAVY)
    add_box(slide, 11.45, 1.25, 1.35, 0.72, "认证插件", fill=LIGHT_GREEN, line=GREEN, bold=True)
    add_box(slide, 11.45, 2.2, 1.35, 0.72, "缓存插件", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_box(slide, 11.45, 3.15, 1.35, 0.72, "数据库适配", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_card(slide, 0.75, 4.7, 3.6, 1.48, "边界规则", ["Router 不直连数据库", "Service 承担事务与业务规则"], BLUE, LIGHT_BLUE)
    add_card(slide, 4.82, 4.7, 3.6, 1.48, "扩展规则", ["能力结构固定白名单", "动态表名仅由数据库 ID 生成"], GREEN, LIGHT_GREEN)
    add_card(slide, 8.88, 4.7, 3.6, 1.48, "演进规则", ["优先模块内扩展", "达到独立扩缩容需求后再拆服务"], ORANGE, LIGHT_ORANGE)
    add_footer(slide, 7)

    # 8. 目标技术架构图
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2.2 目标技术架构｜关键图 2", "技术栈保持稳定，新增能力通过标准组件与 Provider 接入", "目标")
    tech_rows = [
        ("接入", ["Nginx / API Gateway", "TLS", "WAF", "限流"], NAVY, LIGHT_GRAY),
        ("Web", ["Python 3.12", "FastAPI", "Uvicorn", "Pydantic 2"], BLUE, LIGHT_BLUE),
        ("应用", ["Service", "Repository Protocol", "Auth Provider", "Cache Provider"], GREEN, LIGHT_GREEN),
        ("数据", ["SQLAlchemy 2.0", "Alembic", "连接池", "方言适配器"], CYAN, LIGHT_CYAN),
        ("存储", ["PostgreSQL（推荐）", "MySQL（备选）", "Redis（可选）", "对象存储/备份"], ORANGE, LIGHT_ORANGE),
        ("工程", ["pytest", "Ruff + mypy", "CI/CD", "镜像扫描"], RED, RGBColor(250, 235, 235)),
        ("观测", ["JSON 日志", "Metrics", "Tracing", "告警平台"], MID_GRAY, LIGHT_GRAY),
    ]
    for index, (title, items, color, light) in enumerate(tech_rows):
        y = 1.25 + index * 0.78
        add_box(slide, 0.68, y, 1.2, 0.5, title, fill=color, line=color, text_color=WHITE, size=11, bold=True)
        width = 10.25 / len(items)
        for item_index, item in enumerate(items):
            add_box(
                slide,
                2.15 + item_index * width,
                y,
                width - 0.1,
                0.5,
                item,
                fill=light,
                line=color,
                size=10.5,
                bold=True,
            )
    add_text(
        slide,
        0.75,
        6.78,
        11.9,
        0.24,
        "生产数据库建议：默认选择 PostgreSQL；如组织已有统一 MySQL 运维体系，可保持 MySQL，API 与业务代码无需变化。",
        size=10.5,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, 8)

    # 9. 应用系统架构设计图
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2.2 应用系统架构设计图｜关键图 3", "按职责分层，依赖方向自上而下，基础设施通过接口反向注入", "目标")
    architecture_layers = [
        ("接入层", ["榜单 Web", "内部导入", "API Gateway"], NAVY, LIGHT_GRAY),
        ("接口层", ["v1 Router", "v2 Router", "Schema 校验", "统一响应"], BLUE, LIGHT_BLUE),
        ("应用层", ["Query Service", "Admin Service", "事务编排", "幂等处理"], GREEN, LIGHT_GREEN),
        ("领域层", ["首页", "场景", "能力", "模型任务", "审计"], CYAN, LIGHT_CYAN),
        ("数据访问层", ["Repository", "动态表工厂", "排序策略", "软删除"], ORANGE, LIGHT_ORANGE),
        ("基础设施层", ["DB Adapter", "Auth Provider", "Cache Provider", "日志/监控"], MID_GRAY, LIGHT_GRAY),
    ]
    for index, (title, items, color, light) in enumerate(architecture_layers):
        add_layer(slide, 1.28 + index * 0.88, title, items, color, light)
    add_box(
        slide,
        11.75,
        1.28,
        0.8,
        4.98,
        "依赖\n方向\n\n↓\n\n接口\n注入\n\n↑",
        fill=NAVY,
        line=NAVY,
        text_color=WHITE,
        size=11,
        bold=True,
    )
    add_text(
        slide,
        0.8,
        6.68,
        10.75,
        0.25,
        "核心约束：领域逻辑不感知具体数据库；数据库、认证、缓存均可替换。",
        size=11,
        color=NAVY,
        bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_footer(slide, 9)

    # 10. 安全设计
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2.3 安全设计", "覆盖身份、接口、数据、运行与研发五个层面", "目标")
    security = [
        ("身份与权限", ["内部 IdP / JWT", "SUPER_ADMIN 角色", "短期令牌与密钥轮换"], BLUE, LIGHT_BLUE),
        ("接口安全", ["TLS + WAF", "限流与请求体限制", "参数白名单与幂等 Key"], GREEN, LIGHT_GREEN),
        ("数据安全", ["最小数据库权限", "传输/存储加密", "软删除与备份恢复"], CYAN, LIGHT_CYAN),
        ("审计追踪", ["操作人 + Request-ID", "删除前快照", "日志不记录令牌和密码"], ORANGE, LIGHT_ORANGE),
        ("研发安全", ["依赖与镜像扫描", "SAST / Secret Scan", "发布审批与回滚"], RED, RGBColor(250, 235, 235)),
        ("动态表防护", ["表名仅由 ID 生成", "排序字段白名单", "DDL 管理锁与补偿"], NAVY, LIGHT_GRAY),
    ]
    for index, (title, body, color, light) in enumerate(security):
        x = 0.72 + (index % 3) * 4.16
        y = 1.35 + (index // 3) * 2.55
        add_card(slide, x, y, 3.8, 2.12, title, body, color, light)
    add_box(
        slide,
        1.35,
        6.37,
        10.65,
        0.45,
        "安全基线：公开接口最小暴露｜内部接口强认证｜所有写操作可追溯｜生产禁用静态 Token",
        fill=NAVY,
        line=NAVY,
        text_color=WHITE,
        size=11,
        bold=True,
    )
    add_footer(slide, 10)

    # 11. 部署架构
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "2.4 部署架构", "分区部署、双实例应用、数据库高可用，初期仍可按轻量模式缩减", "目标")
    add_box(slide, 0.55, 1.55, 1.25, 0.65, "用户浏览器", fill=LIGHT_CYAN, line=CYAN, bold=True)
    add_box(slide, 0.55, 3.1, 1.25, 0.65, "内部管理员", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_chevron(slide, 2.0, 2.25, color=NAVY)
    add_box(slide, 2.5, 1.3, 1.65, 2.8, "接入区\n\n负载均衡\nAPI Gateway\nTLS / WAF\n访问控制", fill=NAVY, line=NAVY, text_color=WHITE, bold=True)
    add_chevron(slide, 4.35, 2.25, color=NAVY)
    add_box(slide, 4.85, 1.3, 2.2, 1.1, "应用实例 A\nFastAPI / Uvicorn", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_box(slide, 4.85, 3.0, 2.2, 1.1, "应用实例 B\nFastAPI / Uvicorn", fill=LIGHT_BLUE, line=BLUE, bold=True)
    add_chevron(slide, 7.25, 2.25, color=NAVY)
    add_box(slide, 7.75, 1.2, 1.75, 1.0, "Redis\n可选缓存", fill=LIGHT_GREEN, line=GREEN, bold=True)
    add_box(slide, 7.75, 3.0, 1.75, 1.0, "日志 / 指标\n观测平台", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_chevron(slide, 9.7, 2.25, color=NAVY)
    add_box(slide, 10.2, 1.2, 2.25, 1.0, "主数据库\nPostgreSQL / MySQL", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_box(slide, 10.2, 2.6, 2.25, 1.0, "备库 / 只读副本\n高可用切换", fill=LIGHT_ORANGE, line=ORANGE, bold=True)
    add_box(slide, 10.2, 4.0, 2.25, 1.0, "备份存储\n定期恢复演练", fill=LIGHT_GRAY, line=MID_GRAY, bold=True)
    add_card(slide, 0.75, 5.15, 3.65, 1.25, "测试环境", ["SQLite + 单实例", "最小资源快速交付"], GREEN, LIGHT_GREEN)
    add_card(slide, 4.82, 5.15, 3.65, 1.25, "试点环境", ["MySQL/PostgreSQL + 单实例", "接入日志、备份与认证"], BLUE, LIGHT_BLUE)
    add_card(slide, 8.88, 5.15, 3.65, 1.25, "生产环境", ["双实例 + 高可用数据库", "网关、监控、容灾齐备"], ORANGE, LIGHT_ORANGE)
    add_footer(slide, 11)

    # 12. 实施路径
    slide = prs.slides.add_slide(blank)
    set_background(slide)
    add_header(slide, "3. 实施路径", "按风险递增逐阶段交付，每阶段均设置可验证的进入门槛", "实施")
    phases = [
        ("阶段 1｜MVP", "已完成", ["Python/FastAPI 骨架", "SQLite 与核心接口", "三数据库脚本", "自动化测试"], GREEN, LIGHT_GREEN),
        ("阶段 2｜试点", "下一步", ["确定生产数据库", "接入 JWT / IdP", "Alembic 迁移", "CI/CD 与观测"], BLUE, LIGHT_BLUE),
        ("阶段 3｜生产", "上线前", ["高可用部署", "TLS/WAF/限流", "压测与安全测试", "备份恢复演练"], ORANGE, LIGHT_ORANGE),
        ("阶段 4｜演进", "按需", ["Redis 多实例缓存", "数据归档", "模块独立扩缩容", "必要时服务拆分"], NAVY, LIGHT_GRAY),
    ]
    for index, (title, state, body, color, light) in enumerate(phases):
        x = 0.58 + index * 3.15
        add_box(slide, x, 1.4, 2.75, 0.62, title, fill=color, line=color, text_color=WHITE, bold=True, size=13)
        add_box(slide, x + 0.75, 2.2, 1.25, 0.36, state, fill=light, line=color, text_color=color, size=10, bold=True)
        add_multiline(slide, x + 0.18, 2.75, 2.4, 2.05, body, size=11, bullet=True, spacing=5)
        if index < 3:
            add_chevron(slide, x + 2.83, 1.5, w=0.25, h=0.4, color=MID_GRAY)
    add_box(
        slide,
        0.85,
        5.35,
        11.65,
        0.48,
        "生产准入门槛",
        fill=NAVY,
        line=NAVY,
        text_color=WHITE,
        bold=True,
    )
    gates = ["契约测试通过", "P95 ≤ 300ms", "安全无阻断项", "备份恢复通过", "正式认证接入"]
    for index, gate in enumerate(gates):
        add_box(
            slide,
            0.85 + index * 2.35,
            5.98,
            2.1,
            0.55,
            gate,
            fill=LIGHT_BLUE,
            line=BLUE,
            size=10.5,
            bold=True,
        )
    add_footer(slide, 12)

    # 13. 总结
    slide = prs.slides.add_slide(blank)
    set_background(slide, NAVY)
    add_text(slide, 0.8, 0.72, 5.5, 0.55, "架构结论", size=26, color=WHITE, bold=True)
    conclusions = [
        ("保持轻量", "继续采用模块化单体，不为“架构先进”过早拆分微服务"),
        ("生产补强", "优先补齐认证、迁移、观测、高可用与备份恢复"),
        ("数据库可选", "PostgreSQL 推荐、MySQL 备选，SQLite 保留开发测试"),
        ("安全内建", "内部接口强认证、动态 SQL 白名单、全量操作审计"),
    ]
    for index, (title, body) in enumerate(conclusions):
        y = 1.55 + index * 1.1
        add_box(
            slide,
            0.85,
            y,
            1.6,
            0.65,
            title,
            fill=CYAN if index == 0 else RGBColor(31, 68, 106),
            line=CYAN,
            text_color=WHITE,
            bold=True,
        )
        add_text(slide, 2.75, y, 8.8, 0.65, body, size=15, color=WHITE, bold=index == 0)
    add_box(
        slide,
        0.85,
        6.2,
        11.55,
        0.65,
        "建议决策：进入试点阶段，确定生产数据库与统一身份认证接入方案",
        fill=WHITE,
        line=WHITE,
        text_color=NAVY,
        size=16,
        bold=True,
    )

    return prs


def main():
    presentation = build_presentation()
    presentation.save(OUTPUT)
    print(f"Generated {OUTPUT} with {len(presentation.slides)} slides")


if __name__ == "__main__":
    main()
