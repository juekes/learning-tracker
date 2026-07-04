#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据分析师学习计划书生成器
生成一份完整的、格式化的 Word 文档
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml
import datetime
import os

def set_cell_shading(cell, color):
    """设置单元格背景色"""
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def add_heading_styled(doc, text, level=1):
    """添加带格式的标题"""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    return heading

def add_para(doc, text, bold=False, font_size=11, alignment=None, space_after=6, color=None):
    """添加段落"""
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(font_size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)
    if alignment is not None:
        para.alignment = alignment
    para.paragraph_format.space_after = Pt(space_after)
    return para

def create_cover(doc):
    """创建封面"""
    for _ in range(6):
        doc.add_paragraph()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('数据分析师学习计划书')
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(36)
    run.bold = True
    run.font.color.rgb = RGBColor(0x1a, 0x56, 0xdb)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run('从零基础到职业数据分析师的完整路线图')
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x64, 0x74, 0x8b)

    doc.add_paragraph()
    doc.add_paragraph()

    info_items = [
        f'版本：V2.0（含时间冲突应急预案）',
        f'日期：{datetime.date.today().strftime("%Y年%m月%d日")}',
        '学习周期：14周（含2周容错缓冲）',
        '适用人群：零基础转行数据分析师',
    ]
    for item in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(item)
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        run.font.size = Pt(12)
        run.font.color.rgb = RGBColor(0x47, 0x52, 0x69)

    doc.add_page_break()

def create_toc(doc):
    """创建目录页"""
    add_heading_styled(doc, '目  录', level=1)
    doc.add_paragraph()

    toc_items = [
        ('一、', '学习路线总览'),
        ('二、', '漏洞分析与修补方案'),
        ('三、', '第一阶段：入门准备（第1-4周）'),
        ('四、', '第二阶段：作品集构建（第5-11周）'),
        ('五、', '第三阶段：求职冲刺（第12-14周）'),
        ('六、', '第四阶段：入职后Python能力建设'),
        ('七、', '时间冲突应急预案'),
        ('八、', '职业发展双路径'),
        ('九、', '每日学习时间建议'),
        ('十、', '必备工具与资源清单'),
        ('十一、', '每日/每周 Checklist 模板'),
    ]

    for num, title in toc_items:
        p = doc.add_paragraph()
        run = p.add_run(f'{num}{title}')
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        run.font.size = Pt(12)
        tab_run = p.add_run(' ' + '.' * (50 - len(title)) + ' ')
        tab_run.font.size = Pt(10)
        tab_run.font.color.rgb = RGBColor(0x94, 0xa3, 0xb8)

    doc.add_page_break()

def create_table(doc, headers, data, header_color='1a56db'):
    """创建格式化表格的通用函数"""
    table = doc.add_table(rows=len(data) + 1, cols=len(headers), style='Table Grid')
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_cell_shading(cell, header_color)
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor(0xff, 0xff, 0xff)
                run.font.name = '微软雅黑'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    for row_idx, row_data in enumerate(data):
        for col_idx, text in enumerate(row_data):
            cell = table.rows[row_idx + 1].cells[col_idx]
            cell.text = text
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.name = '微软雅黑'
                    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
                    run.font.size = Pt(9)

    doc.add_paragraph()
    return table

def create_study_plan_tables(doc):
    """创建详细的阶段计划表格"""
    add_heading_styled(doc, '第一阶段：入门准备（第1-4周）', level=1)

    # 第1周
    add_heading_styled(doc, '第1周：SQL基础 + Git入门', level=2)
    add_para(doc, '核心目标：能独立写出SELECT、JOIN、GROUP BY、子查询', bold=True, font_size=11)
    add_para(doc, '每周日 = 弹性日，不排新任务，用于补漏或休息', font_size=10, color=(0x94, 0xa3, 0xb8))

    create_table(doc,
        ['天数', '学习内容', '练习量', '检查点'],
        [
            ['Day 1-2', 'SELECT、WHERE、ORDER BY、LIMIT', 'LeetCode Easy x 10题', '能否写出多条件筛选查询'],
            ['Day 3-4', 'JOIN（INNER/LEFT/RIGHT/FULL）、UNION', 'LeetCode Easy x 10题', '能否关联3张表查询'],
            ['Day 5-6', 'GROUP BY、HAVING、聚合函数（COUNT/SUM/AVG/MIN/MAX）', 'LeetCode Medium x 5题', '能否写出分组统计+筛选'],
            ['Day 7', '子查询、窗口函数初探（ROW_NUMBER、RANK）', '综合练习 x 5题', '能否写出分组TopN查询'],
            ['每日', 'Git：创建仓库 - commit - push', '每天1次提交', '学习笔记已同步到GitHub'],
            ['每日', '费曼复习：5分钟口头复述今日所学', '--', '能不看笔记讲清楚核心概念'],
            ['周日', '弹性日：补漏或休息', '--', '--'],
        ])

    # 第2周
    add_heading_styled(doc, '第2周：SQL进阶 + Excel', level=2)
    add_para(doc, '核心目标：SQL复杂查询 + Excel数据透视表', bold=True, font_size=11)

    create_table(doc,
        ['天数', '学习内容', '练习量', '检查点'],
        [
            ['Day 1-2', 'SQL：窗口函数深入（LEAD/LAG、PARTITION BY、累计求和）', 'LeetCode Medium x 5题', '能否写移动平均/环比计算'],
            ['Day 3', 'Excel：数据清洗（分列、去重、条件格式）', '找一份CSV练习', '10分钟内洗出一份干净数据'],
            ['Day 4', 'Excel：VLOOKUP/XLOOKUP、IF/IFS、SUMIFS/COUNTIFS', '函数组合练习', '能否用函数完成分类汇总'],
            ['Day 5', 'Excel：数据透视表 + 切片器 + 计算字段', '制作销售分析表', '能否拖拽出多维度交叉分析'],
            ['Day 6', 'Excel：图表制作（柱状图/折线图/组合图）', '根据透视表做图表', '图表能直观传达趋势'],
            ['每日', 'Git：每日学习笔记提交', '每日1次commit', 'GitHub绿点持续点亮'],
            ['周日', '弹性日：补漏或休息', '--', '--'],
        ])

    # 第3-4周
    add_heading_styled(doc, '第3-4周：Tableau入门 + 第一个仪表板', level=2)
    add_para(doc, '核心目标：独立完成一个可展示的Tableau仪表板', bold=True, font_size=11)

    create_table(doc,
        ['天数', '学习内容', '练习量', '检查点'],
        [
            ['Day 1-3', 'Tableau界面认知 + 连接数据源 + 条形图/折线图/散点图/地图', '每种图表至少做1个', '理解维度和度量的区别'],
            ['Day 4-6', '计算字段（Calculated Field）、参数（Parameter）、筛选器联动', '实现3个交互筛选', '筛选器能联动多个图表'],
            ['Day 7-10', '仪表板布局 + 操作（Action）设置 + 故事（Story）功能', '临摹Tableau Gallery作品', '仪表板能响应点击操作'],
            ['Day 11-13', '独立完成第一个仪表板项目（建议主题：疫情数据/电商销售/豆瓣电影）', '1个完整仪表板(3+页面)', '仪表板能讲出一个故事'],
            ['周日x2', '弹性日：补漏或冲刺项目收尾', '--', '--'],
        ])

    doc.add_page_break()

    # 第5周
    add_heading_styled(doc, '第5周：统计学基础', level=2)
    add_para(doc, '核心目标：理解描述统计、概率分布，能用统计思维分析数据', bold=True, font_size=11)

    create_table(doc,
        ['天数', '学习内容', '练习量', '检查点'],
        [
            ['Day 1-2', '描述统计：均值/中位数/方差/标准差/四分位数/异常值检测', '用Excel计算一组数据的全部分布指标', '能解释均值被异常值拉高'],
            ['Day 3-4', '概率基础：条件概率/贝叶斯定理/常见分布（正态/二项/泊松）', '计算真实场景的条件概率', '能判断一组数据是否符合正态分布'],
            ['Day 5-6', '相关性与因果性：Pearson相关系数/散点图矩阵/辛普森悖论', '找公开数据计算相关性', '能识别伪相关陷阱'],
            ['Day 7', '综合练习：用统计思维重做之前的Excel分析报告', '用统计学结论替代看着像', '报告中有统计显著性描述'],
            ['每日', '继续SQL刷题保持手感', '每日3题', '--'],
            ['每日', 'Python入门（30min/天）：变量/数据类型/列表/字典', '每天写20行代码', '能定义函数和循环'],
            ['周日', '弹性日：补漏或休息', '--', '--'],
        ])

    doc.add_page_break()

    # 第6周
    add_heading_styled(doc, '第6周：统计学进阶 + Python入门', level=2)
    add_para(doc, '核心目标：掌握假设检验与AB测试，Python可写简单数据处理脚本', bold=True, font_size=11)

    create_table(doc,
        ['天数', '学习内容', '练习量', '检查点'],
        [
            ['Day 1-2', '假设检验：零假设/备择假设/p值/显著性水平/第一类第二类错误', '手动计算t检验全过程', '能用通俗语言解释p值'],
            ['Day 3-4', 'AB测试：实验设计/样本量计算/置信区间/业务决策框架', '设计一个真实AB测试方案', '能写出一份AB测试报告模板'],
            ['Day 5-6', 'Python：文件读写/函数/模块导入', '用Python读取CSV并做简单统计', '能用Python替代Excel计算均值/方差'],
            ['Day 7', '综合练习：选一个数据集做假设驱动分析', '提出假设-统计检验-结论', '分析有清晰假设-验证-结论链'],
            ['每日', 'SQL刷题保持手感', 'LeetCode Medium x 2题', '--'],
            ['每日', '行业报告阅读（30min）', '每周1篇+300字总结', '电商/内容/金融任选'],
            ['周日', '弹性日：补漏或休息', '--', '--'],
        ])

    doc.add_page_break()

    # 第7周 - 容错缓冲周
    add_heading_styled(doc, '第7周：容错缓冲周', level=2)
    add_para(doc, '核心目标：回顾前6周内容，修补未完成的任务，或者提前休息奖励自己', bold=True, font_size=11)

    p = doc.add_paragraph()
    run = p.add_run('本周规则：')
    run.bold = True
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    rules = [
        '  如果前6周按计划完成 - 本周是奖励周，可以只做SQL每日3题+阅读行业报告，其余时间自由安排',
        '  如果有拖欠科目 - 本周集中追回，按优先级排序：SQL > Tableau > 统计学 > Excel > Python > Git',
        '  技术最低要求（前6周结束必须达标）：',
        '    SQL：独立完成LeetCode Medium难度题，理解窗口函数',
        '    Excel：会数据透视表 + VLOOKUP + 条件格式',
        '    Tableau：独立完成至少1个仪表板',
        '    统计学：理解描述统计和p值的含义',
    ]
    for rule in rules:
        p = doc.add_paragraph(rule)
        for run in p.runs:
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            run.font.size = Pt(10)

    doc.add_page_break()

    # 第8-11周：项目期
    add_heading_styled(doc, '第二阶段：项目实战（第8-11周）', level=1)
    add_para(doc, '核心目标：完成一个端到端数据分析项目，成为求职作品集核心', bold=True, font_size=12)

    add_heading_styled(doc, '项目执行框架（4周）', level=2)

    create_table(doc,
        ['周次', '阶段', '核心任务', '产出物'],
        [
            ['第8周', '选题+数据获取', '确定分析问题（具体、可量化、有价值）；数据采集（Kaggle/天池/公开API/爬虫）', '项目提案文档；原始数据集'],
            ['第9周', 'SQL清洗+探索', '数据清洗（缺失值/异常值/标准化）；探索性分析（至少10个中间图表）；统计检验验证关键假设', '清洗后数据集；EDA图表集；假设检验报告'],
            ['第10周', 'Tableau可视化', '设计3-5个仪表板页面；每个页面回答一个子问题；确保交互和故事线流畅', 'Tableau仪表板（Public链接）'],
            ['第11周', '分析报告+打磨', '撰写2000字+分析报告（背景-数据-方法-发现-建议）；模拟面试演练项目介绍', '完整分析报告；项目GitHub README；5分钟演讲稿'],
        ])

    # 项目选题建议
    add_heading_styled(doc, '项目选题建议', level=3)
    topics = [
        ('电商分析', '淘宝/京东公开数据、Kaggle', '用户行为漏斗、GMV驱动因素、复购率分析、RFM模型'),
        ('内容分析', 'B站API、豆瓣、知乎', '热门内容特征、UP主涨粉因素、内容生命周期'),
        ('业务分析', 'Kaggle竞赛数据、天池、和鲸', '用户留存分析、渠道归因、用户分群'),
    ]
    for direction, source, angles in topics:
        p = doc.add_paragraph()
        run = p.add_run(f'  {direction}：')
        run.bold = True
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        run2 = p.add_run(f'数据来源：{source}   |   分析角度：{angles}')
        run2.font.size = Pt(10)
        run2.font.name = '微软雅黑'
        run2._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    doc.add_page_break()

    # 第12-14周
    add_heading_styled(doc, '第三阶段：求职冲刺（第12-14周）', level=1)
    add_para(doc, '核心目标：拿到第一个数据分析师Offer', bold=True, font_size=12)

    add_heading_styled(doc, '第12-13周：求职冲刺（与项目收尾并行）', level=2)

    create_table(doc,
        ['模块', '具体行动', 'KPI指标'],
        [
            ['简历打磨', '根据JD关键词定制简历；突出SQL+Tableau+项目经验；量化成果（提升了X%而非做了X）', '投递回复率 > 5%'],
            ['作品集整理', 'Tableau Public链接；GitHub项目README（中英文）；分析报告PDF链接', '3个可展示的作品'],
            ['SQL面试刷题', 'LeetCode Database Hard x 10；经典SQL面试50题 x 3轮；每道题能口头解释思路', 'Medium题5分钟/题；Hard题10分钟/题'],
            ['指标题准备', '准备10个常见业务场景的回答框架；DAU下降分析/功能衡量/指标定义；用STAR法则组织回答', '每个场景有3分钟完整回答'],
            ['模拟面试', '找朋友/录视频做模拟面试；自我介绍(1min)+项目介绍(3min)+技术问答(5min)', '每周至少2次模拟'],
            ['投递策略', '目标公司清单（20-30家）；Boss直聘/拉勾/LinkedIn日投10家；记录投递-面试转化率', '每周投递50+'],
            ['人脉建立', '加入数据分析社群；参与线上分享/线下Meetup；LinkedIn添加目标公司HR', '每周新增10个行业联系人'],
            ['软技能', '每两周做5分钟演讲练习；把本周分析发现讲给别人听；录音复盘', '表达流畅、有数据支撑'],
        ])

    add_heading_styled(doc, '第14周：容错缓冲周（面试突击或Plan B启动）', level=2)

    plan_b_rules = [
        '  如果已拿到Offer - 本周庆祝+入职准备（了解公司业务、准备前两周工作计划）',
        '  如果还在面试中 - 本周集中面试+复盘改进',
        '  如果面试反馈不佳 - 分析原因（技术不够？项目太弱？表达能力？），针对性强化',
        '  如果0面试邀请 - 启动Plan B：',
        '      - 申请数据分析实习岗位（降低门槛先入行）',
        '      - 在猪八戒/Upwork接数据分析外包项目',
        '      - 继续做第2个分析项目，丰富作品集',
        '      - 参加线下培训班或Bootcamp，获取内推资源',
    ]
    for rule in plan_b_rules:
        p = doc.add_paragraph(rule)
        for run in p.runs:
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            run.font.size = Pt(10)

    doc.add_page_break()

    # 第四阶段
    add_heading_styled(doc, '第四阶段：入职后Python能力建设', level=1)
    add_para(doc, '核心原则：先入行，再升级。Python是放大器，不是门票。', bold=True, font_size=12)

    add_heading_styled(doc, 'Python学习路线（建议入职后1-3个月启动）', level=2)

    create_table(doc,
        ['阶段', '时间', '内容', '目标'],
        [
            ['Python基础', '第1-2周', '变量、数据类型、循环、函数、文件读写', '能写100行以内的脚本'],
            ['Pandas', '第3-6周', 'DataFrame操作、数据清洗、groupby、merge、apply', '替代Excel做数据处理'],
            ['NumPy', '穿插学习', '数组运算、向量化计算', '理解Pandas底层'],
            ['Matplotlib/Seaborn', '第7-8周', '编程式绘图、统计图表', '自动化报告图表'],
            ['项目实战', '第9-12周', '用Python重写Excel工作流', '真正替代手工操作'],
        ],
        header_color='047857')

    # Pandas核心能力清单
    add_heading_styled(doc, 'Pandas核心能力清单', level=3)
    pandas_list = [
        '  读取CSV/Excel/SQL数据',
        '  筛选行列（loc/iloc/布尔索引）',
        '  分组聚合（groupby + agg）',
        '  多表连接（merge/concat/join）',
        '  数据透视（pivot_table）',
        '  缺失值处理（fillna/dropna）',
        '  时间序列处理（resample/rolling）',
        '  自定义函数（apply/lambda）',
        '  导出为Excel/Tableau数据源',
    ]
    for item in pandas_list:
        add_para(doc, item, font_size=11)

    add_para(doc, '', font_size=6)
    add_para(doc, '推荐资源：', bold=True, font_size=11)
    for r in [
        '  《Python for Data Analysis》（Wes McKinney著，Pandas作者本人）-- 必读',
        '  Kaggle Pandas 教程（免费，6小时学完）：https://www.kaggle.com/learn/pandas',
        '  实战方法：把你工作中所有Excel操作逐步用Pandas替代，这是最快的学习方式',
    ]:
        add_para(doc, r, font_size=10)

    doc.add_page_break()

    # 时间冲突应急预案
    add_heading_styled(doc, '时间冲突应急预案', level=1)
    add_para(doc, '核心哲学：宁可降级，不可清零。一个刚性计划是脆弱的，一个有弹性的计划才是可执行的。', bold=True, font_size=12, color=(0xdc, 0x26, 0x26))

    add_heading_styled(doc, '第一层：周内弹性制（微观缓冲）', level=2)
    for rule in [
        '  每周日 = 弹性日，不排新任务，用于补漏或休息',
        '  每周任务量按6天设计，保证荒废1天也能追回',
        '  最小日课：每天至少25分钟（1个番茄钟），不断弦比学多少更重要',
    ]:
        add_para(doc, rule, font_size=11)

    add_heading_styled(doc, '第二层：三档降级方案（中观降级）', level=2)

    create_table(doc,
        ['档位', '适用场景', '每日投入', '内容'],
        [
            ['全速档', '正常日', '4-6h', '按原计划执行'],
            ['维持档', '加班/有约', '1-2h', '只做核心任务（刷SQL 3题 + 复习笔记）'],
            ['低保档', '生病/出差/紧急事务', '25min', '1个番茄钟：浏览行业报告或复习昨日内容'],
        ],
        header_color='b45309')

    add_para(doc, '关键原则：宁可降级，不可清零。连续两天低保档的心理伤害远小于一天完全断掉。', bold=True, font_size=11, color=(0xdc, 0x26, 0x26))

    add_heading_styled(doc, '第三层：阶段容错周（宏观缓冲）', level=2)
    add_para(doc, '在第7周和第14周各设置1周容错缓冲，不排新知识，只做回顾+补漏。', font_size=11)
    add_para(doc, '进度正常 - 奖励休息；有拖欠 - 无压力追回，不产生连锁延误。', font_size=11)

    add_heading_styled(doc, '常见冲突场景预设应对', level=2)

    create_table(doc,
        ['突发事件', '应对策略', '学习方案'],
        [
            ['临时加班3天', '启动维持档，只做SQL刷题+复习', '弹性日集中补Tableau练习'],
            ['感冒生病2天', '完全休息，启动低保档看视频', '康复后弹性日集中补实操'],
            ['朋友聚会/家庭事务', '提前1天预学', '当天只做低保档，不内疚'],
            ['连续出差1周', '手机端刷SQL题+看行业报告', '回来后用容错周集中追回'],
            ['心情低落不想学', '最小行动法：打开电脑写一行SQL', '惯性会带你继续'],
            ['严重落后2周+', '触发Plan C：压缩非核心模块', '确保SQL+Tableau+项目三大核心'],
        ],
        header_color='7c3aed')

    doc.add_page_break()

    # 职业发展双路径
    add_heading_styled(doc, '职业发展双路径', level=1)

    add_heading_styled(doc, '路线A：数据科学家', level=2)
    path_a = [
        '数据分析师（起点）- 1-2年 - 高级数据分析师',
        '   补充：统计学（假设检验、实验设计）、机器学习（sklearn）',
        '  - 2-3年 - 数据科学家',
        '   补充：A/B测试、因果推断、深度学习（可选）',
        '  - 3-5年 - 高级/首席数据科学家',
    ]
    for line in path_a:
        add_para(doc, line, font_size=10)
    add_para(doc, '关键技能补充：', bold=True, font_size=11)
    for item in ['  统计学：描述统计 - 概率论 - 假设检验 - 实验设计 - 因果推断', '  机器学习：线性回归 - 逻辑回归 - 决策树 - XGBoost - 聚类 - 推荐系统', '  推荐课程：吴恩达《Machine Learning》+ 李宏毅《机器学习》']:
        add_para(doc, item, font_size=10)

    doc.add_paragraph()
    add_heading_styled(doc, '路线B：数据工程师', level=2)
    path_b = [
        '数据分析师（起点）- 1-2年（强化Python+SQL）- 数据分析师（偏工程）',
        '   补充：数据仓库建模、ETL工具、分布式计算',
        '  - 2-3年 - 数据工程师',
        '   补充：Spark/Hadoop、Airflow、dbt、云平台（AWS/GCP）',
        '  - 3-5年 - 高级数据工程师/数据架构师',
    ]
    for line in path_b:
        add_para(doc, line, font_size=10)
    add_para(doc, '关键技能补充：', bold=True, font_size=11)
    for item in ['  数据仓库：星型模型、雪花模型、缓慢变化维', '  ETL工具：Airflow、dbt、Fivetran', '  大数据：Spark（PySpark）、Hadoop生态', '  云平台：AWS Redshift / GCP BigQuery / 阿里云 MaxCompute']:
        add_para(doc, item, font_size=10)

    doc.add_page_break()

    # 每日学习时间建议
    add_heading_styled(doc, '每日学习时间建议', level=1)

    create_table(doc,
        ['阶段', '工作日', '周末'],
        [
            ['第1-6周（全职学习）', '6-8小时（上午3h + 下午3h + 晚上复习1-2h）', '4-6小时（做项目为主）'],
            ['第7-11周（项目期）', '4-6小时（2h新技术 + 2-4h项目）', '6-8小时（大块时间做项目）'],
            ['入职后学Python', '1-2小时（下班后固定时间）', '3-4小时'],
        ],
        header_color='0e7490')

    add_heading_styled(doc, '学习效率原则', level=2)
    for p_text in [
        '  番茄钟法：25分钟专注 + 5分钟休息，每天至少完成8个番茄',
        '  费曼学习法：每天5分钟口头复述今日所学 -- 讲不出来就是没学会',
        '  输出倒逼输入：每周写一篇学习笔记公开发布（知乎/掘金/个人博客）',
        '  最小行动法：不想学时，只要求自己打开电脑写一行SQL -- 惯性会带你继续',
        '  深度工作：学习时手机放另一个房间，关闭所有通知',
    ]:
        add_para(doc, p_text, font_size=11)

    doc.add_page_break()

    # 工具清单
    add_heading_styled(doc, '必备工具与资源清单', level=1)

    tools = [
        ('SQL练习', 'LeetCode / HackerRank / SQL Zoo', '刷题平台'),
        ('SQL环境', 'MySQL / PostgreSQL 本地安装', '搭建练习数据库'),
        ('笔记工具', 'Notion / 语雀 / Obsidian', '知识管理 + 每日笔记'),
        ('可视化', 'Tableau Public', '免费且功能完整的BI工具'),
        ('数据集', 'Kaggle / 天池 / 和鲸社区', '找项目数据'),
        ('Python环境', 'Jupyter Notebook / VS Code', '编程开发'),
        ('版本控制', 'GitHub Desktop + GitHub', '代码托管 + 作品展示'),
        ('求职平台', '牛客网 / Boss直聘 / 拉勾 / LinkedIn', '看面经 + 投递'),
        ('学习资源', 'Coursera / B站 / 知乎专栏 / 掘金', '课程和教程'),
        ('统计学习', '可汗学院统计学 / 《赤裸裸的统计学》', '统计思维入门'),
        ('必读书籍', '《SQL必知必会》《精益数据分析》《Python for Data Analysis》', '核心教材'),
    ]

    create_table(doc,
        ['类别', '推荐工具/资源', '用途'],
        tools,
        header_color='0e7490')

    doc.add_page_break()

    # Checklist模板
    add_heading_styled(doc, '每日/每周 Checklist 模板', level=1)
    add_para(doc, '（建议打印或放在桌面便签上，每天打勾使用）', font_size=10, color=(0x94, 0xa3, 0xb8))

    add_heading_styled(doc, '每日 Checklist', level=2)
    daily = [
        '  今日学习模式：全速档 / 维持档 / 低保档',
        '  完成番茄钟数：___ 个 （目标：全速8个 / 维持3个 / 低保1个）',
        '  SQL刷题：___ 题 （LeetCode题号：_____）',
        '  今日核心任务1：___________________  完成？',
        '  今日核心任务2：___________________  完成？',
        '  今日核心任务3：___________________  完成？',
        '  学习笔记已记录',
        '  Git提交今日学习内容',
        '  5分钟费曼复习：今天学到了什么？___________________',
        '',
        '  今日自评（1-5分）：___  原因：___________________',
        '  今日收获：___________________',
    ]
    for item in daily:
        add_para(doc, item, font_size=11)

    doc.add_paragraph()
    add_heading_styled(doc, '每周回顾模板', level=2)
    weekly = [
        '  本周总学习时长：___ 小时   |   番茄钟总数：___ 个',
        '  本周SQL题完成：___ / 目标___',
        '  技能成长自评（1-5分）：',
        '     SQL：___   Tableau：___   Python：___   统计学：___',
        '  本周最大的收获：___________________',
        '  本周最大的困难：___________________',
        '  下周需要改进的：___________________',
        '  行业报告阅读：___ 篇 （标题：_______________）',
        '  弹性日使用情况： 补漏 / 休息 / 未使用',
        '  容错缓冲状态： 正常 / 需要追回 / 已落后',
    ]
    for item in weekly:
        add_para(doc, item, font_size=11)

    doc.add_page_break()

    # 结语
    add_heading_styled(doc, '写在最后', level=1)
    closing = [
        '数据分析师的成长不是短跑，而是马拉松。这份计划的核心思想不是"每天必须按计划完美执行"，而是"建立一个有弹性的、可持续的学习系统"。',
        '',
        '三个最重要的事：',
        '',
        '1. 每天摸一下 -- 哪怕只学25分钟，也不要让"今天没学"变成连续两天。',
        '2. 作品即简历 -- 那个端到端分析项目，比你的学历和证书更打动面试官。',
        '3. 先入行再升级 -- 不要等"学完所有东西"才投简历，SQL+Tableau够用就先上。',
        '',
        '你的竞争对手不是那些学了3年的人，而是和你一样在转行的路上、但今天选择了放弃的人。',
        '',
        '祝你早日拿到心仪的Offer！',
    ]
    for line in closing:
        if line:
            add_para(doc, line, font_size=12)
        else:
            doc.add_paragraph()


def main():
    doc = Document()

    # 页面设置
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = '微软雅黑'
    font.size = Pt(10.5)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

    # 创建各部分
    create_cover(doc)
    create_toc(doc)
    create_study_plan_tables(doc)

    output_path = 'E:/learning-tracker/数据分析师学习计划书.docx'
    doc.save(output_path)
    size_kb = os.path.getsize(output_path) / 1024
    print(f'Word文档已生成：{output_path}')
    print(f'大小：{size_kb:.1f} KB')


if __name__ == '__main__':
    main()
