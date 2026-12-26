# 变更记录

## 0.3.0 (未发布，2026-12-27)

缺口驱动扩书：以本机真实拒答缺口为据，新增《孟子》中文全本。

- 用 25 条常见经典命题跑本机覆盖探针，记录 16 条真实拒答，其中「浩然之氣」「民為貴」「富貴不能淫」「得道者多助」4 条均为《孟子》原文，另「性善」「仁義」与已有坐标衔接。
- 新增 `adapters/parsers/mencius.py` 与 `corpora/mencius/mencius_zh_original.txt`（Project Gutenberg #24178，260 章按卷.章两级坐标切分，断言 14 卷 260 章与章序连续）；在 `corpora/LICENSES.csv`、`corpora/NOTICE.md` 登记授权凭证与底本说明。
- 新增 `corpora/topic_maps/mencius.json` 6 条人工审核主题坐标；`scripts/ingest.py` 注册 `mencius` 书规格。未取得可逐段核验的公版英译，本版不设对齐与对勘，不虚构译本。
- 测试由 122 增至 127（126 通过、1 跳过）；新增解析器单测与三作品共存集成测试，同步更新 MCP、公网演示与多书测试的数量断言。

章节结构扩展（V0.2 剩余项）：

- 新增 `core/services/chapter.py`：`parent_scope` 与 `sibling_window` 两个纯函数，按 CTS 逻辑坐标的点分层级限定上下文，仅在同父章节的连续兄弟段内展开，不用跨章段落补位；单级坐标（《道德經》）保持原有顺序窗口。
- `SqliteCorpusRepository.get_context` 改用层级边界；`GET /api/context/{urn}` 响应增加 `scope`（父章节路径）字段。新增单测与三作品上下文边界集成测试。
- 校正路线图口径：PRD 与架构文档均将「TEI P5 完整导入导出、ZIM 适配器」列入 V1.0，README 路线图同步归位；FR-012 已交付的单文档导入与清洗留痕保持不变。
- 测试由 127 增至 132（131 通过、1 跳过）。

## 0.2.0 (2026-12-27)

正式发布 v0.2.0，合并 V0.2 与 V0.3 已实现增量；122 项测试（121 通过、1 跳过）与 CI 通过。章节结构扩展、TEI P5 完整导入导出与 ZIM 适配器完善未纳入本版，仍列于路线图。

### V0.3 增量（2026-12-27）

V0.3 方案 C：可选「问题→坐标」本地模型路由，默认关闭、可整目录卸载（A-8）。

- 新增 `apps/router/`：定义 `LocalModelRouter` 契约与 `guarded_hits` 统一闸门；`local_http.py` 只接受 `127.0.0.1` / `localhost`，超时 2 秒，仅提取响应中的 `urn:cts:` 字符串；`deterministic.py` 提供零模型确定性实现。
- 模型输出的每个 URN 均须经 `core/services/passage.py` 的 `hit_from_passage` 逐字校验与授权门控，不生成解释文字，不改变三路主链路；`RoutePlan` 仅增加 `extra_hits` 数据字段，不含可选能力条件分支。
- 装配层通过动态导入加载，删除 `apps/router/` 即自动降级为 None；CI 行数检查与静态调用图检查覆盖该目录。
- 测试 114 增至 122；同步 README、PRD、架构设计与验收清单。
- README 顶部徽章从 32 枚精简至 12 枚（状态 3 枚、核心技术栈 9 枚），完整依赖与锁定版本仍见「技术栈」表与 `docs/04-VERSION-MATRIX.md`。

### V0.2 增量（2026-12-26）

V0.2 方案 B：受控词表与全自动缺口闭环，数据驱动降低人工标引的问法覆盖成本。

- 新增 `core/ports/vocabulary.py`、`core/services/vocabulary.py` 与 `adapters/vocabularies/file_vocabulary.py`；词表数据 `corpora/vocabularies/core.json` 含 7 条人工审核条目（仁、學、禮、性、道、無為、上善若水）。
- 查询侧仅在原字面、繁体变体两路候选皆空时，把「问法后缀剥离后精确匹配」的受控词条映射到已审核主题坐标；不做子串推断、不扩展字面片段路，保持 AC-03 短词降级与 AC-07 篡改拦截语义不变。
- 词表键规范化增加「爲」(U+7232) → 「為」(U+70BA) 异体字归一，仅作用于匹配键，不改写正文与展示引文。
- 全自动词表闭环：`core/services/vocab_auto.py` 与 `scripts/auto_vocab.py` 从高频缺口派生检索候选词，仅收录在已授权正文中逐字出现至少 2 次的字面，产物 `corpora/vocabularies/auto.json` 可整文件删除且已加入 `.gitignore`；不新增主题坐标、不判定立场、不放宽授权。
- 新增 `bootstrap.sh` 一键启动脚本（R-08）：建环境、装锁文件、导入语料、全自动派生词表并按 `127.0.0.1` 启动服务。
- 本机 API 与本机 MCP 共用同一词表；测试 103 增至 114；README 顶部补充全体技术栈徽章；同步 PRD、架构设计与验收清单。

## 0.1.0 (2026-12-25)

按 PRD 与实施计划完成 GO-01 至 GO-16 全部发布门槛，正式发布 v0.1.0。

- **FR-013 缺口回看**：新增 `core/services/gaps.py`、本机接口 `/api/gaps/summary` 与 `/api/gaps/export.csv`、维护命令行 `scripts/gaps.py`；支持规范化查询聚合、按次数或最近时间排序、标引待办、导入审计与 CSV 导出，公网演示模式不可见。
- **FR-012 单文档导入**：新增 `adapters/parsers/tei.py` 与 `scripts/ingest_document.py`，支持 TEI P5 XML、ZIM 条目与纯文本，清洗动作写入 `ingest_audits`，缺授权整批拒绝并回滚。
- **修复三处缺陷**：CI 行数检查补齐 `apps/mcp`；桌面对勘双栏改为自适应 CSS Grid，消除长译本裁切并移除 `react-resizable-panels`（前端直接依赖 7→6）；API 与 MCP 的对勘段落构造收拢到 `core/services/passage.py` 的 `counterpart_hits`，消除两条绕过逐字校验的路径。
- **发布验证**：新增对比度自动化检查（WCAG 2.1 AA）、逐字校验静态调用图检查；103/103 测试通过；Chromium 实测 1280px 与 375px 四态无溢出、键盘可达、外联 0；Python 3.11.1、内核 3.10 语法与 Node 20.19.0 / 22.22.3 构建通过；双作品 1133 段基准 P95 4.21 ms。
- **文档回填**：PRD、架构、实施计划、版本矩阵、QA 清单、基准记录与 README 中的「待实测 / 待审批 / 待验」全部替换为实测结论。

## 未发布

修复：

- 拒答原因语义修正。旧版把「短词（1–2 字）降级扫描后无命中」记为 `DEGRADED_TIMEOUT`，与真正的扫描超时混淆；现拆为 `RefusalReason` 枚举：`NO_VERBATIM_EVIDENCE`（常规无命中）、`DEGRADED_NO_HIT`（短词降级后无命中）、`DEGRADED_TIMEOUT`（保留给扫描超时，对应 `E-004`，V0.1 未触发）。
- `POST /api/query` 拒答响应的 `reason` 取值随之变化：短词无命中由 `DEGRADED_TIMEOUT` 改为 `DEGRADED_NO_HIT`。这是一处**对外契约变更**，按下表迁移。

| 旧值 | 新值 | 适用场景 |
| --- | --- | --- |
| `DEGRADED_TIMEOUT` | `DEGRADED_NO_HIT` | 查询短于 3 字且降级扫描无命中 |
| `DEGRADED_TIMEOUT` | `DEGRADED_TIMEOUT` | 降级扫描真的超时（V0.1 不产生） |
| `NO_VERBATIM_EVIDENCE` | 不变 | 常规查询无逐字命中 |

新增：

- `adapters/sqlite/migrations/`：版本化迁移目录，`002_gap_reason_semantics.sql` 将历史缺口记录中的 `DEGRADED_TIMEOUT` 归并为 `DEGRADED_NO_HIT`；`SCHEMA_VERSION` 升至 2，`init_db` 按版本号顺序执行未应用的脚本。
- 测试：新增契约用例（短词拒答原因与缺口落库）与三个迁移用例（版本覆盖、历史数据归并、重复执行幂等），测试总数 31 增至 35。

许可：

- 代码沿用 MIT，版权署名改为 `© 2026 xiaoyu-hue`，许可文本恢复为 SPDX 标准原文，不再附加例外条款。
- 新增 `LICENSE-DOCS.md`：文档采用 CC BY 4.0（SPDX：`CC-BY-4.0`），附官方法律文本与署名格式。
- 新增 `THIRD-PARTY-NOTICES.md`：逐项登记 Python 依赖与 14 个前端直接依赖的许可，声明第三方保留原有许可。
- 新增 `corpora/NOTICE.md`：明确 `corpora/` 语料不适用 MIT 与 CC BY 4.0，Project Gutenberg 头尾声明随文件保留。
- 新增 `apps/web/public/THIRD-PARTY-LICENSES.txt`：随 `apps/web/dist/` 分发的前端产物第三方许可清单，构建时自动复制。
- `README` 改为按内容类型的许可表，`CONTRIBUTING` 增加 inbound = outbound 授权说明，`pyproject.toml` 改用 SPDX 许可标识。

## 0.1.5 (未发布，2026-12-24)

按 PRD 初衷校正后的第一步：本机 stdio 只读 MCP 证据服务，默认关闭、零端口、零外联、零新增运行时依赖。

新增：

- `apps/mcp/`：MCP stdio JSON-RPC 2.0 最小只读实现（仅标准库），提供 `catalog`、`query`、`verify_quote`、`resolve_urn`、`get_context`、`cite` 六个只读工具；全部复用内核逐字闸门与授权矩阵，可整目录删除（A-8）。
- `scripts/mcp_server.py`：显式启动入口；`verify_quote` 支持全库或指定版本/坐标逐字核验，无命中拒答并记缺口（INV-3）。
- `core/services/passage.py`：把段落回读与逐字校验提炼为纯内核服务，API 与 MCP 共享同一份实现，消除重复逻辑。
- 测试：新增 stdio 协议契约、只读工具、零 HTTP 栈加载与官方 MCP SDK 子进程互操作测试，总数 77 增至 81（互操作测试在 SDK 未安装时自动跳过）。

## 0.1.4 (未发布，2026-12-24)

P1 第一块：可复现引文导出，顺带修复字符偏移回读缺陷。

新增：

- `core/services/citation.py`：纯函数引文导出，支持 `plain`（逐字原文 + 坐标 + 底本）、`gbt7714`（GB/T 7714—2015 参考文献著录）、`bibtex`、`markdown` 四种格式；不改变、不摘要已通过逐字校验的引文。
- `GET /api/cite/{urn}?style=...`：只读接口，公网演示模式同样可用。
- 网页证据卡片新增「复制引文」按钮，同源请求，无外部网络调用；重构建 `apps/web/dist/`。
- 测试：新增引文格式单测与接口契约测试，总数 63 增至 77。

修复：

- `hit_from_passage` 在返回带字符偏移的 URN 时，曾把偏移重置为段落起点（如 `@4-9` 变成 `@0-5`），导致 `/api/passages/{urn}` 与 `/api/cite/{urn}` 坐标漂移；现改为由 `verify()` 返回真实绝对偏移并统一构造 URN，同时为段落回读补上逐字校验闸门。
- 新增回归测试 `test_char_offset_preserved_on_passage_and_cite`。

## 0.1.3 (未发布，2026-12-24)

新增受支持的公网只读演示模式，默认本机不变量 INV-5 保持不变。

新增：

- `scripts/serve_public.py`：公网预览入口，按部署平台 `PORT` 绑定 `0.0.0.0`，启动时幂等导入已核验公版语料。
- `create_app(..., public_demo=True)`：不注册 `/api/gaps` 与 `/api/admin/ingest`（拆入 `apps/api/routes/admin.py`），未注册的 `/api/*` 路径返回 404 JSON，不被单页应用兜底。
- `present(..., record_gaps=False)`：演示模式拒答不写入缺口表，响应如实返回 `gap_recorded=false`。
- 契约测试 2 项（演示模式隔离与默认本机模式回归），测试总数 61 增至 63；同步 README 与 SECURITY.md 的公网边界。

## 0.1.2 (未发布，2026-12-24)

接入第二部真实公版原典，用真实扩书验证多书架构与导入工具链。

新增：

- 《道德經》中文原文（Project Gutenberg #7337，Produced by Ching-yi Chen，公版）与 James Legge 英译（Gutenberg #216，公版），保留来源方完整头尾声明；逐本登记于 `corpora/LICENSES.csv`，声明见 `corpora/NOTICE.md`。
- `adapters/parsers/tao.py`：按双空行章节边界切分 81 章，中文「第X章」与英译章号一一对应，逻辑坐标统一为 `1` 至 `81`。
- `corpora/topic_maps/tao.json`：4 条人工审核主题坐标（道、无为、上善若水、有与无），附标引依据。
- `scripts/ingest.py` 改为数据驱动的多书批量导入（`BookSpec` / `all_books`），主题映射按作品 URN 前缀增量刷新，不再全表清空。
- 测试：新增《道德經》解析器单测与真实双作品共存集成测试，总数 50 增至 61。

修复：

- 英译解析曾把章内孤立段号误判为章起点，改为以「章间两个空行 + 行首章号」这一确定性排版特征切分，并断言章节序列严格为 1..81。

## 0.1.1 (未发布，2026-12-23)

面向多书扩展与中文查询体验的 P0 改进，保持 INV-1 至 INV-5 不变。

新增：

- 作品级 CTS URN 字段：迁移 `003_work_urn_fields.sql` 为 `works` 表增加 `urn_namespace`、`urn_textgroup`、`urn_work`，`SCHEMA_VERSION` 升至 3；`IngestBatch.work_urn` 与 `WorkUrn` 值对象让新增作品无需改动展示层代码。
- 查询侧简繁候选：`core/ports/normalizer.py` 定义 `QueryNormalizer` 端口，`adapters/text/opencc_normalizer.py` 基于 OpenCC 0.1.7（Apache-2.0）生成繁体候选；仅在原字面与主题别名均无候选时触发，展示引文仍由逐字闸门按入库字面裁定。内核 `core/` 保持零第三方依赖。
- 主题坐标引用校验：`parse_target_ref` 严格校验 `expression_id:logical_passage`，非法数据不再抛出未捕获的 `ValueError`。
- `GET /api/passages/{urn}` 对字符级子引用做段落范围校验，越界偏移返回 `E-002`，避免 Python 负索引切片产生位置错误的引文。
- CI 增加单源文件 300 行上限检查，兑现 NFR-08。

修复：

- `get_counterparts` 按 `work_id` 过滤，消除不同作品共享同一逻辑坐标（如 `1.1`）时的对照串扰；`/api/query` 与 `/api/passages/{urn}` 均传入作品范围。
- `presenter.py` 移除写死的 `analects` 坐标常量，URN 全部由作品与版本数据生成。
- `docs/01-PRD.md` 中《理想国》「正义是什么」等与 V0.1 语料不符的示例改为《論語》「仁是什么」等真实用例。

依赖与测试：

- `requirements.lock` 新增 `opencc-python-reimplemented==0.1.7`，同步更新 `THIRD-PARTY-NOTICES.md` 与 `docs/04-VERSION-MATRIX.md`。
- 新增多书合成语料集成测试、OpenCC 适配器单测与主题坐标引用边界测试；测试总数 35 增至 50，全部通过。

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
