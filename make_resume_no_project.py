# -*- coding: utf-8 -*-
"""生成《大二学生进组联系导师·简历模板（无项目经历 / 课程 + 自学版）》。"""

import re

from docx import Document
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
    """按【…】切分，占位符灰色斜体，方便替换时一眼看到。"""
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
    para(doc, "【138-0000-0000】 ｜ 【name@stu.xx.edu.cn】 ｜ 【github.com/yourname】",
         9.5, False, DARK, after=2, align=WD_ALIGN_PARAGRAPH.CENTER)

    # ---------- 教育背景 ----------
    heading(doc, "教育背景", before=12)
    entry(doc, "【XX 大学】· 计算机科学与技术（本科）", "2024.09 – 2028.06（预计）", before=2)
    bullet(doc, "GPA：【3.7 / 4.0】　｜　专业排名：【12 / 150（前 8%）】　｜　"
                "在修：操作系统、数据库")

    # ---------- 研究兴趣 ----------
    heading(doc, "研究兴趣与申请方向")
    bullet(doc, "意向课题组：【XXX 老师 · 方向 YYY】（了解渠道：课程 / 官网 / 学长推荐）")
    bullet(doc, "兴趣方向：【数据挖掘 / 机器学习系统 / 后端与分布式系统】，希望先从"
                "【数据整理、实验复现、基线对比】入手")
    bullet(doc, "已读老师【2024】年发表的《【论文题目】》，对【具体方法】感兴趣，"
                "并注意到【某个可改进点】")

    # ---------- 相关课程 ----------
    heading(doc, "与申请方向相关的课程")
    bullet(doc, "数据结构与算法【92】：完成【8】个课程实验，课设用【C++】实现【最短路径可视化】")
    bullet(doc, "概率论【89】、线性代数【91】：能手写【线性回归 / 逻辑回归的梯度下降】")
    bullet(doc, "Python 程序设计【95】：实验完成【公开数据抓取、清洗与可视化统计】")
    bullet(doc, "计算机组成原理【88】：完成【单周期 CPU / 汇编实验】，理解【程序的硬件执行过程】")

    # ---------- 自主学习 ----------
    heading(doc, "自主学习经历")
    entry(doc, "Coursera 吴恩达《Machine Learning》", "【2025.03 – 2025.06】", before=2)
    bullet(doc, "完成【全部】作业，用 numpy 复现【线性回归、逻辑回归、反向传播】，"
                "整理【6】篇推导笔记")
    entry(doc, "《动手学深度学习》/《机器学习》（西瓜书）", "【2025.07 – 至今】", before=5)
    bullet(doc, "精读【前 3 章 / 第 2–5 章】，手推【SVM、决策树】公式，"
                "在【公开数据集】上跑通书中小实验")
    entry(doc, "GitHub 自学仓库【github.com/yourname/study】", "【持续更新】", before=5)
    bullet(doc, "沉淀【X】份课程实验与复现代码、【X】篇笔记，每目录附 README 写复现步骤")

    # ---------- 专业技能 ----------
    heading(doc, "专业技能")
    bullet(doc, "编程语言：Python（课程 + 自学，能写脚本与小工具）、C / C++（课程实验）、SQL（基础）")
    bullet(doc, "工具环境：Git、Linux 常用命令、Jupyter、numpy / pandas / matplotlib（基础）")
    bullet(doc, "数学与英语：线性代数【91】、概率论【89】、微积分【85】；CET-4【550】，可读英文文档")

    # ---------- 竞赛与荣誉 ----------
    heading(doc, "竞赛与荣誉")
    bullet(doc, "【蓝桥杯 省二（2025）】　｜　【校级二等奖学金（2025）】　｜　"
                "【程序设计竞赛 三等奖】")

    # ---------- 自我评价 ----------
    heading(doc, "科研投入与自我评价")
    bullet(doc, "时间投入：每周【15–20】小时（含自学【6–8】小时），寒暑假可全职到实验室，"
                "期望跟组【1.5–2 年】")
    bullet(doc, "学习方式：每周读【1 篇论文或教材章节】并写笔记，主动同步进展；"
                "愿从【数据标注、环境配置、实验复现】做起")
    bullet(doc, "暂无正式科研经历，但【课程实验与自学代码均可复现、可讲解】，"
                "希望用【3 个月】完成一个完整小任务来证明自己")

    # ---------- 附页 ----------
    heading(doc, "附：使用说明与联系导师邮件模板（投递前删除本页）", before=0, page_break=True)

    para(doc, "一、填写要点", 10.5, True, NAVY, HEAD_FONT, before=6, after=2)
    for text in [
        "严格一页。填完后若溢出，优先删「竞赛与荣誉」，不要缩小字号。",
        "所有【】内为占位符，替换后请删除方括号；没有的内容整行删掉，不要留空。",
        "没有项目经历时，课程实验、MOOC 作业、读书笔记、GitHub 提交就是「可验证的能力证据」，"
        "比写「学习能力强」有效得多。",
        "「研究兴趣」是导师最先看的：写清哪位老师、哪个方向、读过哪篇论文，并给出一个具体问题。",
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
         "我目前的积累主要来自课程与自学：【GPA 3.7/4.0，专业排名前 8%】；数据结构【92】、"
         "概率论与数理统计【89】、Python 程序设计【95】等课程成绩均在【90】分以上，课程实验独立完成。"
         "课外我自学了【吴恩达《Machine Learning》并完成全部作业】，用 numpy 手写了"
         "【线性回归与逻辑回归的梯度下降】，代码与笔记整理在 GitHub（【github.com/xxx】）。"
         "数学方面【线性代数 91、概率论 89】，能读懂论文中的公式推导。",
         10, False, DARK, after=3)
    para(doc,
         "我清楚自己还没有科研经历，所以希望从【数据整理、环境配置、实验复现与基线对比】"
         "这类基础工作做起，在师兄师姐指导下逐步承担独立的小任务。"
         "时间上，我每周可投入【15–20】小时，寒暑假可以【全职到实验室】，希望能长期跟组【1.5–2 年】。"
         "随信附上简历（PDF），如需成绩单或代码仓库链接，我可以随时提供。恳请您拨冗回复。",
         10, False, DARK, after=3)
    para(doc, "祝好！", 10, False, DARK, after=1)
    for text in ["张三", "【手机】｜【邮箱】｜【GitHub】", "【2025】年【X】月【X】日"]:
        para(doc, text, 10, False, GRAY, after=0)

    para(doc, "三、发送建议", 10.5, True, NAVY, HEAD_FONT, before=8, after=2)
    for text in [
        "工作日 9:00–17:00 发送，用学校邮箱（.edu.cn），比私人邮箱更可信。",
        "一次只联系一位老师，不要群发或抄送多个课题组。",
        "5–7 天未回复可礼貌跟进一次；仍无回复再联系下一位，不必焦虑。",
    ]:
        bullet(doc, text, size=10)

    out = "大二学生进组联系导师-简历模板-无项目版.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    print(build())
