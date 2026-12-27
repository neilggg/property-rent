# 物业收租管理系统

基于 **uni-app** 框架开发的物业租金管理移动端应用，帮助房东高效管理多个物业的月度租金收缴、统计汇总和收据打印。

## 功能特性

### 1. 首页汇总表
- 按月查看所有物业的收租概况
- 应收/已收/未收总额一目了然
- 收租进度可视化（已收/部分/未收）
- 每个物业的收租状态清晰展示
- 支持导出当月汇总 Excel

### 2. 物业管理
- 添加、编辑、删除物业信息
- 记录物业名称、地址、类型、月租金、押金、租客信息、租约期限等
- 搜索功能（按名称/地址/租客搜索）
- 每个物业独立的详情页，展示12个月租金明细

### 3. 收租登记
- 按月登记每个物业的租金收取情况
- 记录实收金额、收款日期、支付方式
- 自动计算收租状态（已收齐/部分收/未收）
- 收款后自动生成收据

### 4. 收据打印
- 生成标准格式的租金收据
- 金额大写自动转换
- 支持 H5 端浏览器打印
- 支持 APP 端系统打印服务
- 支持分享和保存

### 5. 统计报表
- 年度收租概览（应收/实收/未收/收缴率）
- 月度收租柱状图
- 各物业年度汇总表
- 导出年度 Excel 报表

## Excel 导出功能
- **月度汇总表**：导出指定月份所有物业的收租汇总
- **单物业明细表**：导出指定物业全年的月度租金明细
- **年度统计表**：导出所有物业的年度收租统计

## 项目结构

```
property-rent/
├── pages/
│   ├── index/
│   │   └── index.vue          # 首页 - 月度汇总表
│   ├── property/
│   │   ├── list.vue           # 物业列表
│   │   ├── detail.vue         # 物业详情（每物业独立页）
│   │   └── edit.vue           # 物业新增/编辑
│   ├── rent/
│   │   ├── collect.vue        # 收租登记
│   │   └── receipt.vue        # 收据预览/打印
│   └── statistics/
│       └── index.vue          # 统计报表
├── utils/
│   ├── storage.js             # 数据存储管理（CRUD + 统计）
│   └── excel.js               # Excel/CSV 导出工具
├── App.vue                    # 应用入口
├── main.js                    # Vue 初始化
├── pages.json                 # 页面路由配置
├── manifest.json              # 应用配置
├── uni.scss                   # 全局样式变量
└── package.json
```

## 数据存储
数据保存在后端 SQLite 数据库（`server/app.py`，默认路径 `/app/data/property_rent.db`），所有设备访问同一后端即可共享数据。
- 后端提供 REST API：`/api/state`、`/api/properties`、`/api/rent-records`、`/api/settings`、`/api/export`、`/api/import` 等
- 首次启动由后端初始化 3 个示例物业，之后幂等，不会因为客户端变化重复写入
- 前端 `utils/storage.js` 从 `/api/state` 加载共享快照，所有修改均通过 API 写入数据库
- 首页的「数据备份 / 数据导入」作用于后端全局数据

## 安全与访问控制
- 所有 `/api/*` 接口（除 `/api/health`、`/api/login`）均要求访问密码，请求头 `X-Access-Token`，前端首次打开会弹窗输入并保存凭证
- 可通过环境变量指定密码：`-e ACCESS_TOKEN=your-strong-password`；未指定时首次启动自动生成随机密码，输出在 `docker logs property-rent` 并保存到 `/app/data/access_token`
- 容器以非 root 用户运行，SQLite 文件权限 0600，镜像内置健康检查
- 敏感信息（租客手机号、身份证号）仅在鉴权后返回；建议仅在内网使用，公网部署请前置 HTTPS 反向代理并限制访问来源
- 后端启用乐观锁（`updatedAt`），多设备同时修改同一条记录会提示刷新，避免静默覆盖

## Docker 部署（推荐，多设备共享）
镜像包含 H5 静态页面和 Python 后端（无需额外安装数据库），容器监听 8080，SQLite 文件与访问密码通过卷持久化：

```bash
docker build -t property-rent:1.0.0 .
docker run -d --name property-rent \
  -p 8080:8080 \
  -e ACCESS_TOKEN="请替换为强密码" \
  -v property-rent-data:/app/data \
  --restart unless-stopped \
  property-rent:1.0.0
```

浏览器访问 `http://服务器IP:8080`，输入上面设置的访问密码。备份数据库：
```bash
docker cp property-rent:/app/data/property_rent.db ./property_rent.db
```

旧版浏览器本地数据：客户端首次连接后端时会提示是否迁移到共享数据库，迁移后不再重复提示。

## 本地运行

### 方式一：直接运行后端（先构建前端）
```bash
npm install                             # Linux 下请用 npm install（Windows 生成的 lock 缺少 Linux 原生可选依赖）
# 本项目 manifest.json 在根目录（HBuilderX 结构），需指定 UNI_INPUT_DIR
UNI_INPUT_DIR=$PWD npm run build:h5     # 生成 dist/build/h5（Windows PowerShell: $env:UNI_INPUT_DIR=(Get-Location); npm run build:h5）
python server/app.py                    # 默认监听 8080，可通过 PORT / ACCESS_TOKEN / DATA_DIR / STATIC_DIR 修改
```
运行后端单元测试：`python -m unittest discover -s server -v`。
移动端或其他域名访问时，可在构建前设置 `VITE_API_BASE=http://服务器IP:8080` 指定后端地址；默认使用同源 `/api`。

### 方式二：HBuilderX
1. 下载安装 [HBuilderX](https://www.dcloud.io/hbuilderx.html)
2. 打开 HBuilderX → 文件 → 导入 → 从本地导入
3. 选择 `property-rent` 文件夹
4. 点击 运行 → 运行到浏览器（H5）

## 技术栈
- **框架**: uni-app (Vue 3)
- **存储**: 后端 SQLite 数据库 + REST API（Python 标准库实现，所有设备共享）
- **部署**: 单容器 Docker（Node 构建 H5 + Python 提供 API 与静态服务）
- **导出**: CSV 格式（兼容 Excel）
- **打印**: H5 浏览器打印 / APP 系统打印服务
- **跨平台**: 支持 H5、微信小程序、APP（iOS/Android）

## 支持平台
- ✅ H5（浏览器）
- ✅ 微信小程序
- ✅ App（iOS / Android）
- ✅ 支付宝小程序
- ✅ 其他 uni-app 支持的平台
