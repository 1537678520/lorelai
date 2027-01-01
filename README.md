# Lorelai 的小站 — lorelai.cn

个人博客站点源码，在线地址：<https://lorelai.cn>

## 基于开源项目

本项目基于 [Xinghongia/Kirameku](https://github.com/Xinghongia/Kirameku)（MIT License，© 2026 孤鸿）改造，并在其基础上做了改动：

- **Kirameku**（`Kirameku/`）：前端，Next.js 16 App Router + React 19 + Tailwind CSS 4 + TypeScript
- **Kirameku-backend**（`Kirameku-backend/`）：后端，FastAPI + SQLModel + PostgreSQL
- **管理后台**（`Kirameku-backend/admin/`）：Vue 3 + Element Plus，基于 [vue-pure-admin](https://github.com/pure-admin/vue-pure-admin)（MIT）
- 音乐播放走 Meting 公开接口（`@meting/core`）
- 开源协议：[MIT](LICENSE)（保留原项目版权声明）

与上游的差异（站点定制）：

- 站点信息、配色、背景图（`Kirameku/siteConfig.ts`、`Kirameku/public/images/`）
- 项目页：GitHub 仓库卡片 + APK 展示（不提供直链，点击跳 GitHub），`Kirameku/app/projects/`
- 后台：图片默认本地存储（`USE_LOCAL_STORAGE=true`，存 `Kirameku-backend/uploads/`），首页统计数据改为真实数据，账户管理接入后端（`me` 接口）
- 在线音乐、导航栏、缺省图片等调整
- 歌曲管理：后台支持本地音频上传、网易云公开歌单链接/ID导入、试听、修改、删除；前台默认《命に嫌われている》在第一首，后台歌曲追加在后，支持顺序/随机/单曲循环

## 目录结构

```
Kirameku/                      # Next.js 前端
  app/                         # 页面路由（posts / moments / projects / novel / music ...）
  components/                  # 组件
  public/                      # 静态资源（images、live2d）
  siteConfig.ts                # 站点全局配置
Kirameku-backend/              # FastAPI 后端
  app/                         # api / models / schemas / services
  admin/                       # Vue 管理后台
  init_db.sql                  # 数据库初始化脚本
deploy/                        # 部署辅助（nginx 示例配置）
```

## 本地运行

### 1. 数据库

```bash
psql "postgresql://user:password@127.0.0.1:5432/kirameku" -f Kirameku-backend/init_db.sql
```

默认管理员 `admin` / `admin123`，首次登录后请立即修改密码。

### 2. 后端（:8000）

```bash
cd Kirameku-backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # 填写 DATABASE_URL、SECRET_KEY 等
# 构建管理后台（可选，已有构建产物时跳过）
cd admin && pnpm install && pnpm build && cd ..
uvicorn app.main:app --host 127.0.0.1 --port 8000
# 健康检查：curl http://127.0.0.1:8000/api/health
```

### 3. 前端（:3000）

```bash
cd Kirameku
pnpm install
cp ../.env.example .env.local  # 可选，默认连 http://localhost:8000
pnpm dev                       # 开发
pnpm build && pnpm start       # 生产
```

> `public/live2d` 约 218MB，克隆时注意带宽。

## 部署到 lorelai.cn

服务器结构：Nginx → 前端 Next.js :3000、后端 FastAPI :8000（`/api/`、`/uploads/`、`/admin/` 反代到后端）。
Nginx 示例见 [deploy/nginx-lorelai.conf](deploy/nginx-lorelai.conf)。

```bash
# 服务器上拉取代码后更新流程
git pull
cd Kirameku && pnpm build && systemctl restart kira-web
cd ../Kirameku-backend && systemctl restart kira-api
```

注意：`siteConfig.ts` 的部分值会在 `next build` 时内联，改完需重新构建前端；数据库里的站点配置可走后台修改，无需重建。

## 维护说明

- 新增/修改文章、说说、项目：优先用后台 `/admin/`
- 换背景图：替换 `Kirameku/public/images/bg-lorelai.webp`，改 `siteConfig.ts` → `bgImages` 后重新构建
- 换歌：后台「歌曲管理」上传、手动新增或导入网易云公开歌单链接/ID；默认曲《命に嫌われている》固定在第一首
- 安全：`.env` 不要提交；`SECRET_KEY`、数据库密码、GitHub OAuth 密钥只放在服务器环境

## License

[MIT](LICENSE) © 2026 孤鸿（原项目）；本站改动部分同样以 MIT 发布。
