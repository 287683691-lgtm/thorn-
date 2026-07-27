---
name: "word-JF"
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

## 核心流程（三步走）

### 第 1 步：AI 智能清理文本

在格式化之前，先用 AI 审阅文档内容，识别并清理以下问题：

1. **多余空格**：
   - 中文字符之间的多余空格（如 `这  是  例  子` → `这是例子`）
   - 行首/行尾的多余空格
   - 段落之间连续的空行（保留 1 个空行即可）
   - 标点符号前后的多余空格
2. **多余字符**：
   - Markdown 标记符号：`#` `*` `-` `>` `|` 等（非标题编号用途的）
   - 多余的换行符、制表符
   - 从网页/PDF 复制带入的乱码字符、不可见字符
   - 重复的标点符号（如 `。。` → `。`）
   - 英文引号混用的不规范字符
3. **AI 判定原则**：
   - 阅读文本后，基于语义判断哪些字符是"多余的"而非内容本身
   - 例如：`## 重要说明` 中的 `##` 如果是 markdown 标记就删除；但如果 `#` 表示编号（如 `#1` 排名）则保留
   - 不确定的情况保留原文

### 第 2 步：AI 智能分析文档结构，识别并重编号标题层级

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

### 第 3 步：Python 脚本执行格式批量设置

根据 AI 分析结果，用 python-docx 库对文档进行格式批量调整。

---

## 格式规范

### 总标题（文档标题）

- **字体**：方正小标宋_GBK
- **字号**：二号（22pt）
- **对齐方式**：居中
- **行间距**：固定值 28 磅
- **首行缩进**：无
- **加粗**：否
- **段落间距**：段前 0 行，段后 1 行

### 一级标题（如：一、XXX）

- **字体**：黑体
- **字号**：三号（16pt）
- **行间距**：固定值 28 磅
- **首行缩进**：2 字符
- **加粗**：否
- **段落间距**：段前 0 行，段后 0 行

### 二级标题（如：（一）XXX）

- **字体**：方正楷体_GBK
- **字号**：三号（16pt）
- **行间距**：固定值 28 磅
- **首行缩进**：2 字符
- **加粗**：否
- **段落间距**：段前 0 行，段后 0 行

### 正文（含三级标题及其他所有内容）

- **字体**：方正仿宋_GBK
- **字号**：三号（16pt）
- **首行缩进**：2 字符
- **行间距**：固定值 28 磅
- **对齐方式**：左对齐
- **段落间距**：段前 0 行，段后 0 行

### 表格

- 优化表格格式（边框、对齐、行高列宽自适应）
- **不修改表格内的文字内容、字体和行间距**
- 表内文字居中对齐

### 页面设置

- **保持原文件页面设置不变**（不修改页边距）

---

## 格式规范速查表

| 层级 | 编号格式 | 字体 | 字号 | 行距 | 加粗 | 对齐 | 缩进 | 段间距 |
|------|----------|------|------|------|------|------|------|--------|
| 总标题 | 无编号 | 方正小标宋_GBK | 二号 22pt | 固定值28磅 | 否 | 居中 | 无 | 段前0 段后1 |
| 一级标题 | `一、` `二、` | 黑体 | 三号 16pt | 固定值28磅 | 否 | 左对齐 | 2字符 | 段前0 段后0 |
| 二级标题 | `（一）` `（二）` | 方正楷体_GBK | 三号 16pt | 固定值28磅 | 否 | 左对齐 | 2字符 | 段前0 段后0 |
| 正文 | 无 | 方正仿宋_GBK | 三号 16pt | 固定值28磅 | - | 左对齐 | 2字符 | 段前0 段后0 |
| 表格 | - | 不变 | 不变 | 不变 | - | 居中 | - | - |

---

## 详细执行步骤

### 阶段一：提取文本供 AI 分析

1. 确认用户要处理的 Word 文件路径（.docx 格式）
2. 运行以下 Python 脚本提取段落文本（含原始格式线索）：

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

### 阶段二：AI 清理文本

AI 在审阅段落文本时，同时识别需要清理的内容，记录以下信息：

1. **多余空格清理**：
   - 中文字符之间的空格（`今天 天气 很好` → `今天天气很好`）
   - 连续多个空格压缩为 1 个
   - 行首行尾空格去除
2. **多余字符清理**：
   - Markdown 标记：`#` `*` `_` `~~` `>` 等（非标题用途的）
   - 多余换行符、制表符
   - 乱码、不可见字符、零宽空格
   - 重复标点：`。。` → `。`，`，，` → `，`
3. **AI 输出需要清理的规则**，格式如下：

```json
{
  "cleanup_rules": {
    "remove_markdown_markers": ["#", "*", "_", ">"],
    "remove_repeated_punctuation": true,
    "compress_spaces": true,
    "remove_chinese_internal_spaces": true,
    "remove_invisible_chars": true
  }
}
```

### 阶段三：AI 重编号标题

AI 根据层级判断结果，为每个标题生成新文本：

- 如果原文本已有编号（如 `1.`、`1、`、`(1)`、`第一`、`一、` 等），**去掉原编号**，替换为标准格式
- 如果原文本无编号，在前面加上标准编号
- 示例：
  - `1. 项目背景` → `一、项目背景`
  - `（1）前期准备` → `（一）前期准备`
  - `总体情况`（AI 判定为一级标题）→ `一、总体情况`

### 阶段四：Python 脚本执行格式化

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

# ===== 文本清理函数 =====
def clean_text(text):
    """清理文本中的多余空格和字符"""
    # 1. 删除不可见字符（零宽空格、软连字符等）
    text = re.sub(r'[\u200b\u200c\u200d\u200e\u200f\u00ad\ufeff]', '', text)
    # 2. 删除 Markdown 标记符号（# * _ > | 等，在行首或文本中）
    text = re.sub(r'[#*_>|]{1,3}(?=\s)', '', text)  # 行首 markdown 标记
    text = re.sub(r'\*\*?([^*]+)\*\*?', r'\1', text)  # **加粗** / *斜体*
    text = re.sub(r'~~([^~]+)~~', r'\1', text)  # ~~删除线~~
    # 3. 删除中文之间的多余空格
    text = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', text)
    # 4. 标点符号前后多余空格（中文标点）
    text = re.sub(r'\s+([，。；：！？、）】》\u201d\u2019])', r'\1', text)
    text = re.sub(r'([（【《\u201c\u2018])\s+', r'\1', text)
    # 5. 连续空格压缩为 1 个
    text = re.sub(r' {2,}', ' ', text)
    # 6. 连续空行压缩（已在段落层面处理）
    # 7. 重复标点符号
    text = re.sub(r'。{2,}', '。', text)
    text = re.sub(r'，{2,}', '，', text)
    text = re.sub(r'、{2,}', '、', text)
    # 8. 删除制表符替换为空格
    text = text.replace('\t', ' ')
    # 9. 去除首尾空格
    text = text.strip()
    return text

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
    pf.line_spacing_rule = 3  # 固定值 (WD_LINE_SPACING.EXACTLY)，非最小值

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

    # ===== 页面设置保持原样，不修改 =====

    # ===== 重编号并格式化段落 =====
    level1_counter = 0
    level2_counter = 0

    for i, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if not text:
            continue

        # 文本清理
        cleaned_text = clean_text(text)
        if cleaned_text != text:
            update_paragraph_text(paragraph, cleaned_text)
            text = cleaned_text

        pf = paragraph.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)

        if i == title_index:
            # 总标题：方正小标宋_GBK 二号 居中 固定值28磅（不加粗，无缩进，段前0段后1）
            for run in paragraph.runs:
                set_font(run, '方正小标宋_GBK', 22, bold=False)
            set_line_spacing(paragraph, 28)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.CENTER)
            pf.space_before = Pt(0)
            pf.space_after = Pt(22)

        elif i in level1_indices:
            # 一级标题：重编号 → 黑体 三号 28磅（不加粗，段前0段后0）
            level1_counter += 1
            new_text = f'{CN_NUMS[level1_counter - 1]}、{strip_old_number(text)}'
            update_paragraph_text(paragraph, new_text)
            for run in paragraph.runs:
                set_font(run, '黑体', 16, bold=False)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.LEFT)
            # 段前段后已在上面统一清零

        elif i in level2_indices:
            # 二级标题：重编号 → 方正楷体_GBK 三号 28磅（不加粗，段前0段后0）
            level2_counter += 1
            new_text = f'（{CN_NUMS[level2_counter - 1]}）{strip_old_number(text)}'
            update_paragraph_text(paragraph, new_text)
            for run in paragraph.runs:
                set_font(run, '方正楷体_GBK', 16, bold=False)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.LEFT)

        else:
            # 正文：方正仿宋_GBK 三号 28磅 首行缩进2字符 左对齐
            for run in paragraph.runs:
                set_font(run, '方正仿宋_GBK', 16, bold=False)
            set_line_spacing(paragraph, 28)
            set_first_line_indent(paragraph, 32)
            set_alignment(paragraph, WD_ALIGN_PARAGRAPH.LEFT)

    # ===== 处理表格：优化格式，不改内容和行间距 =====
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
- 自动清理中文之间多余空格、Markdown 标记、不可见字符、重复标点
- 如果用户有特殊格式要求，优先遵循用户要求
- 重编号时保留原标题的核心语义文字，只替换编号前缀