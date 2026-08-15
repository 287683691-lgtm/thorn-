require('dotenv').config();
const express = require('express');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const FEISHU_BASE = 'https://open.feishu.cn/open-apis';
const APP_ID = process.env.FEISHU_APP_ID;
const APP_SECRET = process.env.FEISHU_APP_SECRET;
const APP_TOKEN = process.env.FEISHU_APP_TOKEN;
const TABLE_ID = process.env.FEISHU_TABLE_ID; // 可留空，留空时按表名自动查找
const TABLE_NAME = process.env.FEISHU_TABLE_NAME || '课程报名';
const FIELD_NAME = process.env.FEISHU_FIELD_NAME || '姓名';
const FIELD_PHONE = process.env.FEISHU_FIELD_PHONE || '手机号';
const FIELD_CITY = process.env.FEISHU_FIELD_CITY || '城市';

// tenant_access_token 缓存（有效期 2 小时，提前 5 分钟刷新）
let tokenCache = { token: null, expiresAt: 0 };

async function getTenantAccessToken() {
  if (tokenCache.token && Date.now() < tokenCache.expiresAt) {
    return tokenCache.token;
  }
  const res = await fetch(`${FEISHU_BASE}/auth/v3/tenant_access_token/internal`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ app_id: APP_ID, app_secret: APP_SECRET }),
  });
  const data = await res.json();
  if (data.code !== 0) {
    throw new Error(`获取飞书 token 失败: ${data.msg}`);
  }
  tokenCache = {
    token: data.tenant_access_token,
    expiresAt: Date.now() + (data.expire - 300) * 1000,
  };
  return tokenCache.token;
}

async function resolveTableId(token) {
  if (TABLE_ID) return TABLE_ID;
  const res = await fetch(`${FEISHU_BASE}/bitable/v1/apps/${APP_TOKEN}/tables`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await res.json();
  if (data.code !== 0) {
    throw new Error(`查询多维表格列表失败: ${data.msg}`);
  }
  const table = data.data.items.find((t) => t.name === TABLE_NAME);
  if (!table) {
    throw new Error(`未找到名为「${TABLE_NAME}」的多维表格`);
  }
  return table.table_id;
}

async function addRecord(token, tableId, fields) {
  const res = await fetch(
    `${FEISHU_BASE}/bitable/v1/apps/${APP_TOKEN}/tables/${tableId}/records`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ fields }),
    }
  );
  const data = await res.json();
  if (data.code !== 0) {
    throw new Error(`写入多维表格失败: ${data.msg}`);
  }
  return data;
}

app.post('/api/register', async (req, res) => {
  try {
    const { name, phone, city = '' } = req.body || {};

    // 参数校验（与前端一致，双重保障）
    if (!name || !String(name).trim()) {
      return res.status(400).json({ success: false, message: '请填写姓名' });
    }
    if (phone === undefined || phone === null || String(phone).trim() === '') {
      return res.status(400).json({ success: false, message: '请填写手机号' });
    }
    const phoneNumber = Number(phone);
    if (!Number.isFinite(phoneNumber)) {
      return res.status(400).json({ success: false, message: '手机号格式不正确' });
    }

    const token = await getTenantAccessToken();
    const tableId = await resolveTableId(token);
    await addRecord(token, tableId, {
      [FIELD_NAME]: String(name).trim(),
      [FIELD_PHONE]: phoneNumber, // 手机号字段为数字类型
      [FIELD_CITY]: String(city).trim(),
    });

    return res.json({ success: true, message: '报名成功' });
  } catch (err) {
    console.error('[报名失败]', err.message);
    return res.status(500).json({ success: false, message: '报名失败，请稍后重试' });
  }
});

app.listen(PORT, () => {
  console.log(`课程报名服务已启动: http://localhost:${PORT}`);
});