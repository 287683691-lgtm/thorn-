---
name: "word-format-optimizer"
description: "优化 Word 材料（WPS 打开）的格式，包括首行缩进、标题字体、行间距等行文规范。当用户提到优化材料格式、word格式调整、材料排版时触发。"
---

# Word 材料格式优化

本技能用于优化 Word 文档（主要为 WPS 打开的 .docx 文件）的格式，使其符合正式行文规范。

## 触发场景

当用户说以下类似内容时自动激活：
- "帮我优化一下这份材料的格式"
- "调整一下 word 格式"
- "排版一下这个文档"
- "按规范格式化这个材料"
- 任何涉及 Word/WPS 文档格式优化的请求

---

## 核心流程（两步走）

### 第 1 步：AI 智能分析文档结构，识别并重编号标题层级

**不要用正则硬匹配**，而是由 AI 阅读全文后，基于语义、上下文、内容特征综合分析：

1. 用 Python 脚本提取文档所有段落文本，带段落索引，输出给 AI 审阅
2. AI 根据以下维度判断每个段落的层级：
   - **语义角色**：是否为概括性/引导性语句？是否在引入一个新话题？
   - **内容特征**：字数是否较短（标题通常 5-30 字）？是否像一句完整的陈述句？
   - **上下文关系**：该段落前后的内容是否与其构成"总-分"关系？
   - **原始格式线索**：是否加粗？字号是否偏大？是否居中？是否已有编号痕迹？
3. AI 确定层级后，将标题**重编号**为标准格式：
   - 一级标题：`一、` `二、` `三、` ...（中文数字 + 顿号）
   - 二级标题：`（一）` `（二）` `（三）` ...（全角括号 + 中文数字 + 全角括号）
4. 如果原标题已有编号但格式不标准（如 `1.` `1、` `(1)` `第一` 等），去掉原编号，替换为标准格式
5. 如果原标题没有编号，在前面加上标准编号

### 第 2 步：Python 脚本执行格式批量设置

根据 AI 分析结果，用 python-docx 库对文档进行格式批量调整。

---

## 格式规范

### 总标题（文档标题）

- **字体**：方正小标宋_GBK
- **字号**：二号（22pt）
- **对齐方式**：居中
- **行间距**：固定值 36 磅
- **首行缩进**：无
- **段落间距**：段前 1 行，段后 1 行

### 一级标题（如：一、XXX）

- **字体**：黑体
- **字号**：三号（16pt）
- **行间距**：固定值 28 磅
- **首行缩进**：2 字符
- **段落间距**：段前 0.5 行，段后 0.5 行

### 二级标题（如：（一）XXX）

- **字体**：方正楷体_GBK
- **字号**：三号（16pt）
- **行间距**：固定值 28 磅
- **首行缩进**：2 字符
- **段落间距**：段前 0 行，段后 0 行

### 正文（含三级标题及其他所有内容）

- **字体**：方正仿宋_GBK
- **字号**：三号（16pt）
- **首行缩进**：2 字符
- **行间距**：固定值 28 磅
- **对齐方式**：两端对齐
- **段落间距**：段前 0 行，段后 0 行

### 表格

- 优化表格格式（边框、对齐、行高列宽自适应）
- **不修改表格内的文字内容和字体**
- 表内文字居中对齐

### 页面设置

- **页边距**：上 3.7cm，下 3.5cm，左 2.8cm，右 2.6cm
- **纸张大小**：A4（21.0cm × 29.7cm）
- **页码**：底部居中，宋体四号

---

## 格式规范速查表

| 层级 | 编号格式 | 字体 | 字号 | 行距 | 对齐 | 缩进 |
|------|----------|------|------|------|------|------|
| 总标题 | 无编号 | 方正小标宋_GBK | 二号 22pt | 36磅 | 居中 | 无 |
| 一级标题 | `一、` `二、` | 黑体 | 三号 16pt | 28磅 | 两端对齐 | 2字符 |
| 二级标题 | `（一）` `（二）` | 方正楷体_GBK | 三号 16pt | 28磅 | 两端对齐 | 2字符 |
| 正文 | 无 | 方正仿宋_GBK | 三号 16pt | 28磅 | 两端对齐 | 2字符 |
| 表格 | - | 不变 | 不变 | - | 居中 | - |

---

## 详细执行步骤

### 阶段一：提取文本供 AI 分析

1. 确认用户要处理的 Word 文件路径（.docx 格式）
2. 运行以下 Python 脚本提取段落文本：

```python
from docx import Document
import json

def extract_paragraphs(input_path):
    doc = Document(input_path)
    paragraphs = []
    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if not text:
            continue
        # 获取原始格式线索
        is_bold = all(run.bold for run in para.runs if run.text.strip()) if para.runs else False
        font_sizes = [run.font.size for run in para.runs if run.font.size]
        max_size = max(font_sizes) if font_sizes else None
        alignment = str(para.paragraph_format.alignment) if para.paragraph_format.alignment else None

        paragraphs.append({
            "index": i,
            "text": text,
            "length": len(text),
            "is_bold": is_bold,
            "max_font_size": str(max_size) if max_size else None,
            "alignment": alignment
        })

    print(json.dumps(paragraphs, ensure_ascii=False, indent=2))

extract_paragraphs("文件路径.docx")
```

3. AI 阅读输出结果，综合分析每个段落，输出层级判断结果，格式如下：

```json
{
  "title_index": 0,
  "level1_indices": [3, 8, 15],
  "level2_indices": [5, 6, 10, 12, 18]
}
```

### 阶段二：AI 重编号标题

AI 根据层级判断结果，为每个标题生成新文本：

- 如果原文本已有编号（如 `1.`、`1、`、`(1)`、`第一`、`一、` 等），**去掉原编号**，替换为标准格式
- 如果原文本无编号，在前面加上标准编号
- 示例：
  - `1. 项目背景` → `一、项目背景`
  - `（1）前期准备` → `（一）前期准备`
  - `总体情况`（AI 判定为一级标题）→ `一、总体情况`

### 阶段三：Python 脚本执行格式化

运行格式化脚本，传入 AI 分析的层级结果：

```python
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

# ===== 中文数字映射 =====
CN_NUMS = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十',
           '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十']

def set_font(run, font_name, font_size, bold=False):
    """设置字体"""
    run.font.size = Pt(font_size)
    run.font.bold = bold
    r = run._element
    rPr = r.find(qn('w:rPr'))
    if rPr is None:
        rPr = r.makeelement(qn('w:rPr'), {})
        r.insert(0, rPr)
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = rPr.makeelement(qn('w:rFonts'), {})
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), font_name)
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)

def set_line_spacing(paragraph, pt_value):
    """设置固定行间距"""
    pf = paragraph.paragraph_format
    pf.line_spacing = Pt(pt_value)
    pf.line_spacing_rule = 3  # EXACTLY

def set_first_line_indent(paragraph, pt_value):
    """设置首行缩进"""
    paragraph.paragraph_format.first_line_indent = Pt(pt_value)

def set_alignment(paragraph, alignment):
    """设置对齐方式"""
    paragraph.paragraph_format.alignment = alignment

def strip_old_number(text):
    """去掉原有编号，返回纯文本"""
    # 去掉 "一、二、..." 开头
    text = re.sub(r'^[一二三四五六七八九十]+、\s*', '', text)
    # 去掉 "（一）（二）..." 开头
    text = re.sub(r'^（[一二三四五六七八九十]+）\s*', '', text)
    # 去掉 "1. 2. ..." 开头
    text = re.sub(r'^\d+[\.\、]\s*', '', text)
    # 去掉 "(1) (2) ..." 开头
    text = re.sub(r'^\(\d+\)\s*', '', text)
    # 去掉 "第一，第二..." 开头
    text = re.sub(r'^第[一二三四五六七八九十]+[，、]\s*', '', text)
    return text.strip()

def update_paragraph_text(paragraph, new_text):
    """更新段落文本（保留第一个 run，清除其余）"""
    if paragraph.runs:
        paragraph.runs[0].text = new_text
        for run in paragraph.runs[1:]:
            run.text = ''

def format_document(input_path, output_path, title_index, level1_indices, level2_indices):
    """
    input_path: 原始文件路径
    output_path: 输出文件路径
    title_index: 总标题段落索引
    level1_indices: 一级标题段落索引列表
    level2_indices: 二级标题段落索引列表
    """
    doc = Document(input_path)

    # ===== 页面设置 =====
    for section in doc.sections:
        section.top_margin = Cm(3.7)
        section.bottom_margin = Cm(3.5)
        section.left_margin = Cm(2.8)
        section.right_margin = Cm(2.6)

    # ===== 重编号并格式化段落 =====
    level1_counter = 0
    level2_counter = 0

    for i, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if not text:
            continue

        pf = paragraph.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)

        if i == title_index:
            # 总标题：方正小标宋_GBK 二号 居中 36磅
            for run in paragraph.runs:
                set_font(run, '方正小标宋_GBK', 22, bold=True)
            set_line_spacing(paragraph, 36)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.CENTER)
            pf.space_before = Pt(22)
            pf.space_after = Pt(22)

        elif i in level1_indices:
            # 一级标题：重编号 → 黑体 三号 28磅
            level1_counter += 1
            new_text = f'{CN_NUMS[level1_counter - 1]}、{strip_old_number(text)}'
            update_paragraph_text(paragraph, new_text)
            for run in paragraph.runs:
                set_font(run, '黑体', 16, bold=True)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY)
            pf.space_before = Pt(11)
            pf.space_after = Pt(11)

        elif i in level2_indices:
            # 二级标题：重编号 → 方正楷体_GBK 三号 28磅
            level2_counter += 1
            new_text = f'（{CN_NUMS[level2_counter - 1]}）{strip_old_number(text)}'
            update_paragraph_text(paragraph, new_text)
            for run in paragraph.runs:
                set_font(run, '方正楷体_GBK', 16, bold=True)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY)

        else:
            # 正文：方正仿宋_GBK 三号 28磅 首行缩进2字符
            for run in paragraph.runs:
                set_font(run, '方正仿宋_GBK', 16, bold=False)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.JUSTIFY)

    # ===== 处理表格 =====
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    paragraph.paragraph_format.space_before = Pt(2)
                    paragraph.paragraph_format.space_after = Pt(2)

    doc.save(output_path)
    return output_path
```

---

## AI 分析标题的判定指南

在阅读文档段落列表时，按以下逻辑判断层级：

| 判断维度 | 总标题 | 一级标题 | 二级标题 | 正文 |
|----------|--------|----------|----------|------|
| 位置 | 文档开头 | 分布全文，间隔较大 | 夹在一级标题之间 | 标题之后 |
| 字数 | 10-50 字 | 5-30 字 | 5-30 字 | 30 字以上 |
| 语义 | 全文概括 | 章节主题 | 小节主题 | 详细阐述 |
| 原始格式 | 可能居中/加粗 | 可能加粗 | 可能加粗 | 常规 |
| 编号特征 | 无编号 | 可能有编号 | 可能有编号 | 无 |

> **重要**：如果原文的标题层级不清晰或混乱，AI 应主动根据语义重新划分层级，而不是机械地沿用原文结构。

---

## 注意事项

- 仅处理 .docx 格式文件，不支持 .doc 旧格式
- 生成新文件（`_formatted.docx`），不会覆盖原文件
- 如果用户没有指定文件路径，需要主动询问
- 表格内容保持不变，仅优化对齐和间距
- 如果用户有特殊格式要求，优先遵循用户要求
- 重编号时保留原标题的核心语义文字，只替换编号前缀