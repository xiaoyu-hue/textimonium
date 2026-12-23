# 文证 / Textimonium

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Docs: CC BY 4.0](https://img.shields.io/badge/Docs-CC%20BY%204.0-lightgrey.svg)](LICENSE-DOCS.md)

面向合法公版与开放许可原典的本地证据引擎。输入问题或原句，输出可逐字核对的原文片段、精确版本与章节坐标，并把同一坐标下的原本与译本并排呈现；库中查不到时直接拒答并记录缺口。不生成摘要，不替读者下结论。

名称由 *textus*（文本）与 *testimonium*（证言）合成，含义为「文本亲自作证」。

## 五条不变量

1. 任何显示为「原文」或「译文」的字符串，必须在其对应版本的入库正文中逐字命中。
2. 译句只能标记为「译文」，原本与译本分列对勘，不合并成一段。
3. 库中无逐字命中时输出「库中无原文可引」并写入缺口记录，不用相似段落冒充。
4. 仅公版与开放许可版本允许全文入库与整段展示；其余仅提供坐标与极短摘录。原书公版不推导出译本公版。
5. 所有计算在本机完成，服务只监听 127.0.0.1，前端无外部网络请求。

## 不做什么

不生成摘要或导读、不做语义向量检索、不做心理或医疗诊断、不评价他人、不做账号与云同步、不上传用户查询。V0.1 不承诺「全学科」，只验证单本原典与译本的完整证据链。

## 快速启动

需要 Python 3.11 及以上、SQLite 3.34.0 及以上。前端产物已包含在 `apps/web/dist/`，无需 Node 环境即可运行。为便于零基础使用者免构建启动，V0.1 将静态产物纳入仓库；后续版本可改为随 Release 分发。

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
python scripts/ingest.py
uvicorn apps.api.main:app --host 127.0.0.1 --port 8765
```

浏览器打开 http://127.0.0.1:8765 。

若需修改前端源码，在 `apps/web` 下执行 `npm install`、`npm run dev` 与 `npm run build`，构建产物输出到 `apps/web/dist/`，由本机服务直接托管。

## 真实示例

V0.1 内置《論語》中文原文（Project Gutenberg #23839，公版）与 James Legge 1893 年英译（Project Gutenberg #3330，公版）。两版共享 470 个卷章坐标，逐本授权依据见 `corpora/LICENSES.csv`。

| 提问 | 路径 | 预期输出 |
|---|---|---|
| 仁是什么 | 概念主题坐标 | 1.2、12.1、6.28 三处原文及英译对照 |
| 學而時習之 | 字面片段 | 1.1 逐字命中，显示上下文与英译 |
| 學 | 短词降级 | LIKE 降级命中，提示扫描较慢，仍逐字校验 |
| 人性可改变吗 | 观点对照 | 英译 17.2 与 17.3 并置，标注「说法冲突」 |
| 量子纠缠实验验证 | 拒答 | 「库中无原文可引」，写入缺口表 |

逐字校验按原文用字执行，不做简繁转换。输入简体「学而时习之」不会作为字面片段命中繁体原文，但可通过人工标引的概念别名定位到对应原句；展示的引文始终是原文逐字字面。

## 架构与目录

```text
core/domain/       # 坐标、模型、授权规则、错误码，纯标准库
core/ports/        # 仓储、检索、主题索引最小端口
core/services/     # 逐字校验闸门、查询路由、并置拒答、导入编排
adapters/sqlite/   # SQLite 实现、FTS5 trigram、schema 与触发器
adapters/parsers/  # 语料结构解析
adapters/topics/   # 主题坐标索引实现
apps/api/          # FastAPI 本机接口，仅监听 127.0.0.1
apps/web/          # React + TypeScript + Tailwind + shadcn/ui 源码组件
corpora/           # 合法语料、逐本授权清单、主题映射数据
docs/              # PRD、架构、实施计划、版本矩阵、基准、验收清单、ADR 索引
tests/             # 单元、集成、契约测试
```

完整设计见 `docs/01-PRD.md`、`docs/02-ARCHITECTURE.md`、`docs/03-IMPLEMENTATION-PLAN.md`、`docs/04-VERSION-MATRIX.md`。

## 验证

```bash
.venv/bin/python -m pytest -q
cd apps/web && npm run build
.venv/bin/python scripts/benchmark.py
```

当前状态：31 项测试全部通过；前端类型检查与生产构建通过；100 条查询基准 P95 为 2.38 ms。逐项验收见 `docs/QA-CHECKLIST.md`。

## 许可

本项目按内容类型分别授权，代码与文档不共用一份许可：

| 内容 | 许可 | 许可文件 |
| --- | --- | --- |
| `core/`、`adapters/`、`apps/api/`、`apps/web/src/`、`scripts/`、`tests/` 软件源代码 | MIT | [`LICENSE`](LICENSE) |
| `docs/`、README、CONTRIBUTING 等说明与设计文档 | CC BY 4.0 | [`LICENSE-DOCS.md`](LICENSE-DOCS.md) |
| `corpora/` 第三方语料 | 保留原有版权状态与 Project Gutenberg License | [`corpora/NOTICE.md`](corpora/NOTICE.md)、[`corpora/LICENSES.csv`](corpora/LICENSES.csv) |
| 第三方依赖与组件 | 保留各自原有许可，不因收录而重新许可 | [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) |

版权署名：`© 2026 xiaoyu-hue`。

- **代码（MIT）**：可商用、可修改、可闭源再分发，保留版权声明与许可文本即可。
- **文档（CC BY 4.0）**：可转载、翻译、改编，须署名、附许可链接并注明是否修改，不得附加额外法律限制。

引用本文档时建议的署名格式：

> 文证 / Textimonium，© 2026 xiaoyu-hue，CC BY 4.0，https://github.com/xiaoyu-hue/textimonium

`corpora/` 中的文本与代码许可分离，逐本授权、辖区与来源凭证记录在 `corpora/LICENSES.csv`。向仓库贡献语料前须先完成授权核验并登记，缺授权的文本不得入库。

## 贡献

提交格式 `type(scope): content`。新增书库须同时提供授权凭证、切段规则与主题映射数据；新增涉及坐标、逐字校验、授权门控或拒答的改动须附对应测试。详见 `CONTRIBUTING.md`。
