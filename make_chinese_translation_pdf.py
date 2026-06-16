from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Preformatted,
    HRFlowable,
)


OUT = r"D:\2026ogc\problem-statement-latest-BSd0CSCk_中文翻译.pdf"


def register_fonts():
    pdfmetrics.registerFont(TTFont("SimHei", r"C:\Windows\Fonts\simhei.ttf"))
    pdfmetrics.registerFont(TTFont("SimKai", r"C:\Windows\Fonts\simkai.ttf"))
    pdfmetrics.registerFont(TTFont("FangSong", r"C:\Windows\Fonts\simfang.ttf"))


register_fonts()

styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="ZhTitle",
        parent=styles["Title"],
        fontName="SimHei",
        fontSize=20,
        leading=27,
        alignment=TA_CENTER,
        spaceAfter=8,
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhSubtitle",
        parent=styles["Normal"],
        fontName="SimHei",
        fontSize=13,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#333333"),
        spaceAfter=6,
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhH1",
        parent=styles["Heading1"],
        fontName="SimHei",
        fontSize=15,
        leading=21,
        spaceBefore=13,
        spaceAfter=7,
        textColor=colors.HexColor("#17365D"),
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhH2",
        parent=styles["Heading2"],
        fontName="SimHei",
        fontSize=12.5,
        leading=18,
        spaceBefore=10,
        spaceAfter=5,
        textColor=colors.HexColor("#1F4E79"),
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhH3",
        parent=styles["Heading3"],
        fontName="SimHei",
        fontSize=11.2,
        leading=16,
        spaceBefore=8,
        spaceAfter=4,
        textColor=colors.HexColor("#333333"),
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhBody",
        parent=styles["BodyText"],
        fontName="FangSong",
        fontSize=10.2,
        leading=15.3,
        firstLineIndent=18,
        spaceAfter=4.5,
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhBullet",
        parent=styles["BodyText"],
        fontName="FangSong",
        fontSize=10.2,
        leading=15.3,
        leftIndent=17,
        bulletIndent=6,
        spaceAfter=3.8,
        wordWrap="CJK",
    )
)
styles.add(
    ParagraphStyle(
        name="ZhCode",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=7.7,
        leading=9.8,
        leftIndent=6,
        rightIndent=6,
        backColor=colors.HexColor("#F5F7FA"),
        borderColor=colors.HexColor("#D9E2EC"),
        borderWidth=0.35,
        borderPadding=5,
    )
)
styles.add(
    ParagraphStyle(
        name="ZhNote",
        parent=styles["BodyText"],
        fontName="FangSong",
        fontSize=9.5,
        leading=14,
        leftIndent=8,
        rightIndent=8,
        backColor=colors.HexColor("#F8FAFC"),
        borderColor=colors.HexColor("#CBD5E1"),
        borderWidth=0.4,
        borderPadding=6,
        wordWrap="CJK",
    )
)


story = []


def para(text, style="ZhBody"):
    story.append(Paragraph(text, styles[style]))


def h1(text):
    story.append(Paragraph(text, styles["ZhH1"]))


def h2(text):
    story.append(Paragraph(text, styles["ZhH2"]))


def h3(text):
    story.append(Paragraph(text, styles["ZhH3"]))


def bullet(text):
    story.append(Paragraph(text, styles["ZhBullet"], bulletText="-"))


def numbered(items):
    for i, text in enumerate(items, 1):
        story.append(Paragraph(text, styles["ZhBullet"], bulletText=f"{i}."))


def code(text):
    story.append(Preformatted(text.strip("\n"), styles["ZhCode"]))
    story.append(Spacer(1, 4))


def note(text):
    story.append(Paragraph(text, styles["ZhNote"]))
    story.append(Spacer(1, 5))


story.append(Paragraph("Optimization Grand Challenge 2026 (OGC 2026)", styles["ZhTitle"]))
story.append(Paragraph("大造船厂谜题：装下分段，跑赢时钟", styles["ZhTitle"]))
story.append(Paragraph("OGC 2026 组织委员会", styles["ZhSubtitle"]))
story.append(Paragraph("2026 年 5 月 31 日（文档版本 1.1）", styles["ZhSubtitle"]))
story.append(Spacer(1, 8))
note("译注：本 PDF 根据 D:\\2026ogc\\problem-statement-latest-BSd0CSCk.pdf 制作中文翻译。原文中若为说明性或装饰性图片，译文中省略图像本体，但保留相关图号、图注和题意说明。JSON 字段名、函数名、文件名、邮箱地址和代码片段按原文保留。")

h1("摘要")
para("Optimization Grand Challenge (OGC) 2026 研究一个源自造船业的空间分段调度问题。在造船厂中，船舶的每个结构分段都在一个称为工位（bay）的固定作业空间内建造。分段是具有不规则、分层形状的三维物体，因此仅仅把它们无重叠地放入工位，本身就是困难的几何问题。除此之外，每个分段还带有释放时间、加工时间和交期，并且工位空间是共享的。因此，一个分段可能因为周围其他分段而必须等待，或在工位中停留超过实际加工所需时间。算法必须同时决定每个分段分配到哪个工位、放在工位中的什么位置、以何种姿态放置，以及何时进入和离开工位。本文给出正式的问题定义、参赛指南和评估标准。")
para("<b>文档更新。</b> 本文档可能会修订，以纠正错误或澄清歧义。最新版本始终以竞赛网站发布的版本为准，标题页上的版本号表示当前阅读的是哪一次修订。参赛者有责任查看网站更新；重要变更也会在网站上公告。")

h1("1 问题描述")
h2("1.1 术语")
bullet("<b>工位（Bay）：</b>造船厂中物理上分隔的作业空间，相关作业在其中进行。每个工位 j ∈ M 具有固定尺寸 Wj × Hj，其中 M := {1, 2, ..., m} 是工位集合。")
bullet("<b>分段（Block）：</b>表示船舶大型结构部件的生产单元。每个分段 i ∈ N 由 Ki 个多边形层组成三维结构，其中 N := {1, 2, ..., n} 是分段集合。分段可以旋转；其可能的姿态选项数量记为 Oi。")
bullet("<b>释放时间（Ri）：</b>分段 i 最早可以开始加工的时间。")
bullet("<b>交期（Di）：</b>分段 i 的期望完成时间。")
bullet("<b>加工时间（Pi）：</b>加工分段 i 所需的时间。")
bullet("<b>进入时间（ENTRYi）：</b>分段 i 被放入工位的时间。")
bullet("<b>离开时间（EXITi）：</b>分段 i 离开工位的时间。")
bullet("<b>延期（Ti）：</b>超过交期的延迟，定义为 Ti = max(0, EXITi - Di)。")
bullet("<b>工作量（Li）：</b>分段 i 加工期间所需的总工作量。")
bullet("<b>偏好（Sij）：</b>将分段 i 分配到工位 j 的偏好分数。")

h2("1.2 问题设定")
para("在造船厂中，分段会经历若干生产阶段，其中一些阶段在工位内完成。每个工位都是固定作业空间，其中共享起重机、劳动力和运输路径等资源。分段必须被分配到工位并接受加工，同时满足时间约束和空间约束。只要空间上不重叠，一个工位可以同时容纳多个分段。每个分段都有自己的释放时间、加工时间和交期。因此，分配与调度决策必须同时考虑空间可行性和时间可行性。")

h2("1.3 工位")
para("每个工位都是独立作业空间，工位之间存在物理或作业上的分隔。典型造船厂包含多个工位。本文假设造船厂由 m 个工位组成，每个工位 j 的尺寸为 Wj × Hj。对任意给定分段，必须同时作出以下决策：")
numbered(["分配到哪个工位；", "在工位内的位置和姿态；", "何时将分段放入工位；", "何时将分段从工位取出。"])
para("我们假设每个工位都有独立起重机，因此工位内作业可以分别进行。本年度竞赛涉及两类作业：ENTRY 和 EXIT，分别表示将分段放入工位和将分段从工位移出。对于某一天，每个工位的起重机操作员会收到当天需要执行的作业列表。我们不限制单日可执行的作业数量，因此当天工作开始前可以完成任意数量的作业。")
para("例如，考虑一个加工时间为 3 的分段，计划在第 5 天放入工位（第 5 天执行 ENTRY 作业）。那么，该分段最早在第 8 天可执行 EXIT 作业。换言之，该分段可在第 5 天到第 7 天加工。注意，在这种情况下，作业顺序同样重要，因为每个作业都会改变工位内的空间状态。尽管如此，我们假设所有 EXIT 作业必须先于任何 ENTRY 作业完成。对于同一类型的作业，算法应决定其执行顺序。")

h2("1.4 分段")
para("给定总计 n 个分段。每个分段由多个多边形层构成三维结构。定义每一层的多边形不一定是凸多边形。例如，一个由两层组成、每层均为矩形的分段可用顶视图、正视图和右视图表示。顶视图展示从上方看到的平面形状，正视图展示从前方看到的形状，右视图展示从右侧看到的形状。")
para("假设每个分段 i 由 Ki 层组成，并且所有层高度相同。注意，不能存在“空”层。此外，任意相邻两层都保证在物理上相连，因此不可能出现“悬浮”层。")
para("放置分段时，还必须确定分段的姿态。对于本竞赛，我们提供的算例中，每个分段具有预先给定数量的可能姿态；分段 i 的姿态数记为 Oi。例如，原文图 5 展示了一个具有 8 个可能姿态选项的分段。")
para("每个分段 i 还具有工作量 Li 和针对各工位的偏好分数 Sij。工作量表示该分段需要完成的工作量；如果各工位总工作量方差较小，则该解更受偏好。偏好分数 Sij 表示分段 i 被分配到工位 j 的偏好程度。")

h2("1.5 需要作出的决策")
para("对每个分段 i，必须作出以下决策：")
bullet("分配到工位 j；")
bullet("在工位内的放置位置；")
bullet("选择姿态；")
bullet("进入时间 ENTRYi 和离开时间 EXITi。")

h2("1.6 约束")
para("约束主要分为三类。第一类涉及每个分段分配到某个工位，并保证存在 ENTRY/EXIT 作业。第二类是时间约束，确保分段只有在可用之后并满足至少所需加工时间时才完成相关工作。第三类涉及分段在工位内的空间可行性。由于起重机作业可在当天工作时间开始前执行，一个具有 ENTRYi 和 EXITi 的分段 i 在区间 [ENTRYi, EXITi) 内占用其被分配的工位。")

h3("1.6.1 分配约束")
para("<b>分配约束：</b>每个分段必须被分配到且仅分配到一个工位。不能存在未分配分段。")
para("<b>作业约束：</b>每个分段必须恰好有一次 ENTRY 作业和一次 EXIT 作业。分段一旦放入工位，就不能再移动或旋转。")

h3("1.6.2 时间约束")
para("<b>释放时间约束：</b>分段不能早于其释放时间开始：ENTRYi ≥ Ri。")
para("<b>加工时间约束：</b>分段的工作必须在离开前完成：EXITi - ENTRYi ≥ Pi。")
para("注意，在所需加工时间结束后，分段可以继续“停留”在工位中。如果其他分段阻碍其离开，就可能发生这种情况。如果离开时间 EXITi 超过交期 Di，则产生正的延期。通常分段满足 Di - Ri > Pi，这意味着存在一定“松弛”时间，可以在考虑工位中其他分段的情况下，为该分段确定更好的 ENTRY 和 EXIT 时间。")

h3("1.6.3 空间约束")
para("令 P^{o,x,y}_{i,l} 表示分段 i 的第 l 层多边形，在姿态 o 下放置于位置 (x, y) 后的形状。考虑同一天位于同一工位的两个分段 i1 和 i2。若 int(P^{o1,x1,y1}_{i1,l}) ∩ int(P^{o2,x2,y2}_{i2,l}) ≠ ∅，则称两个分段 i1 和 i2 在该层发生碰撞，其中 int(·) 表示闭多边形的内部点集合。换言之，若对任意层 l 均有 int(P^{o1,x1,y1}_{i1,l}) ∩ int(P^{o2,x2,y2}_{i2,l}) = ∅，则两个分段无碰撞。注意，允许两个分段共享多边形边界而仍被视为无碰撞。")
para("定义函数 C(i1,l1,o1,x1,y1,i2,l2,o2,x2,y2)：若两个对应层多边形内部交集为空，则 C = 0；否则 C = 1。")
para("对于任意日期 t 和工位 j ∈ M，定义集合 N(t,j) := { i ∈ N : ENTRYi ≤ t < EXITi 且 i 被分配到 j }。也就是说，N(t,j) 是在时间 t 停留于同一工位 j 的分段子集。")
para("<b>工位容纳约束：</b>每个分段必须完全包含在其被分配的工位内。原文图 7(b) 展示了违反该约束的两个分段。")
para("<b>同层无碰撞约束：</b>对于任意日期 t、工位 j，以及 N(t,j) 中任意两个不同分段 i1、i2，决策变量 (o1,x1,y1,o2,x2,y2) 必须满足 C(i1,l,o1,x1,y1,i2,l,o2,x2,y2)=0，对所有 l = 1,2,...,min{Ki1,Ki2} 成立。直观地说，同一日期同一工位内的两个分段，如果它们在相同高度层的形状无碰撞，则空间上可行。原文图 7(a) 中，两个分段虽然从顶视图看似重叠，但仍为空间可行；图 7(c) 则展示了空间不可行的情况。")
para("<b>起重机作业约束：</b>为了在工位中放入或移出分段，起重机必须能够使分段垂直移动且不受干涉。假设对任意日期 t 和工位 j，分段 i1 的起重机作业（ENTRY 或 EXIT）仅在以下条件下可行：对任何 i2 ∈ N(t,j) \\ {i1}、l1 = 1,2,...,Ki1、l2 = 1,2,...,Ki2，只要 l1 ≤ l2，就有 C(i1,l1,o1,x1,y1,i2,l2,o2,x2,y2)=0。直观地说，若要放入或取出一个分段，该分段的各层必须与其他分段相同或更高层的形状空间可行。原文图 7(d) 展示了当 Block 1 已存在时，Block 2 若被放入或取出会违反起重机作业约束。相反，即使 Block 2 已存在，Block 1 也可以被起重机吊运。")

h2("1.7 目标函数")
para("目标是最小化三个指标的加权组合：")
para("<b>总延期：</b>所有分段延期之和。Z1 := Σ_{i=1}^{n} Ti。")
para("<b>工作量不平衡：</b>跨工位最大归一化工作量不平衡。Z2 定义为任意两个不同工位 j1、j2 的归一化总工作量差的最大绝对值：Z2 := max_{j1,j2∈M, j1≠j2} | uj1 Σ_{i∈N(j1)} Li - uj2 Σ_{i∈N(j2)} Li |。")
para("其中 N(j) ⊆ N 是被分配到工位 j 的分段集合，uj 是该工位的权重。该值定义为所有工位平均面积除以该特定工位面积：uj = ((Σ_{k∈M} Wk × Hk) / m) / (Wj × Hj)。较大的工位具有较小权重，这反映了即使分段工作量相同，将分段放入较大工位也会降低拥挤程度。")
para("<b>总偏好损失：</b>被分配工位的偏好分数损失总和。Z3 := Σ_{j∈M} Σ_{i∈N(j)} (Smax_i - Sij)，其中 Smax_i := max_{j∈M}{Sij}。注意，如果所有分段都被分配到其偏好分数最高的工位，则 Z3 = 0。")
para("因此，需要最小化函数 w1 Z1 + w2 Z2 + w3 Z3，其中 w1、w2 和 w3 是给定的非负权重参数。")

h1("2 问题实例定义")
para("参赛者将获得由 OGC 委员会生成的“训练”问题实例。这些实例被设计为尽可能接近真实造船问题，并包含多种挑战。例如，有些实例包含很多分段，而有些实例的释放时间/交期安排更加紧张。我们期望参赛者在设计算法时考虑这些不同挑战，使所得算法能在更广泛场景中表现良好。")
para("单个问题实例以 JSON 格式给出，如下所示：")
code(r'''
{
  "name": "training_problem_01",
  "bays": [
    {"width": 125, "height": 15},
    {"width": 71, "height": 18},
    {"width": 140, "height": 25}
  ],
  "blocks": [
    {
      "release_time": 37,
      "due_date": 44,
      "processing_time": 7,
      "workload": 20,
      "bay_preferences": [19, 26, 55],
      "shape": [
        {
          "orientation": 0,
          "layers": [
            [[0.0,0.0], [0.8093,5.4723], [1.2955,11.0993], ...],
            [[-3.0413,0.3435], [0.5671,-0.064], [4.8185,3.4301], ...]
          ]
        },
        {
          "orientation": 1,
          "layers": [
            [[0.0,0.0], [-3.2972,4.4418], [-6.9323,8.7645], ...],
            [[-2.3934,-1.9076], [0.4463,0.3558], [0.9818,5.8327], ...]
          ]
        },
        ...
      ]
    },
    {
      "release_time": 42,
      "due_date": 49,
      "processing_time": 5,
      "workload": 11,
      "bay_preferences": [0, 72, 28],
      "shape": ...
    },
    ...
  ],
  "weights": {"w1": 26667, "w2": 10, "w3": 300}
}
''')
para("清单 1 展示了 JSON 文件中的问题实例示例。问题实例文件由四部分组成：(1) 问题名称（\"name\"），(2) 工位列表（\"bays\"），(3) 分段列表（\"blocks\"），(4) 目标函数权重（\"weights\"）。")
para("假设工位索引从 0 到 m-1，其中 m 为工位数量。每个工位 0 ≤ j ≤ m-1 的尺寸可以不同。例如，工位 0 的尺寸为 125 × 15。")
para("类似地，分段索引从 0 到 n-1。例如，分段 0 的释放时间为 37，交期为 44，工位偏好为 19、26 和 55，即 S00=19、S01=26、S02=55。注意，对单个分段而言，所有工位的偏好分数之和始终为 100。所有与时间相关的值和偏好分数始终为整数。")
para("分段的 \"shape\" 描述每个姿态下的各层多边形。每个姿态是一个字典，包含姿态 ID（\"orientation\"）和层多边形列表（\"layers\"）。姿态 ID 始终为整数。层多边形列表包含每一层的顶点对，并按从最低层到最高层排序。例如，分段 0 的姿态 ID 0 由两层组成：layer 0 定义为 [[0.0,0.0],[0.8093,5.4723],[1.2955,11.0993],...]，layer 1 定义为 [[-3.0413,0.3435],[0.5671,-0.064],[4.8185,3.4301],...]。")
para("注意，第一层（layer 0）的第一个顶点始终为 [0.0,0.0]。我们称该顶点为参考点。同一姿态形状中的所有其他顶点都相对于该参考点。当算法确定分段位置为 (x,y) 时，分段形状的顶点位置会从工位原点平移 (x,y)。原文图 8 展示了工位和分段的几何关系。分段位置通过将参考点平移到 (x,y) 来指定，同时保持各层其他顶点相对于参考点的位置不变。因此，当分段姿态不同时，分段参考点的相对位置并不总在左下角。")
para("除参考点外，层的顶点可以具有小数位置，最多四位有效数字。由于层形状可能非常不规则，检查分段之间空间碰撞时可能出现数值不稳定。强烈建议至少在算法最终阶段使用所提供 utils.py 中的函数，因为评估服务器也会使用这些函数检查解的可行性。")
para("问题实例和算法解中的所有索引（包括工位和分段）均从 0 开始。请注意，与此相反，第 1 节中的正式问题定义使用从 1 开始的索引。作出这一区分是为了让算法代码和工具函数更符合 Python 使用习惯。")

h1("3 算法提交与评估")
para("团队应通过向 submission@optichallenge.com 发送电子邮件，将算法代码提交到评估服务器。算法会在专用服务器上的“隐藏”问题实例上评估，其结果会与其他团队结果比较排名，并生成排行榜。排行榜将在竞赛网页上提供。")

h2("3.1 算法提交")
para("向评估服务器提交算法代码时，必须满足以下要求：")
bullet("邮件应发送至 submission@optichallenge.com。")
bullet("邮件应从注册时使用的邮箱地址发送。")
bullet("邮件应包含单个 zip 文件作为附件。")
bullet("zip 文件应包含 myalgorithm.py。")
bullet("如果 zip 文件中包含 utils.py，则该文件不得被修改。（运行算法前它会被覆盖。）")
bullet("myalgorithm.py 应位于解压后文件的根目录中，不能放在子文件夹内。")
bullet("zip 文件大小不得超过 15 MB。")
bullet("若上一次已接受提交的时间尚未早于预定义冷却期（12 小时），则不能接受新的提交。")
para("任何不满足上述任一规则的提交都将被拒绝。服务器在接受提交前会执行额外完整性检查（例如检查 zip 文件是否损坏），以确保提交的算法代码有效。一旦提交被接受，算法代码将被执行以求解隐藏实例。所有结果评估均基于最新一次被接受的提交。")
para("但需要注意，提交被接受并不保证算法会产生正确结果。算法仍可能崩溃，或因缺失依赖而无法执行。无论成功或失败，最新一次被接受的提交都会用于排行榜，因此团队应确保满足所有提交要求。竞赛系统会回复提交邮件，说明接受/拒绝状态；若被拒绝，会简要说明拒绝原因。团队在修正拒绝原因后可以立即重新提交。冷却计时器仅在提交被接受后开始。")
para("某些邮件服务提供商会阻止附件中某些潜在恶意扩展名，例如 *.dll、*.vb 和 *.exe。团队有责任确保评估系统能够安全访问附件文件。")
para("提交期的确切开始和结束时间将在竞赛网页上公告。竞赛期间允许的提交次数没有上限。不过，如果认定某些团队滥用提交系统，竞赛委员会保留暂停甚至禁止这些团队提交的权利。我们期望各团队公平、尊重地使用提交系统。")

h2("3.2 算法评估服务器")
para("团队应使用训练问题开发算法。提交的算法代码会在隐藏问题上执行并用于评估。评估服务器规格如下：")
bullet("AMD Ryzen Threadripper PRO 9955WX")
bullet("Ubuntu 24.04 LTS")
para("算法会受到时间限制；不同问题的时间限制可能不同。隐藏评估问题的时间限制仅在竞赛结束后披露。预计典型时间限制从几分钟到半小时不等，以墙钟时间计量。由于参赛团队开发环境规格与服务器规格不同，算法应谨慎监控自身内部已用时间并避免超限。任何未能在时间限制内产生解的执行，都会被视为算法崩溃或故障。")
para("为保证公平竞赛，提交算法还受到以下约束：")
bullet("执行期间不得访问外部互联网。")
bullet("不得访问执行文件夹以上的父目录。")
bullet("最多使用 4 个 CPU 核心（400% CPU 使用率）。")
bullet("最多使用 16 GB 内存。")
para("违反这些约束可能导致取消资格。评估时会使用 firejail 和 cpulimit 执行互联网阻断和 CPU 核心限制。算法不得与这些工具冲突。")
para("提交算法会在隐藏问题上运行，结果每小时汇总一次。在每个汇总时间点，系统会基于已在所有问题上产生结果的算法生成排行榜，并发布到网站上。注意，“提交时间”可能不同于“算法执行完成时间”，因为评估服务器维护一个提交队列，并按先到先服务原则处理。算法执行完成后，团队会收到提交系统的回复邮件。")

h2("3.3 排行榜")
para("排行榜按分数排名。对每个隐藏测试实例，根据算法产生的解分配如下分数：")
bullet("-1：如果解不可行、算法超时或崩溃。")
bullet("R - nb：如果解可行。其中 R 是被评估团队数量，nb 是在该问题上得到严格更优目标值的团队数量。")
para("排行榜排名由排行榜生成时所有问题的总分决定。解的可行性将使用所提供 utils.py 模块中的 checkfeasibility() 函数检查。一旦证明解可行，系统还会计算其目标函数值。")
para("请注意，最终获胜者除排行榜排名外，还会考虑书面报告和展示。因此，最终评判基于三项主要标准：排行榜排名、技术报告和展示。组织委员会保留调整最终标准权重的权利。尽管如此，我们力求在原始算法性能与新的科学贡献之间取得平衡。因此，即使新颖思想或理论创新未能完全转化为算法性能，也会受到重视。")

h1("4 算法开发与基线")
para("本节说明如何使用所提供的基线算法作为示例，为竞赛编写算法代码。")

h2("4.1 开发环境")
para("提交前，每个团队应在自己的机器上实现并测试算法。本节说明如何构建与评估服务器相似的 Python 环境。")
para("提交的算法将在由 miniforge 创建的 conda 环境中运行。用于创建服务器 conda 环境的环境文件可从竞赛网页下载。")
para("该 conda 环境中一些重要 Python 包及其版本如下：")
code(r'''
- python 3.12
- jupyterlab 4.4.1
- notebook 7.4.1
- ipympl 0.9.7
- pandas 2.2.3
- networkx 3.4.2
- scipy 1.15.2
- scikit-learn 1.6.1
- numba 0.61.0
- cython 3.0.10
- openjdk 17
- dotnet-runtime 8
- pyqt6 6.11.0
- ortools 9.15.6755
- gurobipy 13.0.2
- xpress 9.8.1
- gymnasium 1.2.3
- torch 2.11.0
- torchvision 0.26.0
- tensorflow 2.21.0
- keras 3.14.0
- shapely 2.1.2
''')
para("团队可以通过将所有所需文件压缩进一个提交归档文件，使用其他 Python 包或库。视硬件/操作系统而定，环境创建可能失败（尤其涉及 pytorch、tensorflow 等时）。如果不使用这些可能导致问题的包，可从提供的 yml 文件中移除它们后重试。该 conda 环境用于提高与评估服务器的兼容性，但不是强制要求；不同操作系统上的实际行为仍可能不同。一般 conda/Python 问题应由团队自行处理。")
para("可请求安装算法所需的额外包。组织委员会将决定是否安装被请求的包。竞赛将建立 Discord 服务器，用于参赛者提问和请求。加入 Discord 服务器的说明请参见竞赛网页。")
para("注意，虽然机器学习相关包可直接使用，但评估服务器没有专用 GPU。预计只要机器学习相关算法能在 CPU 上运行，就允许使用。")
para("在 Gurobi 和 FICO 的慷慨支持下，提交可使用以下商业 MIP 求解器：")
bullet("Gurobi 13.0.2")
bullet("Xpress 9.8.1")

h2("4.2 基线算法")
para("我们提供了一个简单贪心算法，可在竞赛网页获得，用于帮助团队开发自己的算法。myalgorithm.py 是算法入口点。评估服务器会查找该文件以及函数 algorithm(probinfo, timelimit=60)，如下所示。")
code(r'''
def algorithm(prob_info, timelimit=60):
    """
    This is a template for the custom algorithm.
    The function signature must not be changed or removed, but you can define
    extra functions or modules that are used in this function.
    The `prob_info` is a dictionary containing the problem information, and
    `timelimit` is the algorithm's time limit in seconds.
    The function should return a solution in the format specified in the
    problem statement.
    Please refer to baseline_greedy.py for an example implementation of a
    simple greedy algorithm. You can use it as a starting point or reference
    for your own algorithm.
    """
    # You can import other modules or define extra functions here.
    import baseline_greedy

    return baseline_greedy.greedyalgorithm(prob_info, timelimit)
''')
para("函数 algorithm(probinfo, timelimit=60) 应返回一个 Python 字典，其中包含给定问题 probinfo 的解信息。解字典应具有如下结构：")
code(r'''
{
  "operations": {
    "0": [
      {"type": "ENTRY", "block_id": 48, "bay_id": 1, "x": 0, "y": 0, "orient_idx": 0},
      {"type": "ENTRY", "block_id": 53, "bay_id": 0, "x": 0, "y": 0, "orient_idx": 0}
    ],
    "1": [
      {"type": "ENTRY", "block_id": 19, "bay_id": 2, "x": 37, "y": 0, "orient_idx": 2},
      {"type": "ENTRY", "block_id": 66, "bay_id": 2, "x": 22, "y": 0, "orient_idx": 0},
      ...
    ],
    ...,
    "28": [
      {"type": "EXIT", "block_id": 25, "bay_id": 2},
      {"type": "EXIT", "block_id": 31, "bay_id": 1},
      {"type": "ENTRY", "block_id": 15, "bay_id": 0, "x": 106, "y": 0, "orient_idx": 0},
      {"type": "ENTRY", "block_id": 35, "bay_id": 2, "x": 13, "y": 0, "orient_idx": 0},
      {"type": "ENTRY", "block_id": 44, "bay_id": 0, "x": 19, "y": 0, "orient_idx": 0}
    ],
    ...
  }
}
''')
para("解字典应只有一个键 \"operations\"，其值是另一个表示每日作业的字典。每日作业字典的键是日期（或时间段）。例如，\"0\"、\"1\" 和 \"28\" 是日期索引。不需要包含所有日期索引；只需指定有作业的日期。每个日期索引对应一个作业列表。")
para("作业有两种类型：\"EXIT\" 和 \"ENTRY\"。每日作业数量没有限制。但是，任何 \"EXIT\" 作业都应在 \"ENTRY\" 作业之前执行，如示例中 \"28\" 的作业所示。")
para("如示例所示，所有数字都应为整数。特别地，分段位置（\"x\" 和 \"y\"）不能为小数。评估系统在进行可行性检查前总会对位置值取整；可行性检查可通过调用 utils.checkfeasibility(probinfo, solution) 完成。")
para("基线实现了基于 EDD（最早交期优先）规则的贪心算法。下一个待分配分段为交期最早的分段，并被放置在某个“候选点”上；候选点是 AABB（轴对齐包围盒）的右下顶点。由于第一阶段忽略了起重机约束，得到的解可能不可行。基线算法会简单地把不可行分段移动到较晚日期，即工位被清空时。团队可以阅读基线代码，并将其作为起点。")

h3("4.2.1 使用其他编程语言")
para("允许使用非 Python 语言和库。必须将所有所需二进制文件和库包含在 zip 中，并从 myalgorithm.py 调用它们。为了保持公平并避免改变全局执行环境，组织者会谨慎考虑是否安装系统级语言和库。对于非 Python 实现，团队负责将其提交中的所有内容本地化，确保不影响其他团队，并确保与第 3.2 节给出的服务器环境兼容。其他非 Python 语言的一般说明如下：")
bullet("<b>C/C++：</b>先在 Linux/Ubuntu 24.04 上编译，然后将生成的 .so 或可执行文件提交到 zip 中。服务器端不会执行编译。")
bullet("<b>Java：</b>评估服务器上可用的 Java 运行时如下：")
code(r'''
openjdk 17.0.18-internal 2026-01-20
OpenJDK Runtime Environment (build 17.0.18-internal+0-adhoc.conda.src)
OpenJDK 64-Bit Server VM (build 17.0.18-internal+0-adhoc.conda.src, mixed mode, sharing)
''')
bullet("<b>.NET framework：</b>评估服务器上可用的 .NET 运行时如下：")
code(r'''
Host:
  Version: 8.0.15
  Architecture: x64
  Commit: 50c4cb9fc3
  RID: linux-x64
''')

h2("4.3 算法测试器与解可视化")
para("本节介绍一种简单方式来测试算法并可视化解。首先，从竞赛网站下载并将 algtester.zip 解压到合适文件夹。然后，激活 ogc2026 conda 环境并运行 python algtesterapp.py。你会看到类似原文图 9 的窗口。选择要求解的问题实例，然后指定包含算法文件（包括 myalgorithm.py）的目录。")
para("可在 “Problem” 标签页中查看问题、工位和分段详情。“Solution” 标签页将展示所选算法对该问题的解。特别地，工位中分段的布置会以截面视图可视化。注意，该应用作为可能有帮助的参考工具提供。如果团队在使用该应用和基线算法时遇到任何 bug，欢迎报告。")

h1("5 竞赛形式与政策")
para("Optimization Grand Challenge 2026 分为两个阶段：预赛阶段和决赛阶段。参赛者可以自由采用任何方法，包括数学优化、机器学习、启发式算法或混合方法来求解问题。")
para("<b>排行榜政策。</b> 在每个阶段中，排行榜以层级（例如 top 10、top 20、top 30）而不是精确名次显示排名。每个阶段的精确最终排名只会在该阶段所有评估完成后公布。")

h2("5.1 预赛阶段")
numbered([
    "<b>自动评估。</b> 参赛者将算法代码提交到竞赛服务器，服务器自动执行代码并评估性能。排行榜会更新以反映最新层级排名。",
    "<b>晋级决赛。</b> 基于自动评估结果以及组织委员会进行的代码验证，排名靠前的 30 到 40 支团队（可能变更）将被选入决赛阶段。预赛最终排名会在该阶段结束后公布。",
])

h2("5.2 决赛阶段")
numbered([
    "<b>自动评估。</b> 与预赛阶段相同，参赛者将算法代码提交到竞赛服务器，进行自动执行和基于层级的评分。",
    "<b>技术报告提交。</b> 所有决赛团队必须按指定格式提交技术报告，描述其算法。组织委员会会单独审查提交代码的完整性和质量，以及技术报告。",
    "<b>展示。</b> 决赛团队必须在组织委员会面前展示其方法和结果，该展示也会被纳入最终评估。",
    "<b>最终选择。</b> 所有评估完成后，组织委员会会综合审查自动评分、技术报告、代码评估和展示，以确定最终获奖团队。完整最终排名将在此时公布。",
])

h2("5.3 评估、披露与诚信")
para("具体评估标准和程序由组织委员会自行决定并管理。除获奖团队最终排名外，个人/单队评估结果不会披露。")
para("决赛团队提交的所有算法代码和技术报告都将公开披露；因此，所有提交代码必须具备作为开源发布的资格。参赛即表示团队同意此类披露。")
para("即使最终结果已经公布，如果发现或报告并经组织委员会审查证实存在任何不当行为，包括但不限于抄袭、未披露使用受限资源或其他违反竞赛规则的行为，奖项也可能被撤销。")

h1("6 组织委员会")
para("Optimization Grand Challenge 2026 由以下人员组织和运营：")
bullet("Kyungsik Lee（Seoul National University，主席）")
bullet("Chungmok Lee（Hankuk University of Foreign Studies）")
bullet("Jonghoon Woo（Seoul National University）")
bullet("Chankmug Kang（Soongsil University）")
bullet("Seulgi Joung（Ajou University）")
bullet("Yunwoo Jung（LG CNS）")
bullet("Gibeak Ahn（LG CNS）")
bullet("Jerimi Lee（LG CNS）")


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("FangSong", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawCentredString(A4[0] / 2, 10 * mm, f"中文翻译版 - 第 {doc.page} 页")
    canvas.restoreState()


doc = SimpleDocTemplate(
    OUT,
    pagesize=A4,
    rightMargin=18 * mm,
    leftMargin=18 * mm,
    topMargin=17 * mm,
    bottomMargin=18 * mm,
    title="OGC 2026 Problem Statement 中文翻译",
    author="Codex",
)
doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
print(OUT)
