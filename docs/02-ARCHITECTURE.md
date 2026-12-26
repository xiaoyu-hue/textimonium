# 文证 / Textimonium 架构设计文档

| 项目 | 内容 |
|---|---|
| 文档编号 | TD-ARC-001 |
| 版本 | 0.1.0 |
| 状态 | 基线已确认（v0.1.0 发版基线，2026-12-25 完成 GO-01 至 GO-16 验收） |
| 日期 | 2026-12-22 |
| 适用范围 | V0.1 最小可验证版本，兼顾 V0.2 至 V1.0 的扩展边界 |
| 关联文档 | TD-PRD-001《产品需求文档》、TD-IMP-001《可实施计划方案》、TD-VER-001《版本与兼容性矩阵》 |

## 修订记录

| 版本 | 日期 | 变更摘要 |
|---|---|---|
| 0.1.0 | 2026-12-22 | 建立分层架构、模块边界、数据模型、核心链路、接口契约与 ADR 基线 |

---

## 1. 架构目标与约束

### 1.1 目标

1. 让 PRD 中的五条不变量（INV-1 至 INV-5）由代码结构强制保证，而不是靠开发者自觉。
2. 内核与框架、数据库、界面彻底分离。内核是纯 Python 库，可在 CLI、本机服务、批处理与单元测试中复用。
3. 新增一本书或一套主题映射数据，只增加数据与必要适配器，不改领域逻辑。
4. 单文件可读、模块职责单一、依赖方向单向，新工程师可在 30 分钟内定位主链路。
5. 全部计算在本机完成，不引入云依赖、账号体系与模型依赖。

### 1.2 明确的反目标

不做微服务、不做分布式、不做 Kubernetes 部署、不做消息队列、不做完整六边形架构与 DI 容器、不做通用 ORM、不做插件热加载框架、不做多租户权限系统。这些结构在当前单机单用户规模下只增加认知成本与维护成本。

### 1.3 技术选型基线

| 层 | 技术 | 主基线（2026-12-22 实测最新稳定） | 兼容下限 | 选定理由 |
|---|---|---|---|---|
| 内核 | Python 标准库优先 | Python 3.15.3 | 3.10（纯标准库） | 文本、XML 与语料处理生态完备；Perseus/Scaife 同类数字人文系统采用 Python 后端 |
| 检索与存储 | SQLite 单文件，FTS5 trigram | 随 Python 3.15 内置版本 | SQLite 3.34.0 | 零服务、单文件可分发；trigram 支持中文与拉丁文子串；Perseus ATLAS 亦采用 SQLite 存文本与对齐 |
| 本机接口 | FastAPI，仅监听 127.0.0.1 | 0.168.4 | Python 3.11 | 轻量、自带类型化参数校验、适合本机单用户 |
| 前端 | React + TypeScript + Vite | 19.3.1 / 7.1.2 / 8.4.5 | React 18.3 / Node 20.19 | 与指定组件生态一致，类型契约明确 |
| 样式与组件 | Tailwind CSS + shadcn/ui（源码纳入仓库，底层 Radix UI） | 4.3.5 / shadcn CLI 4.24.1 | 使用预构建产物兼容 v3 环境 | 设计令牌统一，组件源码可控可改 |
| 图标 | Lucide React | 1.95.0 | React 16.5.1 | 单一图标源 |
| 服务端状态 | TanStack Query | 5.108.9 | React 18 | 缓存、加载、错误与重试标准化 |
| 客户端 UI 状态 | Zustand | 5.1.1 | Node 12.20 | 仅管理选中版本、分栏比例与视图筛选 |
| 分栏布局 | CSS Grid（Tailwind 响应式类） | 内置 | 浏览器原生 | 原本与译本对勘：桌面双栏并排、窄屏上下堆叠，高度随内容自适应 |
| 暂缓依赖 | Motion、Magic UI、Aceternity UI、dnd-kit、Recharts | 不安装 | 不适用 | 与「最少必要依赖、避免过度装饰」约束冲突，按需再引入 |

版本策略为「主基线取最新稳定版，源码声明并测试明确兼容下限，低版本环境使用预构建产物或按降级路径调整」。完整依赖清单、官方兼容范围、CI 测试矩阵与降级路径见 TD-VER-001。运行时通过 `sqlite3.sqlite_version_info` 与依赖下限检查给出明确的不兼容提示，不静默降级。

---

## 2. 架构原则

| 编号 | 原则 | 具体做法 | 违反判定 |
|---|---|---|---|
| A-1 | 证据纪律优先 | 逐字校验闸门位于呈现之前，且独立于检索引擎 | 任意展示引文未经校验，或校验逻辑写进 SQL 查询 |
| A-2 | 内核纯净 | `core/` 不 import FastAPI、sqlite3、React 或任何 I/O 框架 | `core/` 中出现框架或数据库驱动依赖 |
| A-3 | 规则是数据 | 主题坐标、立场标签、授权登记、学科分类全部以数据文件与数据表承载 | 在代码中硬编码「某主题对应某章节」 |
| A-4 | 坐标先于文本 | 先定义 CTS 坐标与版本分层，再导入正文 | 导入时出现无坐标的裸文本段落 |
| A-5 | 端口最小化 | 仅在存在两个以上实现或明确的两个扩展点时才定义抽象接口 | 为单一实现创建接口、工厂与注册表 |
| A-6 | 依赖单向 | 接入层依赖应用层，应用层依赖领域层，基础设施层实现端口；领域层不依赖任何外层 | 出现反向 import 或循环依赖 |
| A-7 | 文件规模受控 | 单源文件目标不超过 300 行；超出按职责拆分 | CI 行数检查失败 |
| A-8 | 可删除性 | 任何 V0.3 可选能力（如本地模型路由）能以删除单个适配器目录的方式卸载 | 内核中出现可选能力的条件分支 |

---

## 3. 系统上下文

系统以本机进程方式运行，前端通过浏览器访问本地回环地址。外部只有合法语料源与代码仓库，运行期无任何外部网络调用。

```mermaid
flowchart LR
    Reader["读者（浏览器）"] -->|HTTP 127.0.0.1| Web["网页前端"]
    Maintainer["语料维护者"] -->|本机命令| Ingest["语料导入管线"]
    Maintainer -->|编辑数据文件| Mapping["主题坐标与授权登记"]
    Corpus["合法语料源<br/>公版书 / ZIM / TEI XML / 自有合法文本"] --> Ingest
    Mapping --> Ingest
    Ingest --> DB[("SQLite 单文件<br/>textimonium.db")]
    Web -->|REST 127.0.0.1| API["本机 API"]
    API --> Core["纯 Python 内核"]
    Core --> DB
    Repo[("GitHub 开源仓库<br/>代码 MIT / 语料逐本许可")] -.->|源码与映射数据| Maintainer
```

上下文边界说明：浏览器与本机 API 之间的通信只走回环地址；语料导入是离线维护动作，不暴露给普通读者；GitHub 仓库只承载代码、测试、映射数据与授权清单，不承载未经授权的书全文。

---

## 4. 分层视图

```mermaid
flowchart TB
    subgraph Client["前端 apps/web"]
        UI["页面与组件<br/>React + shadcn/ui + Tailwind"]
        Hooks["TanStack Query 服务端状态<br/>Zustand UI 状态"]
        UI --> Hooks
    end

    subgraph Edge["本机接入层 apps/api"]
        Routes["FastAPI 路由<br/>参数校验与 HTTP 映射"]
    end

    subgraph App["应用层 core/services"]
        Router["三路查询路由"]
        Verify["逐字校验闸门"]
        Present["并置与拒答编排"]
        Gate["授权门控"]
        IngestSvc["导入编排"]
    end

    subgraph Domain["领域层 core/domain"]
        Model["值对象与实体<br/>URN / Work / Expression / Passage / Evidence / Gap"]
        Invariant["不变量与规则"]
    end

    subgraph Ports["端口 core/ports"]
        P1["检索端口"]
        P2["语料仓储端口"]
        P3["主题索引端口"]
    end

    subgraph Adapters["基础设施 adapters"]
        A1["SQLite 实现<br/>FTS5 + 关系表"]
        A2["语料解析实现<br/>TEI / 纯文本 / ZIM"]
        A3["映射文件实现"]
    end

    Hooks -->|HTTP JSON| Routes
    Routes --> Router
    Router --> Verify
    Router --> Present
    Present --> Gate
    IngestSvc --> Gate
    App --> Model
    App --> Invariant
    App --> Ports
    A1 -.实现.-> P1
    A1 -.实现.-> P2
    A3 -.实现.-> P3
    A2 --> IngestSvc
    A1 --> DB[("textimonium.db")]
```

依赖方向：前端只依赖 HTTP 契约，不接触数据库；API 层只做协议转换，不写业务规则；应用层依赖领域层与端口，不直接依赖 SQLite；基础设施层实现端口并可依赖具体驱动；领域层不依赖任何外层。

---

## 5. 目录结构与模块边界

### 5.1 仓库目录

```text
textimonium/
├── apps/
│   ├── api/                         # 本机 FastAPI 接入层
│   │   ├── main.py                  # 应用装配与静态页面托管，<= 120 行
│   │   ├── schemas.py               # 请求与响应 Pydantic 模型，<= 200 行
│   │   ├── dependencies.py          # 端口实现装配，<= 80 行
│   │   └── routes/
│   │       ├── query.py             # 查询端点，<= 120 行
│   │       ├── passage.py           # 段落与上下文端点，<= 120 行
│   │       └── catalog.py           # 书目、缺口与维护端点，<= 120 行
│   └── web/                         # React 前端
│       └── src/
│           ├── api/                 # HTTP 客户端与类型化请求函数
│           ├── components/
│           │   ├── ui/              # shadcn/ui 源码组件
│           │   ├── evidence/        # 引文块、坐标条、校验标签
│           │   ├── collation/       # 原本/译本对勘双栏
│           │   └── states/          # 加载、错误、空状态、降级提示
│           ├── hooks/               # TanStack Query hooks
│           ├── store/               # Zustand UI 状态
│           ├── styles/              # 全局样式与设计令牌
│           ├── types/               # 与 API 契约对齐的 TypeScript 类型
│           ├── constants/           # 文案、枚举与断点常量
│           ├── utils/               # 纯函数工具
│           ├── App.tsx
│           └── main.tsx
├── core/                            # 纯 Python 引擎内核
│   ├── domain/
│   │   ├── urn.py                   # CTS URN 解析与生成，<= 180 行
│   │   ├── models.py                # 值对象与实体，<= 220 行
│   │   ├── license.py               # 授权判定规则，<= 120 行
│   │   └── errors.py                # 领域错误与错误码，<= 80 行
│   ├── ports/
│   │   ├── retriever.py             # 检索端口
│   │   ├── corpus.py                # 语料仓储端口
│   │   └── topics.py                # 主题索引端口
│   └── services/
│       ├── query_router.py          # 三路查询路由，<= 180 行
│       ├── verbatim.py              # 逐字校验闸门，<= 140 行
│       ├── presenter.py             # 并置、冲突标注与拒答编排，<= 200 行
│       ├── authorization.py         # 授权门控服务，<= 120 行
│       └── ingestion.py             # 导入编排，<= 220 行
├── adapters/
│   ├── sqlite/
│   │   ├── schema.sql               # 建表与索引
│   │   ├── connection.py            # 连接与事务管理
│   │   ├── corpus_repo.py           # 语料仓储实现
│   │   ├── retriever.py             # FTS5 与 LIKE 降级实现
│   │   └── migrations/              # 版本化 schema 迁移
│   ├── parsers/
│   │   ├── tei.py                   # TEI P5 解析
│   │   ├── plain.py                 # 纯文本与切段
│   │   └── zim.py                   # ZIM 条目读取（V0.2 启用）
│   └── topics/
│       └── file_index.py            # 主题坐标映射文件读取与审核过滤
├── corpora/
│   ├── LICENSES.csv                 # 逐本授权清单与来源凭证
│   ├── sample_book/                 # V0.1 单本原典与译本
│   └── topic_maps/                  # 主题坐标映射数据
├── docs/                            # PRD、架构、实施计划、ADR
├── scripts/
│   ├── ingest.py                    # 本机导入命令
│   └── benchmark.py                 # 本地查询基准脚本
├── tests/
│   ├── unit/                        # 内核纯函数单测
│   ├── integration/                 # SQLite 适配器与全链路测试
│   └── contract/                    # API 契约测试
├── pyproject.toml
├── package.json                     # 前端工作区配置或位于 apps/web
├── README.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── THIRD-PARTY-NOTICES.md            # 第三方依赖与语料许可索引
├── LICENSE                          # MIT，仅适用于代码
└── LICENSE-DOCS.md                  # CC BY 4.0，仅适用于文档文字
```

### 5.2 模块职责与禁止依赖

| 模块 | 职责 | 允许依赖 | 禁止依赖 |
|---|---|---|---|
| `core/domain` | 定义坐标、版本、证据、缺口、授权状态与不变量 | Python 标准库 | 任何外层模块、任何 I/O |
| `core/ports` | 定义检索、仓储、主题索引的最小方法签名 | `core/domain` | 具体数据库驱动 |
| `core/services` | 编排三路查询、逐字校验、并置与拒答、导入流程 | `core/domain`、`core/ports` | FastAPI、sqlite3、前端相关 |
| `adapters/sqlite` | 实现仓储与检索端口，管理事务、索引与迁移 | `core/ports`、`core/domain`、sqlite3 | API 路由、前端 |
| `adapters/parsers` | 把外部文本转成内核可消费的段落与坐标候选 | `core/domain` | 直接写数据库 |
| `apps/api` | HTTP 协议适配、参数校验、静态资源托管 | `core/services`、`adapters/*` 装配 | 业务判定逻辑 |
| `apps/web` | 交互呈现、状态展示、请求管理 | 本地 API 契约 | 直连 SQLite、业务规则判定 |

### 5.3 避免过度设计的三条判据

1. 只有当一个端口同时存在两个实现，或存在已在路线图中明确的第二个实现时，才允许建立抽象端口。V0.1 的检索端口有 SQLite 实现与未来 Tantivy 实现两个明确目标，故成立；主题索引端口有文件实现与未来数据库实现两个目标，故成立。
2. 不建通用工厂、注册表与依赖注入容器。装配集中在 `apps/api/dependencies.py` 一个文件内，用显式构造完成。
3. 不做通用实体基类与反射式序列化。领域对象使用 `@dataclass(frozen=True)` 表达不可变性，字段显式声明。

---

## 6. 领域模型

### 6.1 核心值对象与实体

| 名称 | 类型 | 关键字段 | 不变量 |
|---|---|---|---|
| `CtsUrn` | 值对象 | `namespace`、`textgroup`、`work`、`version`、`passage_nodes`、`subreference` | `version` 与 `passage_nodes` 同时存在时允许字符级子引用；仅到 `work` 层时禁止子引用 |
| `Work` | 实体 | `work_id`、`canonical_title`、`author`、`subject_axis`、`lcc_class` | 同一作品下可挂多个 Expression |
| `Expression` | 实体 | `expression_id`、`work_id`、`language`、`expression_type`、`translator`、`edition_note`、`license_status`、`license_evidence` | `expression_type` 取「原本/校勘本/译本/注疏」；`license_status` 必填 |
| `Passage` | 实体 | `passage_id`、`expression_id`、`logical_passage`、`body`、`char_start`、`char_end`、`checksum` | `body` 为原始字面，不做归一化；`char_start` 与 `char_end` 为该版本全文中的 Python 码点偏移 |
| `Alignment` | 实体 | `alignment_id`、`logical_passage`、`source_expression_id`、`target_expression_id`、`confidence`、`reviewed_by` | 仅连接同一 `logical_passage` 的两个版本；不允许跨坐标对齐 |
| `TopicCoordinate` | 实体 | `topic_id`、`canonical_topic`、`aliases`、`stance`、`urn`、`rationale`、`review_status` | `review_status` 为 `approved` 才参与检索；`stance` 取 `support`、`oppose`、`neutral`、`unspecified` |
| `EvidenceHit` | 值对象 | `urn`、`expression_id`、`expression_type`、`license_status`、`quote`、`char_start`、`char_end`、`verification`、`context_available` | `verification` 只能是 `VERBATIM_OK`；未通过校验的对象不得构造 |
| `GapRecord` | 实体 | `gap_id`、`raw_query`、`route`、`reason`、`created_at` | 只记录拒答事实，不含任何推断文本 |
| `IngestAudit` | 实体 | `audit_id`、`batch_id`、`step`、`input_hash`、`action`、`detail`、`created_at` | 清洗与坐标分配动作必须留痕 |

### 6.2 不变量的强制位置

| 不变量 | 强制位置 | 机制 |
|---|---|---|
| INV-1 逐字命中 | `core/services/verbatim.py` | `EvidenceHit` 构造函数要求传入 `VERBATIM_OK`，否则抛领域错误 |
| INV-2 原本与译本分列 | `core/domain/models.py` 与前端对勘组件 | `Expression.expression_type` 必填；展示层按类型分栏渲染 |
| INV-3 无据拒答 | `core/services/presenter.py` | 过滤后的命中数为 0 时构造 `RefusalResult` 并写缺口 |
| INV-4 授权门控 | `core/services/authorization.py` | 入库与展示两处均调用 `assert_allowed(status, action)` |
| INV-5 数据不出本机 | `apps/api/main.py` 与前端请求层 | 服务绑定写死 `127.0.0.1`；请求基址固定为相对路径 |

---

## 7. 统一引用坐标规范

### 7.1 坐标语法

采用 CTS URN 语法，并限定本项目命名空间：

```text
urn:cts:textimonium:{textgroup}.{work}.{version}:{book}.{chapter}.{passage}@{char_start}-{char_end}
```

示例：

```text
urn:cts:textimonium:plato.republic.grc-oct:1.2.3
urn:cts:textimonium:plato.republic.grc-oct:1.2.3@1240-1288
urn:cts:textimonium:plato.republic.chi-public:1.2.3@882-910
```

- `textgroup` 与 `work` 对应 IFLA LRM 中的作品层含义，二者共同标识「同一部作品」。
- `version` 对应表达层，区分原本、校勘本与各译本。原书的不同译本不构成彼此的别名。
- `book.chapter.passage` 是跨版本共享的逻辑坐标，类似 CTS 规范中的 canonical citation scheme。不同语言与不同译本沿用同一卷章段编号，具体对齐由 `Alignment` 表记录。
- `@char_start-char_end` 是版本特定的字符级子引用，只在含 `version` 的 URN 上合法，与 CTS URN 规范中「索引子串引用仅在版本层有效」的规定一致。

### 7.2 偏移与字符编码

偏移定义为该版本入库全文字符串按 Unicode 码点计数的起止位置，左闭右开。选择码点而非 UTF-8 字节，原因是前后端语言均以 Unicode 码点处理字符串，可避免多字节字符换算错误。导入时保存 `checksum` 与全文长度，段落偏移在导入阶段一次性计算并固化；正文一旦修改，必须整批重算偏移与索引。

### 7.3 逐字保真规则

入库正文保留原始字面，不做全角半角转换、不做 NFKC 归一化、不做简繁转换、不做标点统一。检索阶段可以在副本上做大小写折叠以便召回，但逐字校验阶段必须使用原始码点序列。这样可保证展示的引文与所登记版本的字面完全一致，也避免归一化改变古籍用字。

---

## 8. 数据模型与 SQLite Schema

### 8.1 表清单

| 表名 | 用途 | 预估行数（V0.1） |
|---|---|---|
| `works` | 作品层书目信息 | 1 至 3 |
| `expressions` | 版本层信息、语言、译者与授权 | 2 至 5 |
| `passages` | 逐段正文、逻辑坐标与字符偏移 | 2,000 至 10,000 |
| `alignments` | 同逻辑坐标下原本与译本的对齐关系 | 2,000 至 10,000 |
| `topic_coordinates` | 主题到坐标的显式映射 | 50 至 300 |
| `topic_aliases` | 主题别名与规范化问法 | 100 至 600 |
| `gap_records` | 拒答缺口留痕 | 按使用增长 |
| `ingest_audits` | 导入与清洗审计 | 按批次增长 |
| `schema_meta` | schema 版本号（当前 2，迁移脚本见 `adapters/sqlite/migrations/`） | 1 至 N |
| `passages_fts` | FTS5 trigram 外部内容索引 | 与 `passages` 同步 |

### 8.2 关键 DDL

```sql
CREATE TABLE works (
    work_id        TEXT PRIMARY KEY,
    canonical_title TEXT NOT NULL,
    author         TEXT NOT NULL,
    lcc_class      TEXT,
    created_at     TEXT NOT NULL
);

CREATE TABLE expressions (
    expression_id   TEXT PRIMARY KEY,
    work_id         TEXT NOT NULL REFERENCES works(work_id),
    language        TEXT NOT NULL,
    expression_type TEXT NOT NULL CHECK (expression_type IN ('original','critical','translation','commentary')),
    translator      TEXT,
    edition_note    TEXT NOT NULL,
    license_status  TEXT NOT NULL CHECK (license_status IN ('public_domain','open_license','restricted','owned_unverified')),
    license_evidence TEXT NOT NULL,
    source_url      TEXT,
    full_text       TEXT,
    full_text_len   INTEGER,
    full_text_sha256 TEXT,
    created_at      TEXT NOT NULL
);

CREATE TABLE passages (
    passage_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    expression_id   TEXT NOT NULL REFERENCES expressions(expression_id),
    logical_passage TEXT NOT NULL,
    body            TEXT NOT NULL,
    char_start      INTEGER NOT NULL,
    char_end        INTEGER NOT NULL,
    CHECK (char_end > char_start)
);
CREATE INDEX idx_passages_exp_logical ON passages(expression_id, logical_passage);

CREATE TABLE alignments (
    alignment_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    logical_passage     TEXT NOT NULL,
    source_expression_id TEXT NOT NULL REFERENCES expressions(expression_id),
    target_expression_id TEXT NOT NULL REFERENCES expressions(expression_id),
    confidence          REAL NOT NULL DEFAULT 1.0,
    reviewed_by         TEXT,
    UNIQUE (logical_passage, source_expression_id, target_expression_id)
);

CREATE TABLE topic_coordinates (
    topic_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_topic TEXT NOT NULL,
    stance         TEXT NOT NULL CHECK (stance IN ('support','oppose','neutral','unspecified')),
    urn            TEXT NOT NULL,
    rationale      TEXT NOT NULL,
    review_status  TEXT NOT NULL CHECK (review_status IN ('draft','approved','rejected')),
    created_at     TEXT NOT NULL
);
CREATE INDEX idx_topic_approved ON topic_coordinates(review_status, canonical_topic);

CREATE TABLE topic_aliases (
    alias_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id       INTEGER NOT NULL REFERENCES topic_coordinates(topic_id),
    alias_text     TEXT NOT NULL,
    alias_type     TEXT NOT NULL CHECK (alias_type IN ('exact','keyword','question')),
    UNIQUE (topic_id, alias_text)
);
CREATE INDEX idx_alias_text ON topic_aliases(alias_text);

CREATE TABLE gap_records (
    gap_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    raw_query   TEXT NOT NULL,
    route       TEXT NOT NULL,
    reason      TEXT NOT NULL,
    created_at  TEXT NOT NULL
);

CREATE TABLE ingest_audits (
    audit_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id   TEXT NOT NULL,
    step       TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    action     TEXT NOT NULL,
    detail     TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE schema_meta (
    version    INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE passages_fts USING fts5(
    body,
    content='passages',
    content_rowid='passage_id',
    tokenize='trigram'
);

CREATE TRIGGER passages_ai AFTER INSERT ON passages BEGIN
    INSERT INTO passages_fts(rowid, body) VALUES (new.passage_id, new.body);
END;
CREATE TRIGGER passages_ad AFTER DELETE ON passages BEGIN
    INSERT INTO passages_fts(passages_fts, rowid, body) VALUES ('delete', old.passage_id, old.body);
END;
CREATE TRIGGER passages_au AFTER UPDATE ON passages BEGIN
    INSERT INTO passages_fts(passages_fts, rowid, body) VALUES ('delete', old.passage_id, old.body);
    INSERT INTO passages_fts(rowid, body) VALUES (new.passage_id, new.body);
END;
```

### 8.3 检索降级契约

`adapters/sqlite/retriever.py` 暴露单一方法 `search_fragment(query, expression_ids, limit)`，内部按字符数路由：长度不少于 3 时执行 FTS5 `MATCH`，查询串以双引号包裹并转义内部双引号；长度 1 至 2 时执行 `LIKE '%...%' ESCAPE '\'`，转义 `%`、`_` 与 `\`，并在结果对象上设置 `degraded=True`。两条路径返回的都只是候选段落，必须经 `core/services/verbatim.py` 校验后才能成为证据。

---

## 9. 核心链路设计

### 9.1 三路查询路由

| 路径 | 判定条件 | 数据来源 | 输出分组 |
|---|---|---|---|
| `concept` | 查询命中 `topic_aliases` 中 `review_status=approved` 的别名 | `topic_coordinates` 与 `passages` | 概念相关原文 |
| `fragment` | 未命中主题别名，或显式满足短词条件 | FTS5 / LIKE 候选 + 逐字校验 | 字面命中原文 |
| `stance` | 查询命中带 `stance` 值的主题标签 | 按 `support` 与 `oppose` 分组的坐标 | 支持与冲突两组 |

三路可以并行执行，但展示层按路径分组，不合并为单一列表。三路均无通过校验的证据时进入拒答编排。

### 9.2 查询全链路时序

```mermaid
sequenceDiagram
    participant U as 读者
    participant W as 网页前端
    participant A as FastAPI
    participant R as 查询路由
    participant T as 主题索引端口
    participant S as 检索端口
    participant V as 逐字校验闸门
    participant G as 授权门控
    participant P as 并置与拒答编排
    participant D as SQLite

    U->>W: 输入查询
    W->>A: POST /api/query
    A->>R: QueryRequest
    R->>T: 查找已审核主题别名
    T->>D: 读 topic_aliases / topic_coordinates
    R->>S: 提交字面片段候选检索
    S->>D: FTS5 MATCH 或 LIKE 降级
    D-->>S: 候选段落
    S-->>R: 候选列表（含 degraded 标记）
    R->>V: 候选 + 目标引文
    V->>V: 精确子串比对并计算码点偏移
    V-->>R: VERBATIM_OK 或 NOT_FOUND
    R->>G: 通过校验的证据 + 展示动作
    G->>D: 读 expressions.license_status
    G-->>R: 允许展示 / 仅坐标与短摘录 / 拒绝
    R->>P: 合法证据集合
    alt 证据非空
        P-->>A: QueryResult（按路径分组、双栏并置）
    else 证据为空
        P->>D: 写入 gap_records
        P-->>A: RefusalResult（库中无原文可引）
    end
    A-->>W: JSON 响应
    W-->>U: 证据视图或空状态
```

### 9.3 逐字校验算法

输入：候选段落正文 `body`、待展示引文 `quote`、版本全文偏移 `char_start`。

步骤：

1. 若 `quote` 为空或长度超过 `body` 长度，直接返回 `NOT_FOUND`。
2. 在 `body` 中执行精确子串查找 `pos = body.find(quote)`。使用 Python 原生字符串查找，基于 Unicode 码点，不做任何归一化。
3. 若 `pos == -1`，返回 `NOT_FOUND`，该候选被丢弃。
4. 计算绝对偏移 `abs_start = char_start + pos`、`abs_end = abs_start + len(quote)`。
5. 返回 `Verdict(status=VERBATIM_OK, abs_start, abs_end)`。

该实现为确定性纯函数，无任何外部依赖，可通过单元测试穷举边界：空串、标点、全角半角混用、简繁差异、跨段落引文、特殊字符。跨段落引文不允许直接命中单段，须在导入阶段按合法段落边界拆分后逐段校验。

### 9.4 授权门控规则

`core/services/authorization.py` 提供 `assert_allowed(license_status, action)`，其中 `action` 取 `ingest`、`display_full`、`display_excerpt`、`display_coordinate`。

| 授权状态 | ingest | display_full | display_excerpt | display_coordinate |
|---|---|---|---|---|
| `public_domain` | 允许 | 允许 | 允许 | 允许 |
| `open_license` | 允许 | 允许 | 允许 | 允许 |
| `restricted` | 禁止 | 禁止 | 允许 | 允许 |
| `owned_unverified` | 禁止 | 禁止 | 禁止 | 禁止 |

展示层对每个 `EvidenceHit` 调用一次门控。若判定为 `display_excerpt`，`presenter.py` 只输出坐标与不超过维护者设定长度的短摘录，并附加「该版本受版权限制，仅提供坐标」说明。门控不因查询频率、用户身份或本地运行环境而放宽。

### 9.5 语料导入管线

导入分六步，每步写入 `ingest_audits`：

1. **来源登记与授权核验**：读取 `corpora/LICENSES.csv` 对应行，检查 `license_status` 与凭证字段；缺失或 `owned_unverified` 直接终止批次。
2. **解析**：按文件类型调用 `adapters/parsers` 中的 TEI 或纯文本解析器，产出带原始字面的段落候选与建议逻辑坐标。
3. **清洗与留痕**：仅去除解析引入的标记与多余空白，不对原典用字做替换；所有改动写入审计表。
4. **切段与坐标分配**：按作品既定的卷章段方案分配 `logical_passage`，计算相对与绝对码点偏移，校验同一版本内坐标唯一。
5. **版本对齐**：按 `logical_passage` 建立原本与译本的 `Alignment` 记录，无法对齐的段落保持独立，不跨坐标借用。
6. **入库与建索引**：在单一事务内写入关系表并通过触发器同步 FTS5；以 `input_hash` 实现幂等，重复导入同一批次时校验哈希后跳过或替换，不产生重复行。

任一步骤异常时整批回滚，命令行输出失败步骤与错误行号。

---

## 10. 接口契约

### 10.1 端点清单

| 方法 | 路径 | 用途 | 权限 |
|---|---|---|---|
| GET | `/api/health` | 本机服务与数据库状态 | 本机 |
| POST | `/api/query` | 提交查询，返回按路径分组的证据或拒答 | 本机 |
| GET | `/api/passages/{urn}` | 按 URN 取单段原文与元数据 | 本机 |
| GET | `/api/context/{urn}` | 取当前段落与前后上下文及高亮偏移 | 本机 |
| GET | `/api/catalog` | 列出已入库作品、版本与授权状态 | 本机 |
| GET | `/api/gaps` | 查看拒答缺口聚合列表 | 机维护者 |
| POST | `/api/admin/ingest` | 触发指定批次导入 | 本机维护者 |

V0.1 不设置登录与 token，安全性依赖回环地址绑定。若未来需要局域网访问，须先补齐认证与 CSRF 防护，不得直接放开监听地址。

### 10.2 `POST /api/query` 请求与响应示例

请求：

```json
{
  "query": "正义是什么",
  "include_routes": ["concept", "fragment", "stance"],
  "limit_per_route": 10
}
```

成功响应：

```json
{
  "status": "ok",
  "degraded": false,
  "groups": [
    {
      "route": "concept",
      "hits": [
        {
          "urn": "urn:cts:textimonium:plato.republic.grc-oct:1.2.3@1240-1288",
          "logical_passage": "1.2.3",
          "work_title": "理想国",
          "expression_type": "original",
          "language": "grc",
          "license_status": "public_domain",
          "quote": "……逐字原文……",
          "char_start": 1240,
          "char_end": 1288,
          "verification": "VERBATIM_OK",
          "counterparts": [
            {
              "urn": "urn:cts:textimonium:plato.republic.chi-public:1.2.3@882-910",
              "expression_type": "translation",
              "translator": "……",
              "license_status": "public_domain",
              "quote": "……逐字译文……",
              "char_start": 882,
              "char_end": 910,
              "verification": "VERBATIM_OK"
            }
          ]
        }
      ]
    }
  ],
  "conflict_note": null
}
```

拒答响应：

```json
{
  "status": "refusal",
  "reason": "NO_VERBATIM_EVIDENCE",
  "message": "库中无原文可引",
  "gap_recorded": true
}
```

降级响应在 `status=ok` 的基础上置 `degraded=true`，前端显示固定提示文案。

### 10.3 错误码

| 错误码 | 含义 | 前端处理 |
|---|---|---|
| E-001 | 空查询或参数格式错误 | 输入校验提示，不写缺口 |
| E-002 | URN 语法错误 | 显示坐标格式错误 |
| E-003 | 授权不足 | 显示版权限定文案，仅坐标 |
| E-004 | 降级扫描超时 | 显示重试按钮 |
| E-005 | 坐标指向段落不存在 | 显示数据一致性错误并记录日志 |
| E-006 | 数据库不可用 | 显示服务错误与重试按钮 |
| E-007 | 导入授权记录缺失 | 命令行输出失败批次与原因 |
| E-008 | 导入坐标冲突 | 整批回滚并输出冲突行号 |

---

## 11. 前端架构

### 11.1 状态归属

| 状态类型 | 管理工具 | 具体内容 |
|---|---|---|
| 服务端状态 | TanStack Query | 查询结果、上下文、书目列表、缺口列表；含缓存、重试与加载错误态 |
| UI 状态 | Zustand | 选中版本、双栏宽度比例、展开的证据条目、路径筛选 |
| 局部状态 | React `useState` | 输入框文本、焦点与临时展开 |

前端不保存业务规则。授权判定、逐字校验与拒答完全由服务端内核决定，前端只按 `status`、`license_status` 与 `verification` 字段选择渲染分支。

### 11.2 组件树

```text
App
├── AppHeader                      # 标识、本地离线状态
├── QueryPanel                     # 输入与提交、防抖与校验提示
├── QueryResultArea
│   ├── CoordinateBar              # 共用逻辑坐标与命中概览
│   ├── RouteGroup                 # 按 concept / fragment / stance 分组
│   │   └── EvidenceCard           # 引文块、版本标签、校验标签、跳转
│   └── CollationPanel             # CSS Grid 双栏，窄屏堆叠
│       ├── OriginalPane           # 原本/校勘本，衬线体
│       └── TranslationPane        # 译本，衬线体，显式「译文」标签
└── StateLayer
    ├── LoadingSkeleton
    ├── RefusalEmpty               # 库中无原文可引
    ├── DegradedNotice             # 短词降级提示
    └── ErrorRetry
```

### 11.3 设计令牌

| 令牌 | 用途 | 约定 |
|---|---|---|
| `--surface` / `--surface-muted` | 页面与区块背景 | 中性色，颜色值集中在 `styles/tokens.css` |
| `--accent` | 主交互色 | 单一强调色，不随版本类型变化 |
| `--original` / `--translation` / `--conflict` | 原本、译本、冲突语义色 | 必须与文字标签同时使用 |
| `--font-ui` | 界面文字 | 系统无衬线字体栈 |
| `--font-quote` | 原典引文 | 衬线字体栈 |
| `--font-code` | URN 与偏移 | 等宽字体栈 |
| `--radius` | 圆角 | 统一 8px 卡片、6px 控件 |
| `--space-*` | 间距 | 4 / 8 / 12 / 16 / 24 / 32px 刻度 |

### 11.4 渲染安全契约

引文与正文一律作为 React 文本节点渲染。命中高亮通过把字符串切为「普通片段」与「命中片段」数组、分别输出文本节点实现。代码中禁止出现 `dangerouslySetInnerHTML`、字符串拼接 HTML 与 `eval`。该约束由代码审查清单与自动化静态检查共同保证。

---

## 12. 架构决策记录（ADR）

### ADR-001 采用 SQLite 单文件作为唯一数据库

- 背景：需要本地零服务、可随仓库或 Release 分发、支持全文检索与关系元数据。
- 决策：SQLite 单文件，启用 FTS5 trigram 与外部内容表。
- 后果：备份与迁移简化为一个文件；单机写入并发与超大规模分析能力受限。
- 备选：PostgreSQL 需要独立服务；Elasticsearch 与 Tantivy 在 V0.1 增加部署与分词复杂度。
- 撤销条件：单库超过 2000 万汉字且实测延迟持续超出目标，届时通过检索端口替换为 Tantivy，关系元数据仍留 SQLite。

### ADR-002 V0.1 采用显式主题坐标索引而非向量检索

- 背景：概念问题与原文之间缺少字面重叠，纯子串检索会直接 0 命中。
- 决策：建立人工标引并审核的「主题或问题到坐标」映射数据；不引入向量与模型。
- 后果：全链路可审计、零模型依赖、拒答诚实；早期覆盖率受人工标引规模限制。
- 备选：本地模型路由（方案 C）覆盖更强，但引入不可解释路由与依赖膨胀，且会诱发「加一句话解释」的定位漂移。
- 撤销条件：V0.2 真实使用数据证明人工标引无法支撑增长，且已建立可解释的路由审计机制时，以 V0.3 可选插件方式引入。V0.2 已建立受控词表与全自动候选派生（仅检索候选词），V0.3 已按该条件以 `apps/router/` 可选插件实现「问题→坐标」路由，默认关闭且只输出经逐字闸门校验的 URN。

### ADR-003 逐字校验独立于检索引擎

- 背景：trigram 索引只负责召回，不能保证字面精确；未来可能更换检索引擎。
- 决策：校验实现为 `core/services/verbatim.py` 的纯函数，位于呈现之前。
- 后果：替换检索器不影响证据纪律；多一层明确的计算开销，可忽略。
- 撤销条件：无。

### ADR-004 坐标采用 CTS URN 并遵循 IFLA LRM 分层思想

- 背景：原本与译本必须共享逻辑坐标但独立标识版本，且需长期稳定。
- 决策：采用 CTS URN 语法，逻辑卷章段跨版本共用，字符级子引用仅在版本层有效；书目模型按 LRM 的作品与表达分层简化实现。
- 后果：可直接对接 TEI P5 与 CapiTainS 生态；V0.1 不建完整 WEMI 四层关系表，避免过度设计。
- 撤销条件：需要完整书目交换时才补齐 Manifestation 与 Item 表。

### ADR-005 内核为纯 Python 库

- 背景：同一套证据逻辑需在本机服务、命令行导入与单元测试中运行。
- 决策：`core/` 不依赖 Web 框架与数据库驱动，通过端口接收实现。
- 后果：可测试性高、复用路径多；端口层带来少量样板代码。
- 撤销条件：无。

### ADR-006 前端按需裁剪依赖

- 背景：推荐技术栈包含视觉特效合集、动效库、拖拽库与图表库。
- 决策：V0.1 仅保留 React、TypeScript、Vite、Tailwind、shadcn/ui（Radix 源码）、Lucide、TanStack Query、Zustand；其余暂缓。v0.1.0 将对勘双栏改用 CSS Grid 并移除 `react-resizable-panels`，避免固定高度容器裁切长译本。
- 后果：依赖少、构建快、视觉克制；未来做书架拖拽或统计时需再引入。
- 撤销条件：出现明确的对应功能需求且无法用现有能力实现。

### ADR-007 代码与语料许可分离

- 背景：代码拟以 MIT 开源，语料的版权状态逐本不同。
- 决策：仓库根 `LICENSE`（MIT）仅覆盖代码，`LICENSE-DOCS.md`（CC BY 4.0）仅覆盖文档文字，两者互不覆盖；`corpora/LICENSES.csv` 逐本记录授权、辖区、凭证与来源；第三方组件与语料保留原有许可，集中登记于 `THIRD-PARTY-NOTICES.md` 与 `corpora/NOTICE.md`；原书公版不推导译本公版。
- 后果：开源合规边界清晰；维护者须持续核查授权记录，并在依赖变更时同步许可索引。
- 撤销条件：无。

### ADR-008 不做账号、云同步与公网部署

- 背景：产品定位为个人本机证据引擎，数据高度敏感且无多人协作需求。
- 决策：服务绑定 127.0.0.1，不建用户表与鉴权体系。
- 后果：攻击面与维护成本大幅降低；无法多设备同步。
- 撤销条件：出现明确的多用户或跨设备需求，并补齐认证、CSRF 与隐私评估之后。

---

## 13. 非功能设计

### 13.1 性能预算

| 场景 | 目标 | 优化手段 |
|---|---|---|
| 3 字以上片段查询 | P95 小于 300ms；实测 P95 4.21 ms（Python 3.11.1 / SQLite 3.45.1，1133 段） | FTS5 外部内容表、只查必要列、结果上限 |
| 1 至 2 字降级查询 | 小于 2s；实测 P50 2.44 ms、最大 2.94 ms（同环境） | 限定单版本范围、结果上限、超时返回 E-004 |
| 首次建库导入 | 不设硬目标，记录耗时 | 单事务批量写入，避免逐段提交 |
| 前端交互响应 | 输入防抖 200ms | React 状态局部化、查询结果缓存 |

### 13.2 隐私与安全

服务仅绑定回环地址；前端请求使用相对路径，不出现任何外部域名；不采集遥测、不写使用统计到外部；不留 cookie；敏感信息不进入 localStorage。引文渲染禁止 HTML 拼接，所有外来文本按纯文本处理。数据库文件默认位于本机项目目录，由使用者自行决定备份位置。

### 13.3 可测试性

领域层与校验闸门全部为纯函数，可无 I/O 单测；SQLite 适配器用临时数据库做集成测试；API 层做契约测试；前端对防 XSS 渲染与四种状态做组件测试。关键回归测试清单：URN 解析与非法子引用、逐字偏移准确性、近似句拦截、四种授权状态矩阵、短词降级与转义、拒答写缺口、导入幂等。

### 13.4 可观测性与备份

保留最小本地日志：导入批次摘要、错误码、缺口计数。不引入日志采集服务。备份单位为 `textimonium.db` 与 `corpora/topic_maps/` 两个路径，版本迁移通过 `schema_meta` 与 `adapters/sqlite/migrations/` 管理。

---

## 14. 演进路径与扩展点

| 阶段 | 新增内容 | 对内核的影响 |
|---|---|---|
| V0.2 | 方案 B 受控词表与章节结构扩展、多书库、缺口回看、一键启动 | 新增词表端口实现与主题数据，内核主链路不变（0.2.0 已实现 `core/ports/vocabulary.py`、`core/services/vocabulary.py`、`adapters/vocabularies/file_vocabulary.py`、`core/services/vocab_auto.py`、`scripts/auto_vocab.py` 与 `bootstrap.sh`；章节结构扩展由 `core/services/chapter.py` 按父章节限定上下文边界，不改动逐字校验与授权）；全自动派生只生成检索候选词，不新增主题坐标、不判定立场、不放宽授权 |
| V0.3 | 方案 C 本地模型仅做问题到坐标路由，作为可开关插件 | 新增一个可删除的路由适配器（`apps/router/`），输出仍过 `core/services/passage.py` 逐字校验与并置；内核仅增加 `RoutePlan.extra_hits` 数据字段，不含可选能力条件分支（A-8） |
| V1.0 | LCC 或中图法学科轴、TEI P5 完整导入导出、ZIM 适配器、社区映射数据贡献流程 | 新增适配器与数据校验工具，领域模型保持稳定 |

明确不提前实现：通用插件系统、分布式检索、自动摘要、多用户权限、在线书库市场。

---

## 15. 认知成本与反模式清单

### 15.1 新工程师理解路径

按以下顺序阅读，可在 30 分钟内掌握主链路：`01-PRD.md` 第 1 与第 4 节（约 5 分钟）→ `core/domain/urn.py` 与 `models.py`（约 5 分钟）→ `core/services/verbatim.py` 与 `query_router.py`（约 8 分钟）→ `adapters/sqlite/schema.sql`（约 5 分钟）→ `apps/api/routes/query.py`（约 4 分钟）→ 前端 `EvidenceCard.tsx` 与 `CollationPanel.tsx`（约 3 分钟）。

### 15.2 易被误读的设计

1. 「检索」与「逐字校验」分离看起来重复，实际前者只做召回，后者决定引文资格，不得合并或删除后者。
2. `expressions.full_text` 与 `passages.body` 同时存在不是冗余：前者提供全文码点基准与授权登记载体，后者提供可引用的段落与偏移。
3. `topic_coordinates` 中的 `stance` 由人工标引填写，程序不做立场推断，避免把主观判断藏进算法。
4. FTS5 `tokenize='trigram'` 与 `LIKE` 降级并存是有意设计，前者处理 3 字以上，后者处理 1 至 2 字中文。

### 15.3 反模式与禁止事项

| 反模式 | 后果 | 禁止做法 |
|---|---|---|
| 超级单文件 | 阅读与审查成本高 | 单文件超过 300 行必须拆分 |
| 在 SQL 里做展示判定 | 绕过授权门控与逐字校验 | 展示判定只放在 `core/services` |
| 为单次使用建抽象层 | 抽象成本大于收益 | 遵循 A-5 三条判据 |
| 用模型改写问题后直接检索 | 引文与用户问题脱钩 | V0.1 不做问题改写 |
| 把译本句标为原文 | 破坏 INV-2 | 版本类型字段强制区分 |
| 归一化后再校验引文 | 字面漂移，破坏 INV-1 | 校验使用原始码点 |
| 前端拼接 HTML 高亮 | XSS 且破坏逐字保真 | 使用 React 文本节点切分 |

---

## 16. 待核事项

1. V0.1 选书与译本已锁定为《論語》与《道德經》各含原本与 Legge 英译，共 4 个版本，授权凭证与辖区判定见 `corpora/LICENSES.csv`。
2. 字符偏移以 Python 码点为准；若后续接入以 UTF-16 或 UTF-8 字节计位的外部工具，需在适配器边界显式换算并加测试。
3. FTS5 trigram 索引体积与实际查询延迟须在真实语料上实测后填入性能预算栏。
