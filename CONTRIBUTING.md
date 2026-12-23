# 贡献指南

## 提交格式

`type(scope): content`，其中 type 取 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`chore`。示例：`feat(core): 增加段落级字符偏移校验`。

## 代码约束

- 核心不变量 INV-1 至 INV-5 优先于任何功能或性能改动。
- `core/` 不 import FastAPI、sqlite3 或前端相关模块；展示判定只出现在 `core/services`。
- 单源文件目标不超过 300 行；超出按职责拆分。
- 新增涉及坐标、逐字校验、授权门控、拒答的改动必须同时新增测试。
- 前端禁止 `dangerouslySetInnerHTML`，引文以 React 文本节点渲染；颜色使用设计令牌，不硬编码。
- 新增依赖前回答四个问题：解决哪个具体需求、现有依赖能否完成、传递依赖与许可义务、移除成本。
- schema 或既有数据语义变更须在 `adapters/sqlite/migrations/` 追加编号脚本（`NNN_说明.sql`），同步提升 `SCHEMA_VERSION`，并补一条迁移测试；已发布的迁移脚本不得修改，只能追加新版本。

## 语料与映射数据

- 每本入库文本须先在 `corpora/LICENSES.csv` 登记授权状态、辖区、凭证与来源链接。
- 原书公版不推导出译本公版；缺授权记录默认拒绝入库。
- 仍在版权期的文本不得全文入库，仅允许坐标与极短摘录。
- 主题坐标映射须填写标引依据与审核状态，仅 `approved` 记录参与检索。
- 提交语料前执行 `python scripts/ingest.py` 与 `.venv/bin/python -m pytest -q`，确认幂等与校验通过。

## 许可

本项目按内容类型分别授权，提交即表示同意按对应许可授权（inbound = outbound）：

| 改动类型 | 适用许可 | 要求 |
| --- | --- | --- |
| 源代码（`core/`、`adapters/`、`apps/api/`、`apps/web/src/`、`scripts/`、`tests/`） | MIT，见 `LICENSE` | 保留文件头版权与许可声明，不新增与 MIT 冲突的条款 |
| 文档与说明文字（`docs/`、根目录 Markdown） | CC BY 4.0，见 `LICENSE-DOCS.md` | 引用他人文字须注明来源与许可，不得引入 ND 或 NC 条款 |
| 第三方语料（`corpora/`） | 保留原有许可或版权 | 先核验授权并登记 `corpora/LICENSES.csv`，来源声明随文件保留 |

第三方组件不得重新许可。新增或升级依赖须核对上游许可，并同步更新 `THIRD-PARTY-NOTICES.md`。
原文中的版权声明、许可文本（如 Project Gutenberg 头尾声明）属受保护内容，禁止删除或改写。

## 版本与文档同步

依赖版本变更须同步更新 `docs/04-VERSION-MATRIX.md`、`requirements.lock` 或 `apps/web/package-lock.json`；架构变更须先更新 `docs/02-ARCHITECTURE.md` 第 12 节 ADR 与正文，再修改代码，两者在同一提交内完成。
