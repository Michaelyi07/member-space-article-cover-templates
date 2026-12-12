# -*- coding: utf-8 -*-
"""content.py — 图文文章封面与配图模板 单一内容正源。

订单原词逐字保留（E233）：会员空间平台 / 平台动态 / 会员故事 / 活动预告 /
资源快讯 / 创始人播客 / 首图 / 次图 / 分隔条 / 小标题条 / 引用块 / 数据卡片 /
步骤图 / 结尾关注引导卡 / 蒙版占位。
全部文案虚构；二维码为占位框（非真实码）；无客户名、无真实品牌/人名。
"""
from __future__ import annotations

# ---------------------------------------------------------------- 基础规范
LABEL = "会员空间平台"                       # 占位文字标「会员空间平台」（订单原文）
PALETTE = {                                  # 视觉沿用上线物料基础规范（订单原色值）
    "navy":   "#1F2A44",   # 主色
    "cream":  "#E8DCC8",   # 辅色
    "accent": "#E4572E",   # 强调色
}
# 派生色（同族深浅，仅用于栏目区分，不替代三主色断言）
PALETTE.update({
    "navy_deep":    "#141C30",   # 主色加深（居中版式遮罩/播客底）
    "navy_t25":     "#3E4C6E",   # 主色减淡（活动预告）
    "cream_dark":   "#8A7B5C",   # 辅色加深（资源快讯）
    "accent_deep":  "#B23A1D",   # 强调色加深（会员故事）
    "ink":          "#2B2B2B",   # 正文黑
    "paper":        "#FFFFFF",
    "line":         "#D8D2C4",   # 浅分隔线（cream 系）
})

FONT_FAMILY = "Noto Sans SC"                 # 可商用开源中文黑体（SIL OFL 1.1）
FONT_FILES = {
    400: "assets/fonts/NotoSansSC-400.ttf",
    500: "assets/fonts/NotoSansSC-500.ttf",
    700: "assets/fonts/NotoSansSC-700.ttf",
}
FONT_LICENSE = "SIL Open Font License 1.1（可商用）"

# ---------------------------------------------------------------- 栏目体系（5 个，订单原文）
COLUMNS = [
    # key, 名称（逐字）, 次图栏目名（≤4字约束）, 标识色, 图形记号类型
    {"key": "platform_news",     "name": "平台动态",   "short": "动态", "color": "#1F2A44", "motif": "bars"},
    {"key": "member_stories",    "name": "会员故事",   "short": "故事", "color": "#B23A1D", "motif": "quote"},
    {"key": "event_preview",     "name": "活动预告",   "short": "活动", "color": "#3E4C6E", "motif": "calendar"},
    {"key": "resource_bulletin", "name": "资源快讯",   "short": "快讯", "color": "#8A7B5C", "motif": "arrow"},
    {"key": "founder_podcast",   "name": "创始人播客", "short": "播客", "color": "#141C30", "motif": "waves"},
]

# ---------------------------------------------------------------- 尺寸规格（订单原文）
HERO_W, HERO_H = 900, 383
HERO_TITLE_MAX = 16                          # 标题区不超过 16 字
SECONDARY_W, SECONDARY_H = 200, 200
SECONDARY_NAME_MAX = 4                       # 次图只放图标与不超过 4 字的栏目名
DIVIDER_W, DIVIDER_H = 1080, 120
CTA_W, CTA_H = 1080, 600
HERO_LAYOUTS = ["left-text-right-image", "centered"]
STEP_VARIANTS = [3, 4, 5]

# ---------------------------------------------------------------- 文案（虚构示例）
SAMPLE_TITLES = {   # 每栏目 1 条示例标题，均 ≤16 字
    "platform_news":     "会员数据中台本月上线试运行",
    "member_stories":    "一家会员企业的资源对接实录",
    "event_preview":     "十二月产业闭门会报名开启",
    "resource_bulletin": "本周新增十二条合作需求",
    "founder_podcast":   "对谈：从场地到产业连接",
}
SAMPLE_QUOTES = [
    {"text": "真正的连接，是把需求放到台面上，让合适的人彼此找到。",
     "by": "会员企业 A（虚构）"},
    {"text": "平台的价值不在场地大小，而在每一次对接的成效率。",
     "by": "会员企业 B（虚构）"},
]
SAMPLE_DATA = [
    {"number": "128",      "caption": "本月新增合作需求（虚构示例）"},
    {"number": "96%",      "caption": "对接需求三日响应率（虚构示例）"},
]
SAMPLE_STEPS = {
    3: ["提交对接需求", "管家匹配资源", "确认对接结果"],
    4: ["登记企业档案", "提出合作方向", "匹配候选伙伴", "跟进落地进度"],
    5: ["提交需求", "需求澄清", "资源匹配", "双方洽谈", "结果归档"],
}
CTA_TEXT = "关注「会员空间平台」\n每周三篇行业资讯与会员动态"
QR_NOTE = "二维码占位"
