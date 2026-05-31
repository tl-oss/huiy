# 会议室预约系统

公司内部会议室预约系统，使用微信小程序作为前端，Python Django 作为后端。

## 功能概览

- 🏢 会议室列表：查看所有会议室的名称、位置、容量和可预约时间
- 📷 图片轮播：会议室多图展示
- 🏷️ 设备标签：显示会议室配备的设备（投影仪、白板、WiFi等）
- 📅 在线预约：选择日期和时间段提交预约，自动防止同一会议室同一时间被重复预约
- 🔐 微信授权登录：通过 wx.login 获取 openid，自动获取用户信息
- ⏳ 预约审批流程：部分会议室需管理员确认才生效
- 📋 我的预约：查看个人所有预约记录，支持取消预约
- 👨‍💼 管理员审批：管理员可查看待审批预约，通过或拒绝申请
- 📧 邮件通知：预约创建/审批/取消时自动发送邮件通知
- 🛠️ 管理后台：添加/编辑会议室，查看所有预约记录，批量取消预约

## 新增功能说明

### 1. 微信授权登录

用户打开小程序后，可通过微信登录自动获取身份：
- 调用 `wx.login` 获取临时 code
- 后端根据 code 获取用户 openid（演示版使用模拟 openid）
- 用户首次登录时自动创建账号
- 预约时自动使用用户的姓名、电话、邮箱信息，无需手动输入

### 2. 预约审批流程

- 管理员可在后台设置会议室是否需要审批
- 预约需要审批的会议室时，预约状态为"待审批"
- 管理员可在小程序端或 Django 后台审批预约
- 审批通过后预约才正式生效
- 拒绝预约时可填写拒绝原因

### 3. 邮件提醒功能

以下事件会自动发送邮件通知（需配置邮件服务器）：
- 预约提交成功
- 预约审批通过
- 预约被拒绝（含拒绝原因）
- 预约被取消

### 4. 会议室设备与图片

- 每个会议室可配置多张图片，支持轮播展示
- 支持设备标签管理（投影仪、白板、视频会议系统等）
- 会议室详情页展示设备配置列表

## 项目结构

```
会议室预约系统/
├── backend/                  # Django 项目配置
│   ├── settings.py           # 项目设置（含邮件配置）
│   ├── urls.py               # 路由配置
│   └── wsgi.py
├── reservation/              # 预约应用
│   ├── models.py             # 数据模型
│   ├── serializers.py        # API 序列化器
│   ├── views.py              # API 视图
│   └── admin.py              # 管理后台配置
├── miniprogram/              # 微信小程序前端
│   ├── app.js / app.json     # 小程序入口
│   ├── utils/api.js          # API 请求封装
│   └── pages/
│       ├── index/            # 会议室列表页
│       ├── detail/           # 会议室详情页（含图片轮播、设备标签）
│       ├── reserve/          # 预约提交页
│       ├── myreservations/   # 我的预约页
│       ├── profile/          # 个人中心
│       └── approve/          # 管理员审批页
├── init_demo.py              # 演示数据初始化脚本
├── manage.py                 # Django 管理脚本
└── venv/                     # Python 虚拟环境
```

## 快速开始

### 环境要求

- Python 3.10+
- 微信开发者工具

### 1. 后端启动

```bash
# 进入项目目录
cd 会议室预约系统

# 激活虚拟环境
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate         # macOS/Linux

# 安装依赖（虚拟环境已包含，如需重装）
pip install django djangorestframework django-cors-headers

# 数据库迁移
python manage.py migrate

# 插入演示数据
python init_demo.py

# 启动开发服务器
python manage.py runserver 0.0.0.0:8000
```

后端启动后访问：
- API 地址：http://127.0.0.1:8000/api/rooms/
- 管理后台：http://127.0.0.1:8000/admin/

### 2. 配置邮件通知

编辑 `backend/settings.py` 中的邮件配置：

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.qq.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@qq.com'      # 改为你的邮箱
EMAIL_HOST_PASSWORD = 'your-app-password'  # 邮箱授权码
DEFAULT_FROM_EMAIL = '会议室预约系统 <your-email@qq.com>'
```

### 3. 管理员账号

```
Django 后台: admin / admin123
演示管理员微信用户: mock_admin_user_001 / 系统管理员
```

### 4. 小程序启动

1. 打开**微信开发者工具**
2. 选择「导入项目」，目录选择 `miniprogram` 文件夹
3. 填写你的 AppID（测试可使用测试号）
4. 点击「编译」即可预览

> 小程序默认连接 `http://127.0.0.1:8000`，如后端地址不同，请修改 `miniprogram/utils/api.js` 中的 `BASE_URL`。

> 微信开发者工具中需勾选「不校验合法域名」以支持本地 HTTP 调试。

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/wx-login/` | 微信登录 |
| GET | `/api/user/` | 获取用户信息 |
| POST | `/api/user/update/` | 更新用户信息 |
| GET | `/api/equipment/` | 获取设备标签列表 |
| GET | `/api/rooms/` | 获取会议室列表（含设备图片） |
| GET | `/api/rooms/{id}/` | 获取会议室详情 |
| GET | `/api/rooms/{id}/reservations/` | 获取某会议室预约 |
| GET | `/api/reservations/` | 获取用户预约列表 |
| POST | `/api/reservations/create/` | 创建预约 |
| GET | `/api/reservations/pending/` | 获取待审批预约（管理员） |
| POST | `/api/reservations/{id}/approve/` | 审批预约（通过/拒绝） |
| POST | `/api/reservations/{id}/cancel/` | 取消预约 |

### 审批预约请求体

```json
{
  "action": "approve",
  "reason": ""
}
```

- `action`: `approve`（通过）或 `reject`（拒绝）
- `reason`: 拒绝原因，选填

## 演示数据

运行 `python init_demo.py` 后会插入：

- 6 个设备标签（投影仪、白板、视频会议系统、电视屏幕、音响系统、WiFi）
- 3 个微信用户（1个管理员、2个普通用户）
- 5 个会议室（含图片和设备）
- 6 条预约记录（4条已通过、2条待审批）
- 1 个 Django 管理员账号

其中「云海厅」和「竹韵厅」需要管理员审批。

## 预约状态说明

| 状态 | 说明 |
|------|------|
| pending | 待审批，需管理员确认 |
| approved | 已通过，预约生效 |
| rejected | 已拒绝，预约未通过 |
| cancelled | 已取消，用户主动取消 |

## 技术栈

- **后端**：Python 3 + Django 5 + Django REST Framework + SQLite
- **前端**：微信小程序原生开发
- **跨域**：django-cors-headers
- **邮件**：SMTP
