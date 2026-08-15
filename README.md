# 课程报名网页

一个课程报名网页：前端报名表单，后端将报名数据写入飞书多维表格「课程报名」表。

## 功能

- 报名表单：姓名（必填）、手机号（必填）、城市（选填）
- 前端空值校验：姓名/手机号为空时提示并阻止提交
- 提交后调用后端接口，写入飞书多维表格，成功提示「报名成功」
- 后端双重校验，并自动写入「提交时间」（当前时间）与「报名状态」（新提交）

## 技术栈

- 前端：原生 HTML / CSS / JavaScript（无框架，位于 `public/`）
- 后端：Node.js + Express，调用飞书开放平台 API（内置 `fetch`）
- 依赖：express、dotenv

## 目录结构

```
.
├── public/                  # 前端静态页面
│   ├── index.html           # 报名页（正式页）
│   ├── plan-a.html          # 方案 A 预览（杂志风）
│   └── plan-b.html          # 方案 B 预览（玻璃风）
├── .claude/skills/impeccable/SKILL.md   # 前端设计准则 skill（离线版）
├── server.js                # Express 后端：代理飞书写入
├── .env.example             # 环境变量模板
├── package.json
└── .gitignore               # 已排除 .env 与 node_modules
```

## 部署步骤

### 1. 安装依赖

```bash
npm install
```

### 2. 配置环境变量

复制模板并填写：

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

`.env` 需要配置以下几项：

| 变量 | 说明 | 获取位置 |
|------|------|---------|
| `FEISHU_APP_ID` | 飞书应用 App ID | 飞书开放平台 → 应用「凭证与基础信息」 |
| `FEISHU_APP_SECRET` | 飞书应用 App Secret | 同上（点击"眼睛"图标显示） |
| `FEISHU_APP_TOKEN` | 多维表格 app_token | 多维表格网址 `base/` 后的一串字符 |
| `FEISHU_TABLE_ID` | 表格 table_id（可留空） | 多维表格网址 `table=` 参数；留空则按表名查找 |
| `FEISHU_TABLE_NAME` | 表格名（未配 TABLE_ID 时用） | 默认 `课程报名` |
| `FEISHU_FIELD_*` | 字段名映射 | 与表格实际列名一致即可 |
| `PORT` | 服务端口 | 默认 `3000` |

> 注意：`.env` 含真实密钥（App Secret），已在 `.gitignore` 中排除，**不要提交到 git**。

### 3. 飞书侧准备（一次性）

1. 在 [飞书开放平台](https://open.feishu.cn/app) 创建「企业自建应用」，获取 App ID / App Secret
2. 应用「权限管理」中开通 `bitable:app`（多维表格读写）
3. 「版本管理与发布」中创建版本并**发布**（发布后权限才生效）
4. 在有数据的多维表格中，把该应用添加为**协作者**（否则写入会报 permission denied）
5. 确认表格列：姓名（文本）、手机号（手机号/数值）、城市（文本）、提交时间（日期时间）、报名状态（单选，含选项「新提交」），或按实际列名调整 `.env` 的 `FEISHU_FIELD_*`

### 4. 启动服务

```bash
npm start
```

启动后用浏览器访问：

- 本机：http://localhost:3000
- 局域网其他设备：`http://<本机IP>:3000`（`ipconfig` 查看 IP，需同一网络）

## 接口说明

### POST `/api/register`

提交报名数据，写入飞书多维表格。

请求体：

```json
{
  "name": "张三",
  "phone": "13800138000",
  "city": "上海"
}
```

响应：

```json
{ "success": true, "message": "报名成功" }
```

错误情况：

- 姓名/手机号为空 → HTTP 400，返回提示字段缺失
- 飞书写入失败（权限/凭证/字段类型问题）→ HTTP 500，服务端日志含飞书原始错误，可据此排查

## 常见问题

- `获取飞书 token 失败: invalid param`：App ID / App Secret 填写错误
- `Access denied ... scopes is required: [bitable:app]`：权限未开通或版本未发布
- `permission denied`：应用未被添加为该表格的协作者
- `Failed to convert ... field`：字段类型与写入值不匹配（如手机号列需字符串、单选列需存在的选项名）