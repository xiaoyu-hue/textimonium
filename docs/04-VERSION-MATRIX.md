# 文证 / Textimonium 版本与兼容性矩阵

| 项目 | 内容 |
|---|---|
| 文档编号 | TD-VER-001 |
| 版本 | 0.1.0 |
| 状态 | 基线草案（待审批） |
| 日期 | 2026-12-22 |
| 实测来源 | PyPI JSON API、npm registry、endoflife.date、本机 Python 3.11.1 内置 SQLite |
| 关联文档 | TD-PRD-001、TD-ARC-001、TD-IMP-001 |

## 1. 版本策略

采用三层口径，避免把「使用最新版」和「兼容低版本」当成互相矛盾的要求。

| 层级 | 定义 | 约束方式 |
|---|---|---|
| 主基线 | 最新稳定版本，开发与 CI 默认使用 | 锁文件固定实测版本，发布前不随意变动 |
| 源码兼容下限 | 源码与依赖声明可运行的最低版本 | `pyproject.toml` / `package.json` 下限约束，CI 跑下限矩阵 |
| 产物兼容 | 发布包中的前端静态产物与数据库文件可跨环境使用 | 前端构建产物由 FastAPI 托管；SQLite 文件格式保持向后兼容 |

不做双套源码维护：不为已停止官方支持的 Python 3.8、Node 18、React 17、Tailwind v3 保留独立配置分支。低版本环境通过预构建产物或明确的最低版本升级解决。

### 1.1 版本选择规则

1. 只选正式发布版，排除 alpha、beta、rc、canary、nightly。
2. 主基线优先选当前最新的稳定小版本，且其核心依赖声明的 Python 或 Node 下限不超过本项目声明的兼容下限。
3. 依赖声明写「大于等于实测主基线，小于下一个主版本」，锁文件写精确版本。例如 `fastapi>=0.168.4,<1.0`。
4. 跨主版本升级必须先改本文档、跑完整回归并记入 `CHANGELOG.md`，不做静默升级。
5. 每季度核查一次最新稳定版与安全公告，记录核查日期与结论。

---

## 2. 运行时版本矩阵

### 2.1 Python 与 SQLite

数据来源：endoflife.date（2026-12-22 查询）与 PyPI 元数据。

| 项目 | 主基线（最新稳定） | 兼容下限 | 下限依据 | 备注 |
|---|---|---|---|---|
| Python（服务层 `apps/api`） | 3.15.3（2026-10-09 发布，EOL 2031-10-31） | 3.11 | FastAPI 0.168.4 与 uvicorn 0.58.0 均声明 `requires_python >=3.11` | 3.10 已于 2026-10-01 结束官方支持 |
| Python（内核 `core/`） | 3.15.3 | 3.10 | 仅使用标准库，语法限制在 3.10 可用范围 | 3.10 仅作兼容运行，不承诺安全维护 |
| Python（MCP `apps/mcp/`） | 3.15.3 | 3.11 | 仅标准库 + 内核/SQLite 适配器，不加载 HTTP 栈 | 默认关闭；协议互操作测试可选安装 `mcp` 2.4.1（MIT），不进入运行时依赖 |
| SQLite | 随 Python 3.15 内置版本（安装时实测） | 3.34.0 | FTS5 `trigram` 分词器自 SQLite 3.34.0 起内置 | 本机 Python 3.11.1 实测内置 SQLite 3.45.1，满足下限 |

启动时检查 `sqlite3.sqlite_version_info >= (3, 34, 0)`；不满足时输出明确错误码与升级提示，不进入建表流程。

### 2.2 Node 与浏览器

数据来源：endoflife.date 与 npm `engines` 字段（2026-12-22 查询）。

| 项目 | 主基线（最新稳定） | 兼容下限 | 下限依据 |
|---|---|---|---|
| Node.js（构建与开发） | 26.15.1（当前 LTS，EOL 2029-04-30） | 20.19.0 | Vite 8.4.5 声明 `^20.19.0 \|\| >=22.12.0`；shadcn 4.24.1 声明 `>=20.18.1` |
| Node.js（CI 兼容矩阵） | 26.15.1 | 20.19.0 | CI 分别跑 20.19、22.24.0、24.24.0、26.15.1 |
| 浏览器（运行期） | 近两年 Chrome / Edge / Firefox / Safari 稳定版 | 支持 ES2022 与 CSS 自定义属性 | 不使用已废弃或仅实验性特性 |

Node 22.24.0 与 24.24.0 同为 LTS，分别维护至 2027-04-30 与 2028-04-30。生产构建推荐使用当前 LTS 26.15.1。

---

## 3. Python 依赖矩阵

全部版本与 `requires_python` 来自 PyPI JSON API 实测（2026-12-22）。

| 依赖 | 主基线 | 声明约束 | 官方 Python 下限 | 用途 | 必需性 |
|---|---|---|---|---|---|
| `fastapi` | 0.168.4 | `>=0.168.4,<1.0` | >=3.11 | 本机 HTTP 接口 | 必需 |
| `uvicorn` | 0.58.0 | `>=0.58.0,<1.0` | >=3.11 | ASGI 服务运行 | 必需 |
| `pydantic` | 2.14.4 | `>=2.14.4,<3.0` | >=3.10 | 请求与响应模型 | 随 FastAPI 必需 |
| `starlette` | 1.11.2 | 由 FastAPI 约束 `>=1.6.0` | >=3.11 | ASGI 基础框架 | 传递依赖 |
| `pytest` | 9.2.0 | `>=9.2.0,<10.0` | >=3.10 | 单元与集成测试 | 开发必需 |
| `lxml` | 6.2.1 | `>=6.2.1,<7.0` | >=3.8 | TEI XML 解析 | 按需 |
| `httpx` | 0.29.0 | `>=0.29.0,<1.0` | >=3.10 | API 契约测试客户端 | 开发必需 |
| `opencc-python-reimplemented` | 0.1.7 | `>=0.1.7,<0.2` | 未声明（纯 Python 实现） | 查询侧简体转繁体候选 | 可选适配器，服务层装配 |

FastAPI 0.168.4 的传递依赖还包括 `anyio>=4.1.0`、`typing-extensions>=4.13.0`、`typing-inspection>=0.4.2`、`annotated-doc>=0.0.2`、`opentelemetry-api>=1.44.0`。锁文件负责固定全部传递依赖，项目文件不重复声明。

不引入：`sqlalchemy`、`django`、`numpy`、`pandas`、`sentence-transformers`、向量数据库客户端。

---

## 4. 前端依赖矩阵

全部版本与 `engines` / `peerDependencies` 来自 npm registry 实测（2026-12-22）。

| 依赖 | 主基线 | 声明约束 | 官方兼容范围 | 用途 |
|---|---|---|---|---|
| `react` | 19.3.1 | `^19.3.1` | Node >=0.10.0；源码保持 React 18.3+ 可编译 | 界面运行时 |
| `react-dom` | 19.3.1 | `^19.3.1` | 与 react 同版本 | DOM 渲染 |
| `typescript` | 7.1.2 | `^7.1.2` | Node >=16.20.0 | 静态类型检查 |
| `create-vite` | 9.4.2 | CLI 用 `npx create-vite@9.4.2` | Node `^20.19.0 \|\| >=22.12.0` | 工程脚手架 |
| `vite` | 8.4.5 | `^8.4.5` | Node `^20.19.0 \|\| >=22.12.0` | 构建工具 |
| `@vitejs/plugin-react` | 6.4.0 | `^6.4.0` | Node `^20.19.0 \|\| >=22.12.0` | React 构建插件 |
| `tailwindcss` | 4.3.5 | `^4.3.5` | 配合 `@tailwindcss/vite` | 样式与设计令牌 |
| `@tailwindcss/vite` | 4.3.5 | `^4.3.5` | Vite `^5.2.0 \|\| ^6 \|\| ^7 \|\| ^8` | Tailwind 构建集成 |
| `lucide-react` | 1.95.0 | `^1.95.0` | React `^16.5.1 \|\| ^17 \|\| ^18 \|\| ^19` | 图标 |
| `@tanstack/react-query` | 5.108.9 | `^5.108.9` | React `^18 \|\| ^19` | 服务端状态 |
| `zustand` | 5.1.1 | `^5.1.1` | Node >=12.20.0 | UI 状态 |
| `react-resizable-panels` | 4.27.7 | `^4.27.7` | React `^18 \|\| ^19` | 对勘双栏 |
| `shadcn` | 4.24.1 | CLI 用 `npx shadcn@4.24.1` | Node >=20.18.1 | 组件源码初始化 |

Radix UI 以 shadcn/ui 源码复制方式纳入仓库，按实际使用的组件逐个安装对应 `@radix-ui/*` 子包并记入锁文件，不整包引入。

前端源码兼容规则：不使用 React 19 独有 API（如 `use()`、Server Actions），不使用 TypeScript 7 独有语法特性；`@tanstack/react-query`、`react-resizable-panels`、`lucide-react` 的 peer 依赖均同时覆盖 React 18 与 19，为降级留出实际路径。

暂缓依赖：`motion`、`@dnd-kit/*`、`recharts`、Magic UI 与 Aceternity UI 相关包。

---

## 5. 低版本兼容的降级路径

当使用者环境低于主基线时，按下列顺序处理，不修改主分支源码。

| 场景 | 低版本环境 | 处理方式 |
|---|---|---|
| Python 3.11 或 3.12 | 服务层兼容范围内 | 直接运行，锁文件版本均满足 `>=3.11` |
| Python 3.10 | 内核可用，服务层不可用 | 内核可单独导入与测试；若需启动服务，将 Python 升至 3.11，或另建分支锁定支持 3.10 的旧版 FastAPI |
| SQLite 3.34 至 3.43 | 满足 trigram 下限 | 直接运行；低于 3.34 时升级 SQLite 或 Python 内置版本 |
| Node 20.19、22 LTS、24 LTS | 构建兼容范围内 | 直接使用锁文件安装并构建 |
| Node 18 | 低于 Vite 8 下限 | 不维护源码降级分支；使用发布包中的 `apps/web/dist` 静态产物 |
| React 18.3 | 组件 peer 依赖覆盖 | 在 `package.json` 将 React 与 `react-dom` 调整为 `^18.3.1` 后重装锁文件，其余依赖不变 |
| Vite 5.2 至 7 | `@tailwindcss/vite` 支持 | 同时下调 `vite` 与 `@vitejs/plugin-react` 至对应兼容版本并重新生成锁文件 |
| Tailwind v3 | 配置格式不同 | 不维护双套配置；使用预构建静态产物或升至 v4 |

---

## 6. 验证与复核

### 6.1 CI 兼容性矩阵

| 检查项 | 执行环境 | 判定 |
|---|---|---|
| 内核与服务单测 | Python 3.11、3.12、3.13、3.14、3.15 | 全部通过 |
| SQLite 下限 | SQLite 3.34.0 与当前内置版本 | FTS5 trigram 检索用例通过 |
| 前端类型检查与构建 | Node 20.19、22、24、26 | 全部通过 |
| React 下限 | React 18.3.1 与 19.3.1 | 组件测试通过（V0.2 起纳入 CI） |
| 依赖许可核对 | 每次锁文件变更 | 许可清单更新且无禁止许可 |

### 6.2 版本复核命令

```bash
# Python 侧
python -c "import sqlite3,sys; print(sys.version.split()[0], sqlite3.sqlite_version)"
pip index versions fastapi

# 前端侧
npm view vite version engines --json
npm ls --depth=0
```

复核结果记录到 `docs/VERSION-AUDIT.md`，字段为复核日期、主基线版本、是否有安全公告、是否升级、执行人。

---

## 7. 已知边界

1. 本节版本为 2026-12-22 实测值。依赖发布新版本后，主基线按第 1.1 节规则更新，并同步修改 `pyproject.toml`、`package.json`、锁文件与本文档。
2. Python 3.10 已于 2026-10-01 停止官方支持，内核对其兼容仅为方便旧机器运行，不作为安全承诺。
3. Tailwind v3 与 v4 配置模型不同，V0.1 不提供双套样式源码。
4. 主基线的具体版本升级属于可自主执行的维护动作，须完成全链路回归后再修改锁文件。
