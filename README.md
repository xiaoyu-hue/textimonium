# 文证 / Textimonium

[![CI](https://github.com/xiaoyu-hue/textimonium/actions/workflows/ci.yml/badge.svg)](https://github.com/xiaoyu-hue/textimonium/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v0.1.0-brightgreen.svg)](https://github.com/xiaoyu-hue/textimonium/releases/tag/v0.1.0)
[![Status](https://img.shields.io/badge/Status-v0.2%20dev-orange.svg)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-DOCS.md)

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168.4-009688.svg)](docs/04-VERSION-MATRIX.md)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-0.58.0-0F766E.svg)](docs/04-VERSION-MATRIX.md)
[![Pydantic](https://img.shields.io/badge/Pydantic-2.14.4-E92063.svg)](docs/04-VERSION-MATRIX.md)
[![Starlette](https://img.shields.io/badge/Starlette-1.11.2-4B8BBE.svg)](docs/04-VERSION-MATRIX.md)
[![SQLite](https://img.shields.io/badge/SQLite-3.34%2B-003B57.svg)](docs/04-VERSION-MATRIX.md)
[![FTS5 trigram](https://img.shields.io/badge/FTS5-trigram-0F766E.svg)](docs/02-ARCHITECTURE.md)
[![OpenCC](https://img.shields.io/badge/OpenCC-0.1.7-2563EB.svg)](docs/04-VERSION-MATRIX.md)

[![React](https://img.shields.io/badge/React-19.3.1-61DAFB.svg)](apps/web/package.json)
[![TypeScript](https://img.shields.io/badge/TypeScript-7.1.2-3178C6.svg)](apps/web/package.json)
[![Vite](https://img.shields.io/badge/Vite-8.4.5-646CFF.svg)](apps/web/package.json)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-4.3.5-06B6D4.svg)](apps/web/package.json)
[![TanStack Query](https://img.shields.io/badge/TanStack%20Query-5.108.9-FF4154.svg)](apps/web/package.json)
[![Zustand](https://img.shields.io/badge/Zustand-5.1.1-8B5CF6.svg)](apps/web/package.json)
[![Radix UI](https://img.shields.io/badge/Radix%20UI-1.5.4-111827.svg)](apps/web/package.json)
[![Lucide](https://img.shields.io/badge/Lucide-1.95.0-F56565.svg)](apps/web/package.json)
[![Node.js](https://img.shields.io/badge/Node.js-20.19%2B-5FA04E.svg)](docs/04-VERSION-MATRIX.md)
[![npm](https://img.shields.io/badge/npm-lockfile-CB3837.svg)](apps/web/package-lock.json)

[![MCP stdio](https://img.shields.io/badge/MCP-stdio%20readonly-7C3AED.svg)](README.md#本机-mcp-证据服务)
[![JSON--RPC 2.0](https://img.shields.io/badge/JSON--RPC-2.0-4F46E5.svg)](apps/mcp/protocol.py)
[![CTS URN](https://img.shields.io/badge/CTS-URN-1E40AF.svg)](README.md#坐标cts-urn)
[![TEI P5](https://img.shields.io/badge/TEI-P5-0F766E.svg)](adapters/parsers/tei.py)
[![pytest](https://img.shields.io/badge/pytest-9.2.0-0A9EDC.svg)](docs/QA-CHECKLIST.md)
[![httpx](https://img.shields.io/badge/httpx-0.29.0-0A9EDC.svg)](docs/04-VERSION-MATRIX.md)

面向合法公版与开放许可原典的本地证据引擎。

输入一个问题或一句原文，输出**可逐字核对的原文片段、精确版本与章节坐标**，并把同一坐标下的原本与译本并排呈现；库中查不到时直接拒答并写入缺口记录。不生成摘要，不替读者下结论。

名称由 *textus*（文本）与 *testimonium*（证言）合成，含义为「文本亲自作证」。

---

## 目录

- [它解决什么问题](#它解决什么问题)
- [五条不变量](#五条不变量)
- [不做什么](#不做什么)
- [快速开始](#快速开始)
- [使用方式](#使用方式)
- [本机 MCP 证据服务](#本机-mcp-证据服务)
- [真实示例](#真实示例)
- [语料与数据](#语料与数据)
- [架构](#架构)
- [技术栈](#技术栈)
- [设计与取舍](#设计与取舍)
- [开发](#开发)
- [测试与基准](#测试与基准)
- [已知限制](#已知限制)
- [错误码](#错误码)
- [路线图](#路线图)
- [许可](#许可)
- [安全与隐私](#安全与隐私)
- [贡献](#贡献)
- [引用与致谢](#引用与致谢)

---

## 它解决什么问题

读者需要确认「这句话出自哪本书、哪个版本、哪一段」时，通用问答系统给出的是**改写过的转述**：看着像原文，实际无法逐字回查；引错了版本、引错了译者，也没有任何提示。学术写作、编辑校对、经典阅读里，这种误差是硬伤。

文证不做改写，只做三件事：

1. **定位**：把问题或原句落到处、章、句的坐标上。
2. **校验**：拿坐标回库取原文，逐字比对，命中才展示。
3. **对勘**：同一坐标下的原本与译本分栏并置，差异一眼可见。

查不到就明说查不到，并把这个缺口记下来，作为下一轮补书的依据。

## 五条不变量

这五条是硬约束，优先于任何功能或性能改动。任何一条被破坏，项目即失去存在理由。

| 编号 | 不变量 | 如何保证 |
| --- | --- | --- |
| INV-1 | 任何显示为「原文」或「译文」的字符串，必须在其对应版本的入库正文中逐字命中 | 展示前统一经逐字校验闸门，未命中降级为 `NOT_FOUND` 或拒答 |
| INV-2 | 译句只能标记为「译文」，原本与译本分列对勘，不合并成一段 | 输出模型按 `expression_type` 分栏，前端只做同坐标并置 |
| INV-3 | 库中无逐字命中时输出「库中无原文可引」并写入缺口记录，不用相似段落冒充 | 无命中即返回 `status=refusal`，同时写 `gaps` 表 |
| INV-4 | 仅公版与开放许可版本允许全文入库与整段展示；其余仅给坐标与极短摘录；原书公版不推导出译本公版 | `core/domain/license.py` 的动作矩阵，逐本判定 |
| INV-5 | 所有计算在本机完成，服务只监听 `127.0.0.1`，前端无外部网络请求 | 服务绑定回环地址；前端只请求同源 `/api`；无遥测与远程字体 |

## 不做什么

以下都是**有意不做**，不是未完成：

- 不生成摘要、导读、评述，不给「某位思想家认为……」这类融合句。
- 不做语义向量检索：检索结果必须能被逐字回查，向量近邻不满足这个条件（见 ADR-002）。
- 不做心理、医疗、法律诊断或建议。
- 不做账号、云同步、公网部署、用户查询上传。
- V0.1 不承诺「全学科」，只用一本原典加一个译本验证端到端证据链是否成立。

## 快速开始

### 环境要求

| 依赖 | 版本 | 说明 |
| --- | --- | --- |
| Python | 3.11 及以上 | 服务层与内核均以此为准 |
| SQLite | 3.34.0 及以上 | 需要 FTS5 与 `trigram` 分词器 |
| Node.js | 20.19 及以上（可选） | 仅在修改前端源码时需要；日常使用不需要 |

### 一键启动（推荐）

```bash
./bootstrap.sh                 # 建环境、装锁文件、导入语料、全自动派生词表、启动本机服务
./bootstrap.sh --no-start      # 只准备环境与数据，不启动服务
./bootstrap.sh --port=8766     # 指定本机端口（默认 8765）
```

脚本幂等，可重复执行；全程只绑定 `127.0.0.1`。

### 手动四步启动

```bash
python3.11 -m venv .venv                  # 1. 建虚拟环境
source .venv/bin/activate                 # Windows: .venv\Scripts\activate
pip install -r requirements.lock          # 2. 按锁文件安装，版本可复现
python scripts/ingest.py                  # 3. 导入示例语料，生成 textimonium.db
uvicorn apps.api.main:app --host 127.0.0.1 --port 8765   # 4. 启动本机服务
```

浏览器打开 <http://127.0.0.1:8765> 即可使用。前端产物已随仓库提供（`apps/web/dist/`），无需 Node 环境。

导入成功时会逐本输出段落统计，形如：

```text
[confucian_analects] 导入：{'skipped': 0, 'passages': 971, 'expressions': 2}，对齐 470 条，主题坐标 8 条
[dao_de_jing] 导入：{'skipped': 0, 'passages': 162, 'expressions': 2}，对齐 81 条，主题坐标 4 条
```

导入是幂等的：重复执行不会产生重复段落，只会跳过已存在的内容。

### 确认服务正常

```bash
curl http://127.0.0.1:8765/api/health
# {"status":"ok","sqlite":"3.49.1","passages":1133}
```

`sqlite` 为运行时 SQLite 版本，`passages` 为库中段落总数。数字对不上说明第 3 步没跑成功。

## 使用方式

### 网页界面

- **查询框**：输入概念问题（`仁是什么`）、原句片段（`學而時習之`）或观点求证（`人性可改变吗`）。V0.2 起，无字面与主题命中时，受控词表会把常见问法（如「仁爱是什么」「无为而治的意思」「学习的方法」）精确映射到已审核主题坐标；只扩展候选，不改写引文、不推断篡改句。
- **结果分组**：按 `concept`（概念坐标）、`fragment`（字面片段）、`stance`（观点对照）三路呈现，同组内按坐标排序。
- **对勘区**：点开任一条，右侧显示同坐标下的全部版本，原文与译本分栏。
- **上下文**：按坐标向前后展开相邻段落，用于判断该句是否真的回答了问题。
- **复制引文**：每条证据提供「复制引文」按钮，输出逐字原文、完整 CTS URN、版本/译者与底本来源，可直接粘贴到笔记或文稿。
- **拒答**：无逐字命中时显示「库中无原文可引」，并提示缺口已记录。
- **状态**：加载、错误、空结果、短词降级四种状态各有独立呈现。

### 本机 API

服务同时是本机 API，前端只是它的一个消费者。`/docs`（Swagger）与 `/redoc` 在 V0.1 关闭，接口以下表为准。

| 方法 | 路径 | 作用 | 主要参数 |
| --- | --- | --- | --- |
| `GET` | `/api/health` | 探活；返回运行时 SQLite 版本与段落总数 | — |
| `GET` | `/api/catalog` | 书目：`works` 与 `expressions`，含每本的语言、译者、许可状态与凭证 | — |
| `POST` | `/api/query` | 三路查询，返回分组命中或拒答 | `query`（1–500 字，必填）、`include_routes`（默认三路全开）、`limit_per_route`（1–50，默认 10） |
| `GET` | `/api/passages/{urn}` | 按坐标取单段，附同坐标下的全部对照版本 | CTS URN |
| `GET` | `/api/context/{urn}` | 取该坐标的前后段落序列，供展开阅读 | CTS URN |
| `GET` | `/api/cite/{urn}` | 导出可回查引文（`plain` / `gbt7714` / `bibtex` / `markdown`） | CTS URN、`style`（默认 `plain`） |
| `GET` | `/api/gaps` | 查原始缺口记录（拒答时自动写入） | `limit`（默认 100，上限 500） |
| `GET` | `/api/gaps/summary` | 维护者本机：高频缺口聚合、标引待办与导入审计 | `min_count`、`limit`、`sort`（`count` / `recent`） |
| `GET` | `/api/gaps/export.csv` | 维护者本机：导出聚合缺口 CSV | `min_count`、`limit`、`sort` |
| `POST` | `/api/admin/ingest` | 本机维护：重跑导入，与命令行等价且幂等 | — |

`/api/admin/ingest`、`/api/gaps`、`/api/gaps/summary`、`/api/gaps/export.csv` 是无鉴权的本机维护接口，因为它们只能被 `127.0.0.1` 访问。**不要把本服务直接反向代理到公网**；需要公网预览时，使用 `scripts/serve_public.py` 启动只读演示模式（自动关闭维护与缺口接口）。

### 本机 MCP 证据服务

可选能力，**默认关闭**，需显式在 MCP 客户端（如 Claude Code、Cursor、Codex CLI）里把 `scripts/mcp_server.py` 配为 stdio（标准输入输出）命令。它不监听任何端口、不发起外部网络请求、不加载 FastAPI 与 uvicorn，运行时零新增第三方依赖；与网页界面和本机 API 共享同一个 `core/services/passage.py` 逐字回读与授权闸门。

```json
{
  "mcpServers": {
    "textimonium": {
      "command": "python3.11",
      "args": ["/绝对路径/textimonium/scripts/mcp_server.py", "--db", "/绝对路径/textimonium/textimonium.db"]
    }
  }
}
```

| 工具 | 作用 | 只读 |
| --- | --- | --- |
| `catalog` | 列出作品、版本与逐本授权状态 | 是 |
| `query` | 问题或线索 → 坐标分组或拒答 | 是（拒答记缺口） |
| `verify_quote` | 把一段引文交给逐字闸门，返回逐字命中、精确坐标、字符偏移与授权状态；无命中拒答 | 是（拒答记缺口） |
| `resolve_urn` | 按 CTS URN 回读逐字证据，附同坐标对勘 | 是 |
| `get_context` | 取前后相邻段落 | 是 |
| `cite` | 导出四种格式可复现引文 | 是 |

`apps/mcp/` 是独立目录，整套删除不影响本机 API、网页界面与内核；反向依赖方向为 `apps/mcp/ → core/ + adapters/`，内核仍零第三方依赖。互操作测试使用官方 MCP SDK 作为**可选测试端**（不进入运行时依赖与分发包），未安装时自动跳过。

### 维护者：缺口回看与单文档导入

缺口回看（FR-013）仅本机维护者可见，按规范化查询（NFKC、空白折叠、繁体字形统一）聚合，可按次数或最近时间排序，输出标引待办与导入审计，并导出 CSV：

```bash
.venv/bin/python scripts/gaps.py                     # 高频缺口清单与导入审计
.venv/bin/python scripts/gaps.py --sort recent       # 按最近出现时间排序
.venv/bin/python scripts/gaps.py --todo              # 未被主题别名覆盖的标引待办
.venv/bin/python scripts/gaps.py --csv --output gaps.csv  # 导出 CSV
```

单文档导入（FR-012）支持 TEI P5 XML、ZIM 条目纯文本与普通纯文本，必须先于 `corpora/LICENSES.csv` 登记授权凭证，缺记录整批拒绝并回滚；清洗动作写入 `ingest_audits` 审计表：

```bash
.venv/bin/python scripts/ingest_document.py --tei 书.xml --expression-id 版本标识
.venv/bin/python scripts/ingest_document.py --zim-entry 条目.txt --expression-id 版本标识
```

### 全自动词表闭环（无需人工）

```bash
.venv/bin/python scripts/auto_vocab.py             # 从高频缺口全自动派生词表，写入 auto.json
.venv/bin/python scripts/auto_vocab.py --dry-run   # 只查看派生结果，不写文件
```

派生条件全部确定性：缺口至少出现 2 次、剥离问法后缀后精确匹配、候选词**逐字出现在已授权正文中至少 2 次**、且不与人工词表或已审核主题别名重复。产物 `corpora/vocabularies/auto.json` 由 `.gitignore` 排除，可整文件删除；`bootstrap.sh` 已在启动时自动执行。`auto.json` 只提供检索候选词，不新增主题坐标、不判定立场、不生成引文，展示仍过逐字与授权闸门。授权凭证与主题坐标立场仍按法律与学术责任由人工核验登记。

### V0.3 可选本地模型路由（默认关闭）

`apps/router/` 是可整目录删除的「问题→坐标」插件（ADR A-8）。模型只输出 CTS URN，全部经 `core/services/passage.py` 的逐字校验与授权门控后才成为证据，不生成解释文字。默认不加载，需显式设置环境变量：

```bash
TEXTIMONIUM_ROUTER=deterministic ./bootstrap.sh      # 零模型确定性路由
TEXTIMONIUM_ROUTER=local-http TEXTIMONIUM_ROUTER_URL=http://127.0.0.1:9000/suggest ./bootstrap.sh
```

`local-http` 只接受 `http://127.0.0.1` 或 `http://localhost`，超时 2 秒，仅提取响应中的 `urn:cts:` 字符串；服务不可用时安静降级为常规三路查询，不产生外部请求。

### 坐标（CTS URN）

所有结果都带一个可长期引用的坐标，语法遵循 CTS URN：

```text
urn:cts:{命名空间}:{textgroup}.{work}.{version}:{章}.{节}[@{起始字符偏移}-{结束字符偏移}]
```

真实示例：

```text
urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1@0-41
urn:cts:textimonium:analects.confucian_analects.analects-en-legge:1.1
```

规则：

- `version` 是版本标识（`analects-zh-original`、`analects-en-legge`），不同版本共享同一套逻辑坐标（`1.1`）。
- 字符级子引用（`@start-end`）必须携带 `version`，且偏移成对出现、`end > start`。
- 坐标非法时返回 `E-002`，不返回空结果。

## 真实示例

当前内置《論語》中文原文（Project Gutenberg #23839，公版）与 James Legge 1893 年英译（#3330，公版），两版共享 470 个卷章坐标；另内置《道德經》中文原文（#7337，公版）与 James Legge 英译（#216，公版），共享 81 个章坐标。以下为《論語》查询的真实响应（已删减次要字段）：

```bash
curl -s -X POST http://127.0.0.1:8765/api/query \
  -H 'Content-Type: application/json' \
  -d '{"query":"学而时习之"}'
```

```json
{
  "status": "ok",
  "degraded": false,
  "groups": [
    {
      "route": "concept",
      "hits": [
        {
          "urn": "urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1@0-41",
          "logical_passage": "1.1",
          "expression_type": "original",
          "language": "zh-Hant",
          "license_status": "public_domain",
          "quote": "子曰：「學而時習之，不亦說乎？有朋自遠方來，不亦樂乎？人不知而不慍，不亦君子乎？」",
          "char_start": 0,
          "char_end": 41,
          "verification": "VERBATIM_OK",
          "counterparts": [
            {
              "expression_id": "analects-en-legge",
              "expression_type": "translation",
              "translator": "James Legge",
              "quote": "1. The Master said, 'Is it not pleasant to learn with a constant perseverance and application? ...",
              "verification": "VERBATIM_OK"
            }
          ]
        }
      ]
    }
  ]
}
```

库中没有的领域，返回明确拒答并记录缺口：

```json
{"status":"refusal","reason":"NO_VERBATIM_EVIDENCE","message":"库中无原文可引","gap_recorded":true}
```

`reason` 的取值即拒答原因本身：`NO_VERBATIM_EVIDENCE`（常规无逐字命中）、`DEGRADED_NO_HIT`（短于 3 字的查询降级扫描后仍无命中）。`DEGRADED_TIMEOUT` 保留给降级扫描真的超时（对应 `E-004`），V0.1 不会产生该值。

五类查询的预期行为：

| 提问 | 路径 | 预期输出 |
| --- | --- | --- |
| `仁是什么` | 概念主题坐标 | 1.2、12.1、6.28 三处原文及英译对照 |
| `學而時習之` | 字面片段 | 1.1 逐字命中，显示上下文与英译 |
| `学而时习之` | 字面片段（查询侧繁简候选） | 转繁体候选后命中 1.1，展示繁体逐字原文；概念别名路仍同时呈现 |
| `學` | 短词降级 | LIKE 降级扫描，提示较慢，仍逐字校验 |
| `人性可改变吗` | 观点对照 | 英译 17.2 与 17.3 并置，标注「说法冲突」 |
| `道可道` | 概念 + 字面片段 | 《道德經》第 1 章原文与 Legge 英译并置，坐标 `urn:cts:textimonium:tao.dao_de_jing.tao-zh-original:1` |
| `无为` | 概念主题坐标 | 《道德經》第 2 章「聖人處『無為』之事」及英译对照 |
| `量子纠缠实验验证` | 拒答 | 「库中无原文可引」，写入缺口表 |

逐字校验按入库原文用字执行，**不改写库中正文或展示引文**。当原字面与主题别名均无候选时，查询侧用 OpenCC 生成繁体候选重新检索；候选能否展示仍由逐字闸门裁定，展示的始终是原文逐字字面。OpenCC 是一对多映射，未覆盖的异体字仍会拒答。

## 语料与数据

| 项目 | 内容 |
| --- | --- |
| 作品 | 《論語》；《道德經》 |
| 版本 | 《論語》中文原文（Gutenberg #23839）+ James Legge 英译（#3330，1893）；《道德經》中文原文（#7337）+ James Legge 英译（#216） |
| 段落 | 合计 1133 段（《論語》971 段：中文 489、英文 482；《道德經》162 段：中文 81、英文 81） |
| 对齐坐标 | 合计 551 个逻辑坐标（《論語》470 个卷章坐标；《道德經》81 个章坐标） |
| 主题坐标 | 12 条人工审核记录（《論語》8 条、《道德經》4 条，`approved` 才参与检索） |
| 授权状态 | 四版均为公版，逐本登记于 `corpora/LICENSES.csv` |

目录约定：

```text
corpora/
├── LICENSES.csv                 # 逐本授权台账：辖区、凭证、来源、核对人与时间
├── NOTICE.md                    # 语料许可声明（不适用 MIT / CC BY 4.0）
├── sample_book/                 # 《論語》入库正文，保留来源方原始头尾声明
├── tao/                         # 《道德經》入库正文，保留来源方原始头尾声明
├── topic_maps/                  # 主题坐标映射，含标引依据与审核状态
└── vocabularies/                # 受控词表（人工审核，仅生成检索候选词）
```

新增一本书需要同时提供：授权凭证、切段规则（`adapters/parsers/`）、主题映射数据、作品级 URN 前缀（`WorkUrn`），在 `corpora/LICENSES.csv` 追加每版一行，并在 `scripts/ingest.py` 的 `all_books()` 注册书规格。缺授权记录的文本默认拒绝入库（见 `core/domain/license.py` 的 `OWNED_UNVERIFIED` 分支）；对勘与主题坐标按作品隔离，不会跨书串用同一逻辑坐标。

## 架构

分四层，依赖只允许向内：

```text
apps/web/         React 前端：查询、分组、对勘、上下文、四态
      │  HTTP（同源 /api）
apps/api/         FastAPI 本机接口：查询、段落、上下文、书目、缺口、维护
apps/mcp/         可选 stdio 只读 MCP 证据服务（默认关闭，可整目录删除）
apps/router/      可选 V0.3「问题→坐标」本地模型路由（默认关闭，可整目录删除）
      │  依赖倒置
core/services/    编排：三路查询路由、逐字校验闸门、并置与拒答、六步幂等导入
core/domain/      纯数据与规则：CTS 坐标、版本模型、授权矩阵、错误码（仅标准库）
core/ports/       端口：仓储、检索、主题索引、文字变体、受控词表五个最小接口
      │  实现
adapters/sqlite/  SQLite 适配：FTS5 trigram 外部内容表、同步触发器、1–2 字 LIKE 降级
adapters/parsers/ 语料结构解析（按书定制切段规则）
adapters/topics/  主题坐标索引实现
adapters/text/    查询侧简繁候选（OpenCC，独立于内核）
adapters/vocabularies/ 受控词表文件适配（人工审核条目）
```

目录树：

```text
core/domain/       # 坐标、模型、授权规则、错误码，纯标准库
core/ports/        # 仓储、检索、主题索引、文字变体、受控词表最小端口
core/services/     # 逐字校验闸门、查询路由、并置拒答、导入编排、受控词表扩展
adapters/sqlite/   # SQLite 实现、FTS5 trigram、schema 与版本化迁移
adapters/parsers/  # 语料结构解析
adapters/topics/   # 主题坐标索引实现
adapters/text/     # 查询侧简繁候选（OpenCC）
adapters/vocabularies/  # 受控词表文件适配
apps/api/          # FastAPI 本机接口，仅监听 127.0.0.1
apps/mcp/          # 可选 stdio 只读 MCP 证据服务（零端口、零外联）
apps/router/       # 可选 V0.3 本地模型路由（只输出坐标，可整目录删除）
apps/web/          # React + TypeScript + Tailwind + shadcn/ui 组件源码
corpora/           # 合法语料、逐本授权清单、主题映射与受控词表
docs/              # PRD、架构、实施计划、版本矩阵、基准、验收清单、ADR
scripts/           # 一键启动、导入、缺口回看、全自动词表与基准脚本
bootstrap.sh       # 零基础一键启动脚本
tests/             # 单元、集成、契约测试
```

一次查询的路径：

1. `plan_query` 归一化输入，同时向主题索引与 FTS5 检索取候选；短于 3 字时标记 `degraded` 并走 LIKE 降级。原字面与主题别名均无候选时，由注入的 `QueryNormalizer` 生成繁体候选再检索一次。
2. 命中主题坐标则按 `stance` 归入 `stance` 或 `concept` 路；命中字面片段则归入 `fragment` 路；两路皆空则按 `degraded` 决定分组标签。
3. `present` 逐条回库取正文、执行逐字校验、按许可决定全文或摘录、附同坐标对照版本。
4. 全部未命中则构造拒答，并写入缺口记录。

完整设计见 `docs/02-ARCHITECTURE.md`。

## 技术栈

| 层 | 组件 | 版本 | 用途 |
| --- | --- | --- | --- |
| 运行时 | Python | 3.11+（CI 覆盖 3.11 与 3.12） | 服务与内核 |
| 存储 | SQLite + FTS5 trigram | 3.34.0+（验证于 3.49.1） | 单文件库，全文与子串检索 |
| 接口 | FastAPI | 0.168.4 | 本机 HTTP 接口 |
| 接口 | Uvicorn | 0.58.0 | ASGI 服务器 |
| 接口 | Pydantic | 2.14.4 | 请求响应模型与校验 |
| 查询侧候选 | OpenCC（Python 实现） | 0.1.7 | 简体查询转繁体候选，仅用于扩大检索，不改写正文 |
| 前端 | React / React DOM | 19.3.1 | 界面 |
| 前端 | TypeScript | 7.1.2 | 类型检查（`tsc --noEmit`） |
| 前端 | Vite | 8.4.5 | 开发服务器与生产构建 |
| 前端 | Tailwind CSS | 4.3.5 | 样式与设计令牌 |
| 前端 | TanStack Query | 5.108.9 | 请求缓存与状态 |
| 前端 | Zustand | 5.1.1 | 轻量 UI 状态 |
| 前端 | Radix Slot / Lucide | 1.5.4 / 1.95.0 | 组件原语、图标（对勘分栏使用 CSS Grid） |
| 测试 | pytest + httpx | 9.2.0 / 0.29.0 | 单元、集成、契约测试 |

完整锁定的传递依赖见 `requirements.lock` 与 `apps/web/package-lock.json`，逐项许可见 `THIRD-PARTY-NOTICES.md`。

## 设计与取舍

每个决策都记在 `docs/02-ARCHITECTURE.md` 第 12 节，这里只列结论与代价。

| 决策 | 选择 | 代价 |
| --- | --- | --- |
| ADR-001 | SQLite 单文件作为唯一数据库 | 单机友好、零运维；扩展到千万字级需重新评估检索器 |
| ADR-002 | 用显式主题坐标索引，不用向量检索 | 结果可审计、可回查；覆盖面取决于人工标引量，不做「语义相似」兜底 |
| ADR-003 | 逐字校验独立于检索引擎 | 换检索引擎不影响不变量；多一次回库查询 |
| ADR-004 | 坐标采用 CTS URN + IFLA LRM 分层 | 可与古典学工具链互通；实现与表达成本高于自增 ID |
| ADR-005 | 内核为纯 Python 库，不 import 框架 | 内核可单测、可替换外层；需自建端口层 |
| ADR-006 | 前端按需裁剪依赖 | 体积与攻击面可控；组件需自己拼装，不用重型 UI 框架 |
| ADR-007 | 代码与语料许可分离 | 合规边界清晰；维护者须持续核查授权台账 |
| ADR-008 | 不做账号、云同步与公网部署 | 隐私最强、部署最简单；无法多设备协同 |
| ADR-009 | 前端静态产物纳入仓库 | 零基础用户免构建启动；仓库体积增加（构建产物约 340 KB） |
| ADR-010 | 每请求独立 SQLite 连接 | 规避线程亲和问题；连接开销可接受（基准见下） |

## 开发

### 本地开发环境

后端与前端分开运行，前端开发服务器把 `/api` 代理到本机 8765：

```bash
# 终端一：后端
source .venv/bin/activate
python scripts/ingest.py
uvicorn apps.api.main:app --host 127.0.0.1 --port 8765 --reload

# 终端二：前端热更新（127.0.0.1:5173，/api 代理到 8765）
cd apps/web
npm install
npm run dev
```

改完前端后重新构建产物，`public/` 下的第三方许可清单会自动复制进 `dist/`：

```bash
cd apps/web && npm run build      # tsc --noEmit && vite build
```

### 代码约束

- 核心不变量 INV-1 至 INV-5 优先于任何功能或性能改动。
- `core/` 不得 import FastAPI、sqlite3 或前端相关模块；展示判定只出现在 `core/services`。
- 单源文件目标不超过 300 行；超出按职责拆分。
- 涉及坐标、逐字校验、授权门控、拒答的改动必须同时新增测试。
- 前端禁止 `dangerouslySetInnerHTML`，引文以 React 文本节点渲染；颜色走设计令牌，不硬编码。
- 新增依赖前先回答：解决哪个具体需求、现有依赖能否完成、传递依赖与许可义务、移除成本。

## 测试与基准

### 测试

```bash
.venv/bin/python -m pytest -q
```

| 套件 | 用例数 | 覆盖内容 |
| --- | --- | --- |
| `tests/unit` | 70 | 坐标解析与生成、主题坐标引用校验、逐字校验、授权矩阵、URN 边界、繁简候选、《道德經》双版解析、引文格式、缺口聚合、对比度、静态调用图、TEI/ZIM 解析、受控词表与全自动派生、本地路由闸门 |
| `tests/integration` | 18 | SQLite 适配器、导入幂等、全链路、schema 迁移、多作品 URN 隔离、越界偏移、真实双作品共存、单文档导入与授权门控、全自动词表闭环 |
| `tests/contract` | 34 | 本机 API 契约：查询、段落、上下文、引文导出、缺口回看与 CSV、拒答原因、错误码映射、公网只读演示隔离、MCP stdio 互操作、受控词表、本地路由默认关闭与坐标闸门 |
| 合计 | 122 | 全部通过；CI 在 Python 3.11 与 3.12 上各跑一遍，并校验单源文件不超过 300 行（含 `apps/mcp` 与 `apps/router`） |

前端类型检查与生产构建一并纳入验证：

```bash
cd apps/web && npm run build
```

### 查询基准

```bash
.venv/bin/python scripts/benchmark.py
```

脚本取库中若干 3 字片段、概念问题、观点对照、短词降级与库外拒答，凑满 100 条，统计 P50 / P95 / 最大值。

| 环境 | 日期 | 样本 | P50 | P95 | 最大 |
| --- | --- | --- | --- | --- | --- |
| Python 3.11.1 / SQLite 3.45.1，单机本地（`docs/BENCHMARK.md` 基线） | 2026-12-22 | 100 | 0.65 ms | 2.38 ms | 16.90 ms |
| Python 3.12.11 / SQLite 3.49.1，2 vCPU 容器，3 GB 内存 | 2026-12-23 | 100 | 23.97 ms | 96.14 ms | 113.25 ms |
| Python 3.11.1 / SQLite 3.45.1，本机（双作品 1133 段，v0.1.0） | 2026-12-25 | 100 | 0.76 ms | 4.21 ms | 27.89 ms |

两次测量差一个数量级，说明该指标对 CPU 与运行环境高度敏感。设计门槛是 P95 小于 300 ms，两者都满足；但**引用性能数字时必须带上环境**，否则没有意义。复跑请以本机结果为准，并把环境一并记录。

`docs/BENCHMARK.md` 记录测量方法与设计目标，逐项验收清单见 `docs/QA-CHECKLIST.md`。

## 已知限制

- **只收录两部作品**：当前为《論語》与《道德經》各含原本与 Legge 英译。语料之外的任何问题都会拒答，这是设计而非故障。
- **繁简候选有限**：查询侧用 OpenCC 简体转繁体扩大候选，一对多映射与异体字不保证覆盖全部用字；展示引文仍严格逐字，无法命中即拒答。
- **不做语义检索**：说法与原文用字差异较大时，字面路径可能无命中。
- **覆盖面取决于标引**：12 条主题坐标是样例，概念类查询的召回直接受其限制。
- **短词较慢**：1–2 字查询走 LIKE 全表扫描，故标记 `degraded`；无命中时按拒答处理，缺口原因记为 `DEGRADED_NO_HIT`。
- **Windows 与 macOS 未验证**：验证环境为 Linux（本地容器与 GitHub Actions `ubuntu-latest`）。
- **预构建产物入库**：`apps/web/dist/` 随仓库分发（ADR-009），换取零构建启动，代价是仓库体积与「产物与源码可能不同步」的风险，需靠重新构建核对。

## 错误码

领域错误统一为 `{code, message, detail}`，HTTP 状态映射：`E-006` → 503，`E-005` → 404，其余 → 400。

| 错误码 | 含义 | 典型触发 |
| --- | --- | --- |
| `E-001` | 查询为空或参数格式错误 | 空白查询、`limit_per_route` 越界 |
| `E-002` | CTS 坐标语法错误 | 偏移不成对、`end <= start`、缺 `version` |
| `E-003` | 授权不足，禁止该操作 | 对 `restricted` 版本请求全文入库或整段展示 |
| `E-004` | 短词降级扫描超时 | 已定义、V0.1 未触发；短词无命中归入 `DEGRADED_NO_HIT`，不借用超时语义 |
| `E-005` | 坐标指向的段落不存在 | URN 合法但库中无该段 |
| `E-006` | 本机数据库不可用 | 库文件缺失、schema 未初始化 |
| `E-007` | 导入批次缺少授权登记记录 | 新语料未在 `LICENSES.csv` 登记 |
| `E-008` | 导入批次出现坐标冲突 | 同一坐标被两段正文占用 |
| `E-009` | 违反核心不变量 | 展示未通过逐字校验的文本 |

## 路线图

| 版本 | 范围 | 关键约束 |
| --- | --- | --- |
| V0.1（v0.1.0 已发布） | 2 部公版原典各含原本与译本（《論語》《道德經》共 4 版本，1133 段）；主题坐标索引与 FTS5 子串检索；逐字校验闸门；原本/译本并置；拒答与缺口；本机 API、网页界面、stdio 只读 MCP、缺口回看与单文档导入 | 零模型、零外部服务、规则与数据可人工审阅 |
| V0.2（进行中） | 受控词表与全自动缺口→词表闭环（0.2.0 已实现）；缺口回看、单文档导入、多书库、MCP 与一键启动（已完成）；章节结构扩展；缺口驱动的小步扩书；TEI P5 完整导入导出与 ZIM 适配器完善 | 保持内核接口不变，MCP 默认关闭且不监听端口 |
| V0.3（进行中） | 本地模型仅做「问题到坐标」路由的可选插件（`apps/router/`，可开关、可整目录卸载，已实现） | 不生成文字，不改变证据闸门与并置输出，只接受回环地址 |
| V1.0 | 学科分类轴（LCC 或中图法）、TEI P5 完整导入导出、多语料适配器、社区映射数据贡献流程 | 数据层与代码层许可持续分离 |

## 许可

本项目按内容类型分别授权，代码与文档不共用一份许可：

| 内容 | 许可 | 许可文件 |
| --- | --- | --- |
| `core/`、`adapters/`、`apps/api/`、`apps/mcp/`、`apps/router/`、`apps/web/src/`、`scripts/`、`tests/` 与 `bootstrap.sh` 软件源代码 | MIT | [`LICENSE`](LICENSE) |
| `docs/`、README、CONTRIBUTING 等说明与设计文档 | CC BY 4.0 | [`LICENSE-DOCS.md`](LICENSE-DOCS.md) |
| `corpora/` 第三方语料 | 保留原有版权状态与 Project Gutenberg License | [`corpora/NOTICE.md`](corpora/NOTICE.md)、[`corpora/LICENSES.csv`](corpora/LICENSES.csv) |
| 第三方依赖与组件 | 保留各自原有许可，不因收录而重新许可 | [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) |

版权署名：`© 2026 xiaoyu-hue`。

- **代码（MIT）**：可商用、可修改、可闭源再分发，保留版权声明与许可文本即可。
- **文档（CC BY 4.0）**：可转载、翻译、改编，须署名、附许可链接并注明是否修改，不得附加额外法律限制。

引用本文档时建议的署名格式：

> 文证 / Textimonium，© 2026 xiaoyu-hue，CC BY 4.0，https://github.com/xiaoyu-hue/textimonium

`corpora/` 中的文本与代码许可分离，逐本授权、辖区与来源凭证记录在 `corpora/LICENSES.csv`。向仓库贡献语料前须先完成授权核验并登记，缺授权的文本不得入库。

## 安全与隐私

- 默认服务只监听 `127.0.0.1`，不提供公网入口；查询内容不出本机。
- 前端无外部网络请求、无遥测、无远程字体，引文以文本节点渲染，不使用 `dangerouslySetInnerHTML`。
- 本机不保存用户身份信息；库中只存语料与缺口记录（`gaps` 表含查询原文，供补书复盘，可随时清空）。
- 受支持的公网形态只有 `scripts/serve_public.py` 显式开启的**只读演示模式**：仅收录已核验公版语料，不注册 `/api/gaps`、`/api/gaps/summary`、`/api/gaps/export.csv` 与 `/api/admin/ingest`，拒答不落库、不留存访问者查询。自行把默认服务 `--host 0.0.0.0` 或反向代理到公网仍属违背 INV-5，边界见 [`SECURITY.md`](SECURITY.md)。
- 安全与合规问题（许可门控绕过、逐字校验绕过、坐标越权读取等）请按 [`SECURITY.md`](SECURITY.md) 的方式私密报告，不要开公开 Issue。

## 贡献

提交格式 `type(scope): content`，`type` 取 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`chore`。

新增书库须同时提供授权凭证、切段规则与主题映射数据；涉及坐标、逐字校验、授权门控或拒答的改动须附对应测试。提交即表示同意按对应许可授权（代码 MIT、文档 CC BY 4.0、语料保留原许可）。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 引用与致谢

### 引用本项目

软件会持续变大，所以引用时必须带**版本号与引用日期**。当前版本 `0.1.0`（2026-12-22）。项目暂无 DOI，需要可复现定位时用 commit hash（例如 `b4869b3`）代替。

**中文论文（GB/T 7714—2015，顺序编码制）**：

```text
xiaoyu-hue. 文证(Textimonium): 面向公版与开放许可原典的本地证据引擎: v0.1.0[CP/OL].
  2026-12-22[2026-12-23]. https://github.com/xiaoyu-hue/textimonium.
```

`CP` 是 GB/T 7714—2015 中「计算机程序」的文献类型标识，`OL` 表示联机网络载体；电子资源须著录引用日期与访问路径，无出版地、出版者可省略。

**APA 第 7 版**：

```text
xiaoyu-hue. (2026). Textimonium / 文证 (Version 0.1.0) [Computer software].
  https://github.com/xiaoyu-hue/textimonium
```

**MLA 第 9 版**：

```text
xiaoyu-hue. Textimonium / 文证. Version 0.1.0, 2026, GitHub,
  github.com/xiaoyu-hue/textimonium.
```

**BibTeX**（可直接粘贴进 `.bib`）：

```bibtex
@software{textimonium2026,
  author  = {{xiaoyu-hue}},
  title   = {{文证 / Textimonium}: 面向公版与开放许可原典的本地证据引擎},
  year    = {2026},
  version = {0.1.0},
  license = {MIT},
  url     = {https://github.com/xiaoyu-hue/textimonium},
  note    = {Accessed: 2026-12-23}
}
```

仓库根目录的 [`CITATION.cff`](CITATION.cff) 是上述元数据的机器可读版本，已通过 CFF 1.2.0 校验；GitHub 仓库页右侧「Cite this repository」直接读取该文件。

一处需要你自己补：作者字段目前只有 GitHub 账号 `xiaoyu-hue`，没有公开真名。若期刊要求真实姓名与单位，需要作者本人填写，任何人不得代填。

### 引用具体原文

**引的是书，不是这个工具。** 正确的引用对象是「作品 + 版本（译者）+ 坐标」，本项目只提供定位与校核。

中文原文：

```text
《論語·學而》第一章：「學而時習之，不亦說乎？」
（urn:cts:textimonium:analects.confucian_analects.analects-zh-original:1.1；
底本：Project Gutenberg eBook #23839）
```

英译（引用译文必须写明译者与译本年份，否则无法回查用词）：

```text
Confucius, The Analects, trans. James Legge (1893), 1.1:
"Is it not pleasant to learn with a constant perseverance and application?"
(urn:cts:textimonium:analects.confucian_analects.analects-en-legge:1.1;
Project Gutenberg eBook #3330)
```

四条注意：

1. **同一坐标在不同译本里字面不同**。只写「《論語》1.1」不足以回查，必须带译者或版本标识。
2. **逻辑坐标不等于纸本页码**。`1.1` 是篇章坐标，纸本页码随出版社变化；两者要对照时请自行按纸本核一遍。
3. **命名空间不要改写**。本项目用 `textimonium` 命名空间，与 `greekLit` 等官方命名空间并列，不是对方的子集；引用时照抄，不要替换。
4. **原著公版不等于译本公版**。引用 Legge 译本时，公版依据是译者卒年（1897）与出版年（1893），不是孔子卒年。这是 INV-4 的直接后果。

### 语料来源与致谢

| 作品 | 版本与来源 | 制作 / 译者 | 权利状态 | 原始声明 |
| --- | --- | --- | --- | --- |
| 《論語》 | Project Gutenberg eBook [#23839](https://www.gutenberg.org/ebooks/23839)，2007-12-13 发布，2014-01-27 更新 | Produced by Wen Yen | 公版（作者卒于公元前 479 年） | 头部声明与尾部 Project Gutenberg License 完整保留 |
| *The Analects of Confucius (from the Chinese Classics)* | Project Gutenberg eBook [#3330](https://www.gutenberg.org/ebooks/3330)，2002-07-01 发布，2021-01-08 更新；The Chinese Classics Vol. I，1893 | James Legge（1815–1897） | 公版（译者卒于 1897 年） | 同上 |

逐本授权凭证、辖区判断与核对时间见 [`corpora/LICENSES.csv`](corpora/LICENSES.csv)，许可声明见 [`corpora/NOTICE.md`](corpora/NOTICE.md)。

再分发语料须遵守 [Project Gutenberg License](https://www.gutenberg.org/policy/license.html)：

- 分发任何 Project Gutenberg 作品时，须显著展示其要求的声明句，并附指向完整许可的有效链接（该声明已随两份文本保留）。
- 不得在未获许可的情况下收费分发；使用「Project Gutenberg」字样作书名、封面或宣传须遵守其商标规则。
- 在致谢、参考文献或版权页中提及 Project Gutenberg 并附链接，属于其明确允许的用法。

感谢 Project Gutenberg 及其志愿者长期的录入、校对与开放分发工作：没有公版数字语料，这个项目无从建立。

### 标准与规范

| 规范 | 在本项目中的用途 | 出处 | 规范自身的许可 |
| --- | --- | --- | --- |
| CTS URN 2.0.rc.1 | 坐标语法与语义（`urn:cts:…`） | C. Blackwell、N. Smith 编，Center for Hellenic Studies 技术工作组，2014 年 2 月，[规范正文](https://cite-architecture.github.io/ctsurn_spec/) | CC BY-SA 4.0（仅覆盖规范文本，不影响本项目代码许可） |
| IFLA LRM（2017） | 作品 / 内容表达 / 载体的分层，对应 `textgroup.work.version` | P. Riva、P. Le Bœuf、M. Žumer，IFLA FRBR 评审组整合编辑组，2017 年 8 月，2017 年 12 月修订 | CC BY 4.0 |
| GB/T 7714—2015 | 中文参考文献著录格式 | 国家标准《信息与文献 参考文献著录规则》，全文请以标准出版渠道为准 | 国家标准 |
| Project Gutenberg License | 语料再分发条件 | [gutenberg.org/policy/license.html](https://www.gutenberg.org/policy/license.html) | Project Gutenberg 自有条款 |

本项目的 URN 解析器只实现该规范中本仓库实际用到的子集（`textgroup.work.version` + 章节节点 + 字符偏移），未实现 exemplar 层与按词选取。

### 上游开源项目

这个项目站在一批成熟开源组件上，全部按各自原有许可使用，明细与版权行见 [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md)：

- **本机服务**：FastAPI、Starlette、Uvicorn、Pydantic。
- **存储与检索**：SQLite 及其 FTS5 扩展（`trigram` 分词器）。
- **界面**：React、Vite、Tailwind CSS、Radix UI、TanStack Query、Zustand、Lucide。
- **工具链**：pytest、httpx、TypeScript、npm。

### 若本项目的输出被用于发表

建议在「方法」或「数据可用性」部分写清三件事：本项目版本（或 commit hash）、被引段落的完整 URN、以及该版本对应的语料来源与授权状态。这样读者才能独立复现同一条证据，而不必信任本项目的输出。

用本项目核对过引文，不等于替原作者背书；本项目只保证「这段字确实在该版本该坐标下逐字存在」。
