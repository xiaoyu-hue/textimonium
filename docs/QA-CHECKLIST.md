# 文证 V0.1 验收记录

| 项目 | 内容 |
|---|---|
| 日期 | 2026-12-22 |
| 环境 | Python 3.11.1、SQLite 3.45.1、Node 22.22.3 |
| 测试命令 | `.venv/bin/python -m pytest -q` → 31 passed；`cd apps/web && npm run build` → 通过 |
| 真实服务 | `uvicorn apps.api.main:app --host 127.0.0.1 --port 8765`，HTTP 实测通过 |

## 验收用例（AC-01 至 AC-12）

| 编号 | 用例 | 方法 | 结果 |
|---|---|---|---|
| AC-01 | 概念问题「仁是什么」返回 1.2、12.1、6.28 三处原文及英译对照 | 契约测试 + HTTP 实测 | 通过 |
| AC-02 | 原句片段「學而時習之」逐字命中 1.1 | 契约测试 + HTTP 实测 | 通过 |
| AC-03 | 短词「學」降级命中，提示出现，仍逐字校验 | 契约测试 | 通过 |
| AC-04 | 观点「人性可改变吗」并置 support 17.2 与 oppose 17.3，标注「说法冲突」 | 契约测试 + HTTP 实测 | 通过 |
| AC-05 | 库外问题拒答并写入缺口表 | 契约测试 + HTTP 实测 | 通过 |
| AC-06 | `restricted` 版本仅返回不超过 80 字符的短摘录 | 契约测试 | 通过 |
| AC-07 | 近似句「學而時習知」被校验闸门拦截 | 契约测试 | 通过 |
| AC-08 | 含 `<script>` 文本按 React 文本节点字面渲染 | 代码审查 + 单测 `test_special_characters_literal` | 通过 |
| AC-09 | 同一语料包重复导入段落数与索引数一致 | 集成测试 + 契约测试 | 通过 |
| AC-10 | 1280px 与 375px 响应式布局 | 2026-12-25 Chromium 实测四态无横向溢出、键盘可达、焦点可见；截图人工核验 | 通过 |
| AC-11 | 服务仅监听 127.0.0.1，前端无外部请求 | 启动参数 + 前端相对路径代码审查 | 通过 |
| AC-12 | 类型检查与生产构建通过 | `npm run build` | 通过 |

## Go / No-Go 清单（GO-01 至 GO-16）

| 编号 | 检查项 | 结果 |
|---|---|---|
| GO-01 至 GO-09 | 对应 AC-01 至 AC-09 | 通过 |
| GO-10 | 响应式（AC-10） | 通过（2026-12-25 Chromium 实测） |
| GO-11 至 GO-15 | 隐私、构建、授权清单、文档同步、性能实测 | 通过 |
| GO-16 | 主基线版本与锁文件一致；Python 3.11 与 Node 20.19 下限单测与构建通过 | 通过（Python 3.11.1 / 内核 3.10 语法 / Node 20.19.0 与 22.22.3 实测） |

## 设计与口径记录

1. 逐字校验按入库原文用字执行，不改写正文与展示引文。V0.1.1 起查询侧在无原字面与主题别名候选时，用 OpenCC 生成繁体候选重新检索；候选能否展示仍由逐字闸门裁定，展示引文始终为原文逐字字面（详见 2026-12-23 补充验收）。
2. 《論語》中文原文与 Legge 英译的古腾堡数字化版本在 17.2 与 17.3 的章次切分不同：中文版将两句合并于 17.2，英译分为两章。因此观点冲突组的两条证据取自英译 17.2 与 17.3，17.3 无中文对应段落，界面如实显示「此版本在该坐标无对应段落」，不跨坐标借用。
3. 两份文本的交集逻辑坐标为 470 个，中文 489 段、英译 482 段，共 971 段入库。
4. 主题坐标映射共 8 条已审核记录、17 条别名，全部为人工标引数据，不含程序自动推断。

## 2026-12-23 补充验收（0.1.1 未发布）

| 项目 | 内容 |
|---|---|
| 日期 | 2026-12-23 |
| 环境 | Python 3.11.1、SQLite 3.45.1、Node 22.13.0 |
| 测试命令 | `.venv/bin/python -m pytest -q` → 50 passed；`cd apps/web && npm run build` → 通过；CI 单文件行数上限检查 → 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-13 | 两本不同作品共享逻辑坐标 `1.1` 时 URN 前缀各异、对照不串书 | `tests/integration/test_multibook.py` | 通过 |
| AC-14 | 简体「学而时习之」命中繁体逐字原文；近似句「学而时习知」仍拒答 | 单测 + 集成测试 + HTTP 实测 | 通过 |
| AC-15 | 字符级子引用越界偏移返回 `E-002` | 集成测试 + HTTP 实测 | 通过 |
| AC-16 | 主题坐标引用 `target_ref` 非法格式抛 `InvalidUrnError` | `tests/unit/test_urn.py` | 通过 |

## 2026-12-24 补充验收（0.1.2 未发布）

| 项目 | 内容 |
|---|---|
| 日期 | 2026-12-24 |
| 环境 | Python 3.11.1、SQLite 3.45.1、Node 22.13.0 |
| 测试命令 | `.venv/bin/python -m pytest -q` → 61 passed；`cd apps/web && npm run build` → 通过；CI 单文件行数上限检查 → 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-17 | 《道德經》中英双版各 81 章逐章对齐，第 1、6、8、11、24、68、81 章语义对应 | `tests/unit/test_tao_parser.py` + 导入后 SQL 核对 | 通过 |
| AC-18 | 真实双作品共存共 1133 段、551 对齐坐标、12 条主题坐标，查询与对勘不串书 | `tests/integration/test_real_multibook.py` + HTTP 实测 | 通过 |
| AC-19 | 简体「无为」「道可道」命中《道德經》繁体逐字原文并附 Legge 英译 | 集成测试 + HTTP 实测 | 通过 |
| AC-20 | `scripts/ingest.py` 重复导入幂等，`--refresh-topics` 只刷新目标作品主题坐标 | 契约测试 + 导入实测 | 通过 |

## 2026-12-24 补充验收（0.1.4 未发布）

| 项目 | 内容 |
|---|---|
| 日期 | 2026-12-24 |
| 环境 | Python 3.11.1、SQLite 3.45.1、Node 22.13.0 |
| 测试命令 | `.venv/bin/python -m pytest -q` → 81 passed；`cd apps/web && npm run build` → 通过；CI 单文件行数上限检查 → 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-21 | 四种引文格式均含完整 CTS URN，plain/markdown 逐字保留原文，译文标注译者 | `tests/unit/test_citation.py` | 通过 |
| AC-22 | `/api/cite/{urn}` 导出可用，非法格式返回 `E-001`，越界偏移返回 `E-002` | `tests/contract/test_citation_api.py` | 通过 |
| AC-23 | 带字符偏移 URN 在 `/api/passages/{urn}` 与 `/api/cite/{urn}` 中偏移不漂移 | 回归契约测试 | 通过 |
| AC-24 | 网页证据卡片「复制引文」按钮构建通过，请求仅指向同源 `/api` | `npm run build` + 代码审查 | 通过 |
| AC-25 | MCP stdio 握手、只读工具清单、通知不回响应、未知方法返回 `-32601` | `tests/contract/test_mcp_stdio.py` | 通过 |
| AC-26 | `verify_quote` 逐字命中返回精确偏移与 URN；错误引文拒答并记缺口 | `tests/contract/test_mcp_stdio.py` | 通过 |
| AC-27 | MCP 运行时不加载 FastAPI/uvicorn，并可通过官方 MCP SDK 子进程互操作 | `tests/contract/test_mcp_stdio.py` | 通过 |

## 2026-12-25 v0.1.0 发版验收（GO-01 至 GO-16 全通过）

| 项目 | 内容 |
|---|---|
| 环境 | Python 3.11.1、SQLite 3.45.1、Node 20.19.0 与 22.22.3、Chromium（Playwright） |
| 测试命令 | `.venv/bin/python -m pytest -q` → 103 passed；`npm ci && npm run build`（Node 20.19 与 22）→ 通过；CI 单文件行数上限检查（含 `apps/mcp`）→ 通过 |

| 编号 | 检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-28 | FR-013 缺口按规范化查询聚合、按次数排序、标引待办与导入审计 | `tests/unit/test_gaps.py` + `tests/contract/test_gaps_admin.py` | 通过 |
| AC-29 | FR-013 CSV 导出与本机维护命令行，公网演示模式不可见 | `/api/gaps/export.csv` + `scripts/gaps.py` 契约测试 | 通过 |
| AC-30 | FR-012 TEI P5 与 ZIM 条目导入、幂等、清洗留痕与授权门控 | `tests/unit/test_tei_parser.py` + `tests/integration/test_ingest_document.py` | 通过 |
| AC-31 | NFR-11 正文与标签配色对比度达到 WCAG 2.1 AA（>=4.5:1） | `tests/unit/test_accessibility.py` + 截图人工核验 | 通过 |
| AC-32 | NFR-13 全部 `EvidenceHit` 构造路径过逐字校验闸门（静态调用图） | `tests/unit/test_verbatim_paths.py` | 通过 |
| AC-33 | AC-10 1280px / 375px 四态无横向溢出、键盘可达、焦点可见、外联 0 | Chromium 实测与截图人工核验 | 通过 |
| AC-34 | GO-16 兼容下限：内核 Python 3.10 语法、Node 20.19 构建通过 | AST `feature_version=(3,10)` + Node 20.19.0 `npm ci && npm run build` | 通过 |

发版时发现并修复的三处真实缺陷：CI 行数检查漏 `apps/mcp`；桌面对勘双栏固定高度裁切长译本（改为自适应 CSS Grid 并移除 `react-resizable-panels`）；API 与 MCP 的对勘段落构造绕过逐字校验闸门（收拢到 `core/services/passage.py` 的 `counterpart_hits`）。

## 2026-12-26 补充验收（0.2.0 未发布）

| 项目 | 内容 |
|---|---|
| 测试命令 | `.venv/bin/python -m pytest -q` → 110 passed；CI 单文件行数上限检查 → 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-35 | 受控词表精确匹配与问法后缀剥离，draft 条目不参与，篡改句不扩展 | `tests/unit/test_vocabulary.py` | 通过 |
| AC-36 | 「仁爱是什么」「无为而治的意思」「学习的方法」命中已审核主题坐标且逐字通过 | `tests/contract/test_vocabulary_api.py` | 通过 |
| AC-37 | 词表启用后 AC-03 短词降级、AC-07 篡改拦截与库外拒答语义不变；MCP 共用同一词表 | `tests/contract/test_vocabulary_api.py` | 通过 |

## 2026-12-27 补充验收（0.2.0 / 0.3.0 未发布）

| 项目 | 内容 |
|---|---|
| 测试命令 | `.venv/bin/python -m pytest -q` → 122 passed；`./bootstrap.sh --no-start` → 通过；CI 单文件行数上限检查（含 `apps/router`）→ 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-38 | 全自动词表派生只收录已授权正文逐字出现过的字面，幂等且可整文件删除 | `tests/unit/test_vocab_auto.py` + `tests/integration/test_auto_vocab_cli.py` | 通过 |
| AC-39 | `bootstrap.sh --no-start` 建环境、装锁文件、导入语料并派生自动词表 | 本机实跑 | 通过 |
| AC-40 | 本地模型路由默认关闭；启用后只输出经逐字校验与授权门控的 URN，不生成文字 | `tests/unit/test_router.py` + `tests/contract/test_router_api.py` | 通过 |
| AC-41 | `local-http` 只接受回环地址，伪造 URN 与解释文本被拦截 | `tests/unit/test_router.py` + 本机模拟服务契约测试 | 通过 |

## 2026-12-27 补充验收（0.3.0 未发布）

| 项目 | 内容 |
|---|---|
| 测试命令 | 隔离环境安装 `requirements.lock` 后 `.venv/bin/python -m pytest -q` → 131 passed、1 skipped；单源文件行数上限检查 → 通过 |

| 编号 | 新增检查项 | 方法 | 结果 |
|---|---|---|---|
| AC-42 | 《孟子》中文原本 260 段按 14 卷 260 章切分，授权登记完整，4 条真实缺口转为逐字命中且无虚构对勘 | `tests/unit/test_mencius_parser.py` + `tests/integration/test_real_multibook.py` | 通过 |
| AC-43 | 三作品共存时 URN 与对勘不串书，语料外查询仍拒答并记缺口 | `tests/integration/test_real_multibook.py` | 通过 |
| AC-44 | 上下文按同父章节展开，不跨卷串章；单级坐标保持顺序窗口；响应含 `scope` | `tests/unit/test_chapter.py` + `tests/integration/test_real_multibook.py` | 通过 |
