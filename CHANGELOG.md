# 变更记录

## 未发布

许可：

- 代码沿用 MIT，版权署名改为 `© 2026 xiaoyu-hue`，许可文本恢复为 SPDX 标准原文，不再附加例外条款。
- 新增 `LICENSE-DOCS.md`：文档采用 CC BY 4.0（SPDX：`CC-BY-4.0`），附官方法律文本与署名格式。
- 新增 `THIRD-PARTY-NOTICES.md`：逐项登记 22 个 Python 依赖与 14 个前端直接依赖的许可，声明第三方保留原有许可。
- 新增 `corpora/NOTICE.md`：明确 `corpora/` 语料不适用 MIT 与 CC BY 4.0，Project Gutenberg 头尾声明随文件保留。
- 新增 `apps/web/public/THIRD-PARTY-LICENSES.txt`：随 `apps/web/dist/` 分发的前端产物第三方许可清单，构建时自动复制。
- `README` 改为按内容类型的许可表，`CONTRIBUTING` 增加 inbound = outbound 授权说明，`pyproject.toml` 改用 SPDX 许可标识。

## 0.1.0 (2026-12-22)

首个可运行最小版本，基于 PRD、架构、实施计划与版本矩阵落地。

新增：

- 领域层：CTS URN 解析与生成、作品与表达模型、逐本授权判定、错误码 E-001 至 E-009。
- 内核服务：逐字校验闸门、授权门控、三路查询路由、并置与拒答编排、六步幂等导入。
- 存储层：SQLite 单文件、FTS5 trigram 外部内容表与同步触发器、1 至 2 字 LIKE 降级、主题坐标索引。
- 本机 API：查询、段落、上下文、书目、缺口与维护端点；每请求独立连接。
- 前端：React 19 + TypeScript 7 + Vite 8 + Tailwind 4 + shadcn/ui 源码组件 + Lucide + TanStack Query + Zustand + react-resizable-panels 4；逐字文本节点高亮、原本译本对勘、加载/错误/空/降级四态与响应式布局。
- 示例语料：《論語》中文原文（Gutenberg #23839）与 James Legge 英译（Gutenberg #3330），470 个共享坐标，8 条人工审核主题坐标，逐本授权登记。
- 文档与验证：README、CONTRIBUTING、版本矩阵、基准报告、验收清单、ADR 索引；31 项测试与前端生产构建通过。
