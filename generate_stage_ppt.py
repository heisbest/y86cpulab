"""生成“Y86-64 六阶段数据流”七页汇报 PPT。"""

from pathlib import Path
from xml.sax.saxutils import escape
import zipfile


OUT = Path(__file__).with_name("Y86-64_六阶段数据流汇报.pptx")
W, H = 12192000, 6858000  # 16:9

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"

NAVY = "13233D"
BLUE = "2D6CDF"
TEAL = "00A6A6"
GOLD = "F5A623"
INK = "213047"
MUTED = "607089"
BG = "F6F8FC"
WHITE = "FFFFFF"
LINE = "DCE4F0"
PALE_BLUE = "EAF1FF"
PALE_TEAL = "E7F7F5"
PALE_GOLD = "FFF4DD"
STAGE_COLORS = [BLUE, TEAL, GOLD, "8B5CF6", "E45756", "3B82F6"]


def xml_header(body):
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' + body


def solid(color):
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'


def line(color="none"):
    if color == "none":
        return '<a:ln w="0"><a:noFill/></a:ln>'
    return f'<a:ln w="12700">{solid(color)}</a:ln>'


def shape(shape_id, name, x, y, cx, cy, fill, text="", size=1800,
          color=INK, bold=False, align="l", radius=False, margin=90000):
    geom = "roundRect" if radius else "rect"
    paras = []
    lines = text.split("\n") if text else [""]
    for i, item in enumerate(lines):
        item = escape(item)
        spacing = '<a:spcBef><a:spcPts val="180"/></a:spcBef>' if i else ''
        paras.append(
            f'<a:p><a:pPr algn="{align}">{spacing}</a:pPr>'
            f'<a:r><a:rPr lang="zh-CN" sz="{size}"'
            f' b="{1 if bold else 0}" dirty="0" smtClean="0">'
            f'<a:latin typeface="Aptos"/><a:ea typeface="Microsoft YaHei"/>'
            f'</a:rPr><a:t>{item}</a:t></a:r></a:p>'
        )
    return f'''<p:sp>
      <p:nvSpPr><p:cNvPr id="{shape_id}" name="{escape(name)}"/>
      <p:cNvSpPr/><p:nvPr/></p:nvSpPr>
      <p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
      <a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>{solid(fill)}{line()}</p:spPr>
      <p:txBody><a:bodyPr wrap="square" lIns="{margin}" rIns="{margin}" tIns="{margin}" bIns="{margin}"/>
      <a:lstStyle/>{''.join(paras)}</p:txBody></p:sp>'''


def base_slide(title, subtitle, index):
    shapes = []
    sid = 2
    shapes.append(shape(sid, "背景", 0, 0, W, H, BG)); sid += 1
    shapes.append(shape(sid, "顶栏", 0, 0, W, 260000, NAVY)); sid += 1
    shapes.append(shape(sid, "栏目", 520000, 560000, 2600000, 390000, PALE_BLUE,
                        "Y86-64 · 六阶段数据流", 1150, BLUE, True, "c", True)); sid += 1
    shapes.append(shape(sid, "标题", 520000, 1020000, 11100000, 520000, BG,
                        title, 2550, NAVY, True)); sid += 1
    shapes.append(shape(sid, "副标题", 520000, 1550000, 11100000, 330000, BG,
                        subtitle, 1150, MUTED)); sid += 1
    shapes.append(shape(sid, "页脚线", 520000, 6370000, 11100000, 12000, LINE)); sid += 1
    shapes.append(shape(sid, "页脚", 520000, 6480000, 11100000, 190000, BG,
                        f"第 {index} / 7 页    ·    valE：Execute 结果    ·    valM：Memory 读取结果", 900, MUTED))
    return shapes, sid


def stage_cards(title, subtitle, stages, index, note=""):
    shapes, sid = base_slide(title, subtitle, index)
    x0, y0, gap = 520000, 2110000, 180000
    card_w = (11100000 - 2 * gap) // 3
    card_h = 1900000
    for i, (stage, body) in enumerate(stages):
        col, row = i % 3, i // 3
        x = x0 + col * (card_w + gap)
        y = y0 + row * (card_h + 190000)
        shapes.append(shape(sid, f"卡片{i}", x, y, card_w, card_h, WHITE, "", 1000, INK, False, radius=True)); sid += 1
        shapes.append(shape(sid, f"阶段{i}", x, y, card_w, 390000, STAGE_COLORS[i],
                            f"{i + 1}. {stage}", 1250, WHITE, True, "c", True)); sid += 1
        shapes.append(shape(sid, f"说明{i}", x + 110000, y + 480000, card_w - 220000, card_h - 570000,
                            WHITE, body, 1050, INK, False, "l", False, 20000)); sid += 1
    if note:
        shapes.append(shape(sid, "提示", 520000, 6060000, 11100000, 250000, PALE_GOLD,
                            note, 900, INK, False, "c", True)); sid += 1
    return shapes


def dual_flow_slide(title, subtitle, left_title, left_lines, right_title, right_lines, index, note=""):
    shapes, sid = base_slide(title, subtitle, index)
    cards = [(520000, left_title, left_lines, PALE_BLUE, BLUE),
             (6250000, right_title, right_lines, PALE_TEAL, TEAL)]
    for x, heading, lines, pale, accent in cards:
        shapes.append(shape(sid, heading + "底", x, 2120000, 5670000, 3730000, WHITE, "", 1000, INK, False, radius=True)); sid += 1
        shapes.append(shape(sid, heading, x, 2120000, 5670000, 480000, accent, heading, 1550, WHITE, True, "c", True)); sid += 1
        y = 2730000
        for n, (stage, detail) in enumerate(lines, 1):
            shapes.append(shape(sid, f"{heading}{n}号", x + 230000, y, 480000, 410000, pale,
                                str(n), 1200, accent, True, "c", True)); sid += 1
            shapes.append(shape(sid, f"{heading}{n}正文", x + 810000, y, 4520000, 410000, WHITE,
                                f"{stage}：{detail}", 980, INK)); sid += 1
            y += 490000
    if note:
        shapes.append(shape(sid, "提示", 520000, 6060000, 11100000, 250000, PALE_GOLD,
                            note, 900, INK, False, "c", True)); sid += 1
    return shapes


def triple_flow_slide(title, subtitle, flows, index, note=""):
    shapes, sid = base_slide(title, subtitle, index)
    xs = [520000, 4300000, 8080000]
    accents = [BLUE, TEAL, GOLD]
    pales = [PALE_BLUE, PALE_TEAL, PALE_GOLD]
    for col, (heading, lines) in enumerate(flows):
        x = xs[col]
        shapes.append(shape(sid, heading + "底", x, 2120000, 3500000, 3730000, WHITE, "", 1000, INK, False, radius=True)); sid += 1
        shapes.append(shape(sid, heading, x, 2120000, 3500000, 450000, accents[col], heading, 1400, WHITE, True, "c", True)); sid += 1
        y = 2700000
        for n, text in enumerate(lines, 1):
            shapes.append(shape(sid, f"{heading}{n}", x + 160000, y, 3180000, 410000,
                                pales[col] if n % 2 else WHITE, f"{n}. {text}", 850, INK, False, radius=True)); sid += 1
            y += 460000
    if note:
        shapes.append(shape(sid, "提示", 520000, 6060000, 11100000, 250000, PALE_GOLD,
                            note, 900, INK, False, "c", True)); sid += 1
    return shapes


SLIDES = [
    dual_flow_slide(
        "① 控制与空操作：halt / nop", "不传送数据；一个停止执行，一个只让 PC 顺序前进。",
        "halt（00）", [
            ("Fetch", "识别 icode=I_HALT，ifun=0"),
            ("状态", "stat=HLT，立即停止本条后续阶段"),
            ("Decode", "不执行"), ("Execute", "不执行"),
            ("Memory / Write back", "不执行"), ("Update PC", "不执行，PC 保持当前地址"),
        ],
        "nop（10）", [
            ("Fetch", "识别 I_NOP，valP=pc+1"),
            ("Decode", "valA=0，valB=0"), ("Execute", "不产生有效结果"),
            ("Memory", "无操作"), ("Write back", "不写寄存器"),
            ("Update PC", "pc=valP"),
        ], 1, "halt 是正常终止；nop 常用于填充或对齐。"),
    stage_cards(
        "② 条件寄存器传送：cmovXX", "代表指令：cmovne %rax, %rbx。条件由上一条 OPq 留下的 ZF/SF/OF 决定。", [
            ("Fetch", "rA=RAX，rB=RBX\nifun=4（cmovne）\nvalP=pc+2"),
            ("Decode", "valA=reg[RAX]\nvalB=0"),
            ("Execute", "valE=valA\ncnd=!ZF"),
            ("Memory", "无操作"),
            ("Write back", "cnd=1：reg[RBX]=valE\ncnd=0：不写 RBX"),
            ("Update PC", "pc=valP"),
        ], 2, "rrmovq 是 ifun=0 的特殊情况：cnd 恒为 1，因此总会复制。"),
    triple_flow_slide(
        "③ 数据传送：irmovq / rmmovq / mrmovq", "分别表示：立即数→寄存器、寄存器→内存、内存→寄存器。", [
            ("irmovq $42, %rdx", [
                "Fetch：rB=RDX，valC=42，valP=pc+10",
                "Decode：valA=0，valB=0",
                "Execute：valE=valC",
                "Memory：无操作",
                "Write back：reg[rB]=valE",
                "Update PC：pc=valP",
            ]),
            ("rmmovq %rax, 8(%rbx)", [
                "Fetch：rA=RAX，rB=RBX，valC=8",
                "Decode：valA=reg[RAX]，valB=reg[RBX]",
                "Execute：valE=valB+valC",
                "Memory：M[valE]=valA",
                "Write back：不写寄存器",
                "Update PC：pc=valP",
            ]),
            ("mrmovq 8(%rbx), %rax", [
                "Fetch：rA=RAX，rB=RBX，valC=8",
                "Decode：valB=reg[RBX]",
                "Execute：valE=valB+valC",
                "Memory：valM=M[valE]",
                "Write back：reg[rA]=valM",
                "Update PC：pc=valP",
            ]),
        ], 3, "rmmovq 与 mrmovq 都先用 valE 计算地址；差别在 Memory 阶段的读或写。"),
    dual_flow_slide(
        "④ 函数调用：call / ret", "call 压入返回地址并跳入函数；ret 弹出返回地址并回到调用点后。",
        "call target", [
            ("Fetch", "valC=目标地址，valP=返回地址"),
            ("Decode", "valB=reg[RSP]（旧栈顶）"),
            ("Execute", "valE=valB-8（新栈顶）"),
            ("Memory", "M[valE]=valP（压入返回地址）"),
            ("Write back", "reg[RSP]=valE"),
            ("Update PC", "pc=valC（进入函数）"),
        ],
        "ret", [
            ("Fetch", "识别 I_RET，valP=pc+1"),
            ("Decode", "valA=valB=reg[RSP]"),
            ("Execute", "valE=valB+8（恢复栈顶）"),
            ("Memory", "valM=M[valA]（读返回地址）"),
            ("Write back", "reg[RSP]=valE"),
            ("Update PC", "pc=valM（返回调用者）"),
        ], 4, "返回地址是 call 后的下一条指令地址，因此 ret 能准确回到调用点之后。"),
    dual_flow_slide(
        "⑤ 栈操作：pushq / popq", "栈向低地址增长；每个元素为 8 字节；%rsp 保存当前栈顶地址。",
        "pushq %rax", [
            ("Fetch", "rA=RAX，valP=pc+2"),
            ("Decode", "valA=reg[RAX]，valB=reg[RSP]"),
            ("Execute", "valE=valB-8（新栈顶）"),
            ("Memory", "M[valE]=valA（压入数据）"),
            ("Write back", "reg[RSP]=valE"),
            ("Update PC", "pc=valP"),
        ],
        "popq %rax", [
            ("Fetch", "rA=RAX，valP=pc+2"),
            ("Decode", "valA=valB=reg[RSP]"),
            ("Execute", "valE=valB+8（新栈顶）"),
            ("Memory", "valM=M[valA]（弹出数据）"),
            ("Write back", "RSP=valE；RAX=valM"),
            ("Update PC", "pc=valP"),
        ], 5, "特殊情况 popq %rsp：valM 最终覆盖 valE，符合题目给定规则。"),
    stage_cards(
        "⑥ 条件跳转：jXX", "代表指令：jne target。跳转条件与 cmovXX 一样，读取上一条 OPq 留下的条件码。", [
            ("Fetch", "icode=I_JMP，ifun=4\nvalC=target\nvalP=pc+9"),
            ("Decode", "不读寄存器\nvalA=0，valB=0"),
            ("Execute", "cnd=!ZF\nZF=0 表示不相等"),
            ("Memory", "无操作"),
            ("Write back", "不写寄存器"),
            ("Update PC", "cnd=1：pc=valC\ncnd=0：pc=valP"),
        ], 6, "jmp 是 ifun=0 的特殊情况：check_cond 返回 1，因此必定跳转。"),
    stage_cards(
        "⑦ 算术与逻辑：OPq", "代表指令：addq %rdx, %rax。OPq 包含 addq / subq / andq / xorq。", [
            ("Fetch", "icode=I_ALU，ifun=0\nrA=RDX，rB=RAX\nvalP=pc+2"),
            ("Decode", "valA=reg[RDX]\nvalB=reg[RAX]"),
            ("Execute", "valE=valB+valA\n更新 ZF、SF、OF"),
            ("Memory", "无操作"),
            ("Write back", "reg[RAX]=valE"),
            ("Update PC", "pc=valP"),
        ], 7, "OPq 的核心规则：运算结果总写回 rB；不同 ifun 只改变 Execute 中的运算方式。"),
]


def slide_xml(shapes):
    group = '''<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>
    <a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'''
    return xml_header(f'''<p:sld xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">
    <p:cSld><p:spTree>{group}{''.join(shapes)}</p:spTree></p:cSld>
    <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>''')


def rels(entries):
    body = ''.join(f'<Relationship Id="{i}" Type="{t}" Target="{target}"/>' for i, t, target in entries)
    return xml_header(f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>')


def package():
    overrides = [
        ('/ppt/presentation.xml', 'application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml'),
        ('/ppt/slideMasters/slideMaster1.xml', 'application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml'),
        ('/ppt/slideLayouts/slideLayout1.xml', 'application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml'),
        ('/ppt/theme/theme1.xml', 'application/vnd.openxmlformats-officedocument.theme+xml'),
        ('/docProps/core.xml', 'application/vnd.openxmlformats-package.core-properties+xml'),
        ('/docProps/app.xml', 'application/vnd.openxmlformats-officedocument.extended-properties+xml'),
    ] + [(f'/ppt/slides/slide{i}.xml', 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml') for i in range(1, 8)]
    content = xml_header('''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="xml" ContentType="application/xml"/>''' + ''.join(
        f'<Override PartName="{path}" ContentType="{ctype}"/>' for path, ctype in overrides) + '</Types>')

    pres_ids = ''.join(f'<p:sldId id="{256 + i}" r:id="rId{2 + i}"/>' for i in range(1, 8))
    presentation = xml_header(f'''<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">
    <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
    <p:sldIdLst>{pres_ids}</p:sldIdLst><p:sldSz cx="{W}" cy="{H}" type="wide"/>
    <p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle/></p:presentation>''')

    theme = xml_header(f'''<a:theme xmlns:a="{NS_A}" name="Y86 Theme"><a:themeElements>
    <a:clrScheme name="Y86"><a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1><a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>
    <a:dk2><a:srgbClr val="{NAVY}"/></a:dk2><a:lt2><a:srgbClr val="{BG}"/></a:lt2><a:accent1><a:srgbClr val="{BLUE}"/></a:accent1><a:accent2><a:srgbClr val="{TEAL}"/></a:accent2><a:accent3><a:srgbClr val="{GOLD}"/></a:accent3><a:accent4><a:srgbClr val="8B5CF6"/></a:accent4><a:accent5><a:srgbClr val="E45756"/></a:accent5><a:accent6><a:srgbClr val="3B82F6"/></a:accent6><a:hlink><a:srgbClr val="0563C1"/></a:hlink><a:folHlink><a:srgbClr val="954F72"/></a:folHlink></a:clrScheme>
    <a:fontScheme name="Y86"><a:majorFont><a:latin typeface="Aptos Display"/><a:ea typeface="Microsoft YaHei"/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/><a:ea typeface="Microsoft YaHei"/></a:minorFont></a:fontScheme>
    <a:fmtScheme name="Y86"><a:fillStyleLst/><a:lnStyleLst/><a:effectStyleLst/><a:bgFillStyleLst/></a:fmtScheme></a:themeElements></a:theme>''')

    master = xml_header(f'''<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">
    <p:cSld name="Master"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
    <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
    <p:sldLayoutIdLst><p:sldLayoutId id="1" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles/></p:sldMaster>''')
    layout = xml_header(f'''<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="blank" preserve="1">
    <p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>
    <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>''')

    core = xml_header('''<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Y86-64 六阶段数据流汇报</dc:title><dc:creator>Codex</dc:creator><dcterms:created xsi:type="dcterms:W3CDTF">2026-12-02T00:00:00Z</dcterms:created></cp:coreProperties>''')
    app = xml_header('''<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Codex</Application><Slides>7</Slides></Properties>''')

    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content)
        z.writestr('_rels/.rels', rels([('rId1', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument', 'ppt/presentation.xml'), ('rId2', 'http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties', 'docProps/core.xml'), ('rId3', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties', 'docProps/app.xml')]))
        z.writestr('docProps/core.xml', core)
        z.writestr('docProps/app.xml', app)
        z.writestr('ppt/presentation.xml', presentation)
        pres_rels = [('rId1', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster', 'slideMasters/slideMaster1.xml')]
        pres_rels += [(f'rId{2 + i}', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide', f'slides/slide{i}.xml') for i in range(1, 8)]
        z.writestr('ppt/_rels/presentation.xml.rels', rels(pres_rels))
        z.writestr('ppt/theme/theme1.xml', theme)
        z.writestr('ppt/slideMasters/slideMaster1.xml', master)
        z.writestr('ppt/slideMasters/_rels/slideMaster1.xml.rels', rels([('rId1', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout', '../slideLayouts/slideLayout1.xml'), ('rId2', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme', '../theme/theme1.xml')]))
        z.writestr('ppt/slideLayouts/slideLayout1.xml', layout)
        z.writestr('ppt/slideLayouts/_rels/slideLayout1.xml.rels', rels([('rId1', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster', '../slideMasters/slideMaster1.xml')]))
        for i, shapes in enumerate(SLIDES, 1):
            z.writestr(f'ppt/slides/slide{i}.xml', slide_xml(shapes))
            z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels', rels([('rId1', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout', '../slideLayouts/slideLayout1.xml')]))


if __name__ == '__main__':
    package()
    print(OUT)
