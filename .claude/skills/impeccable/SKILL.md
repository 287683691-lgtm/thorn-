---
name: impeccable
description: 基于 Impeccable（pbakaus/impeccable，Apache-2.0）设计准则整理的离线版前端 UI 美化 Skill。用于设计、重构、打磨、审计前端界面（网站/落地页/表单/组件），去除"AI 味"（AI slop），产出有区分度的专业 UI。源项目因网络原因无法完整拉取，本文件按官方公开规则重构核心内容。
version: 4.0.4-core
license: Apache-2.0
source: https://github.com/pbakaus/impeccable
---

# Impeccable — 前端设计准则（核心版）

## 设计方向框架（Design Direction Framework）

动手前先定方向：

- **Purpose（目的）**：这个界面解决什么问题？给谁用？
- **Tone（基调）**：选一个鲜明方向，不要中庸。可选：brutally minimal / maximalist chaos / retro-futuristic / organic / luxury-refined / playful / editorial-magazine / brutalist-raw / art deco / soft-pastel / industrial
- **Constraints（约束）**：技术栈、性能、可访问性
- **Differentiation（差异化）**：什么让这个界面令人难忘？

## 七大维度准则

### 1. Typography 排版
- 避免烂大街默认字体：Inter、Roboto、Arial、Open Sans、系统默认
- 标题与正文用有对比的字体配对（如 serif × sans / display × grotesk），建立明确的字号层级（modular scale）
- 禁止"大字 + 圆角图标 + 无层级"的廉价排版

### 2. Color 色彩
- 用 OKLCH / 有彩色倾向的中性色（tinted neutrals），而不是纯灰
- 全局 3-5 个主色，克制使用；对话框/卡片不是花里胡哨的渐变堆砌
- 对比度达到 WCAG AA（正文 ≥ 4.5:1）

### 3. Spatial 空间
- 使用间距系统（4/8/12/16/24/32px 节奏），统一最大宽度
- 视觉层级靠留白与对齐，而不是靠加粗、加色
- 卡片与边框可见、可分辨

### 4. Motion 动效
- 时长 150–300ms，缓动自然（ease-out 类），不拖不闪
- 动效服务信息表达；提供 prefers-reduced-motion 降级

### 5. Interaction 交互
- 触控目标 ≥ 44×44px
- 表单：清晰的 focus 状态、加载状态、错误状态、成功状态
- hover 状态必须完整实现

### 6. Responsive 响应式
- 断点 375 / 768 / 1024 / 1440px，移动优先

### 7. UX Writing 文案
- 按钮文案具体（"提交报名"而非"确定"）
- 错误提示说人话（"请填写姓名"而不是"输入非法"）

## 反模式清单（AI Slop Test）

**自检：如果给人看这个界面，人家会立刻说"这是 AI 做的"吗？**

- ❌ 紫蓝渐变背景、居中大标题、三列卡片、emoji 当图标、超大圆角
- ❌ 图标一律用 emoji / 或带圆角的方形图标放在每个标题上
- ❌ 灰色文字配彩色背景、无对比度意识
- ❌ 动效缺失或全页面同一个悬浮效果
- ❌ 表单没有错误/加载/成功状态

## 工作流（推荐步骤）

1. **teach/收集**：确认产品、受众、风格方向、技术栈
2. **audit**：对现有 UI 做技术审计（可访问性、性能、响应式）
3. **critique**：UX 审查（层级、清晰度、情感）
4. **redesign/polish**：重构或打磨，逐项对上文七大维度 + 反模式清单
5. **验证**：对比度、触控尺寸、断点、动效降级

## 参考链接
- 官方仓库：https://github.com/pbakaus/impeccable
- 官网/展示：https://impeccable.style