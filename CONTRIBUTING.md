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

## 语料与映射数据

- 每本入库文本须先在 `corpora/LICENSES.csv` 登记授权状态、辖区、凭证与来源链接。
- 原书公版不推导出译本公版；缺授权记录默认拒绝入库。
- 仍在版权期的文本不得全文入库，仅允许坐标与极短摘录。
- 主题坐标映射须填写标引依据与审核状态，仅 `approved` 记录参与检索。
- 提交语料前执行 `python scripts/ingest.py` 与 `.venv/bin/python -m pytest -q`，确认幂等与校验通过。

## 版本与文档同步

依赖版本变更须同步更新 `docs/04-VERSION-MATRIX.md`、`requirements.lock` 或 `apps/web/package-lock.json`；架构变更须先更新 `docs/02-ARCHITECTURE.md` 第 12 节 ADR 与正文，再修改代码，两者在同一提交内完成。
