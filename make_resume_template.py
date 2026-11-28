# -*- coding: utf-8 -*-
"""生成《大二学生进组联系导师·简历模板》Word 文档。"""

import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# ---------- 主题 ----------
NAVY = RGBColor(0x1F, 0x38, 0x64)
DARK = RGBColor(0x26, 0x26, 0x26)
GRAY = RGBColor(0x59, 0x59, 0x59)
PLACEHOLDER = RGBColor(0x9E, 0x9E, 0x9E)
HEAD_FONT = "微软雅黑"
BODY_FONT = "宋体"
CONTENT_WIDTH = Cm(17.0)  # A4 21cm - 左右边距 2.0cm * 2


def style_run(run, size=10.5, bold=False, color=DARK, font=BODY_FONT, italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    # 中文字体必须单独指定 eastAsia，否则中文会回退到默认字体
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), font)
    rfonts.set(qn("w:hAnsi"), font)
    rfonts.set(qn("w:eastAsia"), font)
    return run


def add_rich(paragraph, text, size=10.5, bold=False, color=DARK, font=BODY_FONT):
    """按【…】切分，占位符用灰色斜体高亮，方便替换时一眼看到。"""
    for segment in re.split(r"(【[^】]*】)", text):
        if not segment:
            continue
        if segment.startswith("【"):
            style_run(paragraph.add_run(segment), size, bold, PLACEHOLDER, font, italic=True)
        else:
            style_run(paragraph.add_run(segment), size, bold, color, font)
    return paragraph


def para(doc, text="", size=10.5, bold=False, color=DARK, font=BODY_FONT,
         before=0, after=2, line=1.06, indent=0.0, hanging=0.0,
         align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.alignment = align
    if indent:
        pf.left_indent = Cm(indent)
    if hanging:
        pf.first_line_indent = Cm(-hanging)
    if text:
        add_rich(p, text, size, bold, color, font)
    return p


def bullet(doc, text, size=10.5, indent=0.62):
    p = para(doc, "", size=size, indent=indent, hanging=indent, after=1.5)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(indent))
    style_run(p.add_run("▪\t"), size, True, NAVY)
    add_rich(p, text, size)
    return p


def heading(doc, text, before=9, after=3, page_break=False):
    p = para(doc, "", before=before, after=after)
    if page_break:
        p.paragraph_format.page_break_before = True
    style_run(p.add_run(text), 11.5, True, NAVY, HEAD_FONT)
    ppr = p._element.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "1F3864")
    pbdr.append(bottom)
    ppr.append(pbdr)
    return p


def entry(doc, left, right, before=4, after=1):
    """条目标题行：左侧名称 + 右对齐的时间。"""
    p = para(doc, "", before=before, after=after)
    p.paragraph_format.tab_stops.add_tab_stop(CONTENT_WIDTH, WD_TAB_ALIGNMENT.RIGHT)
    add_rich(p, left, 10.5, True)
    style_run(p.add_run("\t"), 10.5, False, GRAY)
    add_rich(p, right, 9.5, False, GRAY)
    return p


def build():
    doc = Document()

    # 页面：A4，窄边距，保证简历压在一页内
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.5)
    section.bottom_margin = Cm(1.4)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    # ---------- 抬头 ----------
    p = para(doc, "【姓　名】", 22, True, NAVY, HEAD_FONT, after=2,
             align=WD_ALIGN_PARAGRAPH.CENTER)
    p.paragraph_format.line_spacing = 1.0
    para(doc, "申请加入课题组 · 计算机科学与技术 · 大二 · 每周可投入 15–20 小时",
         10, False, GRAY, after=3, align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc,
         "【138-0000-0000】 ｜ 【name@stu.xx.edu.cn】 ｜ 【github.com/yourname】",
         9.5, False, DARK, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ---------- 教育背景 ----------
    heading(doc, "教育背景", before=12)
    entry(doc, "【XX 大学】· 计算机科学与技术（本科）", "2024.09 – 2028.06（预计）", before=2)
    bullet(doc, "GPA：【3.7 / 4.0】　｜　专业排名：【12 / 150（前 8%）】　｜　已修学分：【82】")
    bullet(doc, "核心课程：数据结构【92】、计算机组成原理【88】、离散数学【90】、Python【95】")

    # ---------- 研究兴趣 ----------
    heading(doc, "研究兴趣与申请方向")
    bullet(doc, "意向课题组：【XXX 老师 · 方向 YYY】（了解渠道：课程 / 官网 / 学长推荐）")
    bullet(doc, "兴趣方向：【数据挖掘 / 机器学习系统 / 后端与分布式系统】，希望先从"
                "【数据整理、实验复现、基线对比】入手")
    bullet(doc, "已读老师【2024】年发表的《【论文题目】》，对【具体方法】感兴趣，"
                "并注意到【某个可改进点】")

    # ---------- 项目经历 ----------
    heading(doc, "项目经历")
    entry(doc, "新闻资讯 App 后端服务（个人项目）", "2025.03 – 2025.06", before=2)
    bullet(doc, "技术栈：Python、FastAPI、SQLAlchemy 2.0（异步）、MySQL、Redis、Git")
    bullet(doc, "独立完成 7 个 REST 接口（分类 / 列表分页 / 详情 / 相关推荐 / 注册 / 登录 / 用户信息），"
                "按 Router–CRUD–Schema 分层，统一 {code, message, data} 响应结构")
    bullet(doc, "Redis 按「分类 ID + 页码 + 页大小」维度缓存列表、分层 TTL 与未命中回填；"
                "AsyncSession 依赖统一管理事务提交与回滚")
    bullet(doc, "bcrypt 密码哈希 + 7 天 Token 持久化鉴权；四层全局异常处理把唯一键冲突转为业务提示")

    entry(doc, "【课程 / 竞赛项目名称】", "【2025.xx – 2025.xx】", before=6)
    bullet(doc, "【问题背景与你的角色：负责哪一部分、用了什么方法】")
    bullet(doc, "【结果与量化：如处理 X 万条数据 / 准确率 XX% / 覆盖 X 个模块】")

    # ---------- 专业技能 ----------
    heading(doc, "专业技能")
    bullet(doc, "编程语言：Python（熟练，可独立完成后端开发）、Java / C++（课程项目水平）、SQL")
    bullet(doc, "框架工具：FastAPI、SQLAlchemy、MySQL、Redis、Git、Linux 常用命令、Docker（了解）")
    bullet(doc, "数学与英语：线性代数【91】、概率论【89】；CET-4【550】，可读英文论文")

    # ---------- 竞赛与荣誉 ----------
    heading(doc, "竞赛与荣誉")
    bullet(doc, "【蓝桥杯 省二（2025）】　｜　【校级二等奖学金（2025）】　｜　"
                "【程序设计竞赛 三等奖】")

    # ---------- 自我评价 ----------
    heading(doc, "科研投入与自我评价")
    bullet(doc, "时间投入：每周可稳定投入【15–20】小时，寒暑假可【全职到实验室】；"
                "期望长期跟组【1.5–2 年】，不中途退出")
    bullet(doc, "工作习惯：愿从【数据标注、环境配置、实验复现】等基础工作做起，每周主动同步进展，"
                "遇到问题先自查再请教")
    bullet(doc, "【差异化优势：如自学完吴恩达 ML 课程并完成作业 / 概率论 89 分】")

    # ---------- 附页：说明 + 邮件模板 ----------
    heading(doc, "附：使用说明与联系导师邮件模板（投递前删除本页）", before=0, page_break=True)

    para(doc, "一、填写要点", 10.5, True, NAVY, HEAD_FONT, before=6, after=2)
    for text in [
        "严格一页。填完后若溢出，优先删「竞赛与荣誉」中较弱的一条，不要缩小字号。",
        "所有【】内为占位符，替换后请删除方括号；没有的内容直接整行删掉，不要留空。",
        "「研究兴趣」是导师最先看的部分：写清是哪位老师、哪个方向、读过哪篇论文，比堆砌课程成绩有效得多。",
        "大二没有科研经历很正常，用项目 + 课程成绩 + 时间投入证明「可培养、能坚持」，不要编造经历。",
        "投递用 PDF，文件名：姓名-专业-年级-申请方向.pdf；邮件正文不要只写「附件是简历」。",
    ]:
        bullet(doc, text, size=10)

    para(doc, "二、联系导师邮件模板", 10.5, True, NAVY, HEAD_FONT, before=8, after=2)
    para(doc, "主题：大二学生申请加入课题组｜XX 大学 计算机科学与技术 张三",
         10, True, DARK, after=2)
    para(doc, "X 老师：", 10, False, DARK, after=2)
    para(doc,
         "您好！我是 XX 大学计算机科学与技术专业 2024 级本科生张三，学号【XXX】。"
         "通过【课程《XXX》/ 学院官网 / 学长推荐】了解到您课题组在【XXX 方向】的研究，"
         "我认真阅读了您【2024 年】发表的《【论文题目】》，对其中【具体方法 / 结论】很感兴趣，"
         "也因此希望在本科阶段进入您的课题组学习。",
         10, False, DARK, after=3)
    para(doc,
         "目前我的情况是：【GPA 3.7/4.0，专业排名前 8%】；已修数据结构、计算机组成原理等课程，"
         "成绩均在【90】分以上。我具备【Python 后端开发】能力，独立完成了【新闻资讯 App 后端项目】，"
         "熟悉【MySQL / Redis / Git】；数学基础方面，【线性代数 91、概率论与数理统计 89】。"
         "我希望能从【数据整理、实验复现与基线对比】这类基础工作做起，在师兄师姐指导下逐步承担小课题。",
         10, False, DARK, after=3)
    para(doc,
         "时间上，我每周可投入【15–20】小时，寒暑假可以【全职到实验室】，希望能长期跟组【1.5–2 年】。"
         "随信附上我的简历（PDF），如需要成绩单或代码仓库链接，我可以随时提供。"
         "恳请您拨冗回复，也期待有机会当面向您请教。",
         10, False, DARK, after=3)
    para(doc, "祝好！", 10, False, DARK, after=1)
    for text in ["张三", "【手机】｜【邮箱】｜【GitHub】", "【2025】年【X】月【X】日"]:
        p = para(doc, text, 10, False, GRAY, after=0)

    para(doc, "三、发送建议", 10.5, True, NAVY, HEAD_FONT, before=8, after=2)
    for text in [
        "工作日 9:00–17:00 发送，用学校邮箱（.edu.cn），比私人邮箱更可信。",
        "一次只联系一位老师，不要群发或抄送多个课题组。",
        "5–7 天未回复可礼貌跟进一次；仍无回复再联系下一位，不必焦虑。",
    ]:
        bullet(doc, text, size=10)

    out = "大二学生进组联系导师-简历模板.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    print(build())
