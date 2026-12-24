# 第三方组件与素材声明

本仓库由三部分内容构成，各自适用不同许可：

| 内容 | 适用范围 | 许可 |
| --- | --- | --- |
| 软件源代码 | `core/`、`adapters/`、`apps/api/`、`apps/mcp/`、`apps/web/src/`、`scripts/`、`tests/` | MIT，见 [`LICENSE`](LICENSE) |
| 文档与说明文字 | `docs/`、根目录 Markdown、`corpora/NOTICE.md` | CC BY 4.0，见 [`LICENSE-DOCS.md`](LICENSE-DOCS.md) |
| 第三方组件与第三方语料 | 依赖包、`corpora/` 下的原典文本 | **保留各自原有许可与版权**，见下文 |

本文件是上述第三部分的集中索引。原则只有一条：**第三方内容不因收录进本仓库而被重新许可**。
本项目的 MIT 或 CC BY 4.0 许可不覆盖任何第三方组件与第三方语料，也不改变其许可条件、
署名要求与再分发限制。若本文件与第三方原件许可文本存在出入，以第三方原件许可文本为准。

## 1. Python 依赖（`requirements.lock` 锁定版本）

运行 `pip install -r requirements.lock` 后，各包自带的 `LICENSE` 文件为权威文本；本表仅作索引与核对清单。
其中 `certifi`（MPL-2.0）、`opencc-python-reimplemented`（Apache-2.0）、`opentelemetry-api`（Apache-2.0）、
`packaging`（Apache-2.0 或 BSD-2-Clause，双许可）、`typing_extensions`（PSF-2.0）的许可与 MIT 不同，
分发时须随附其许可文本与版权声明。

`apps/mcp/` 的 stdio 运行时仅使用 Python 标准库与上述已有依赖，不引入新的第三方包。
官方 MCP SDK（`mcp` 2.4.1，MIT）仅作为可选互操作测试端在开发机安装，不进入运行时依赖与分发包，
其传递依赖许可由上游各自声明。

| 组件 | 版本 | 许可（SPDX 或上游声明） | 许可与来源 |
| --- | --- | --- | --- |
| `annotated-doc` | 0.0.7 | MIT | [PyPI](https://pypi.org/project/annotated-doc/0.0.7/) |
| `annotated-types` | 0.8.0 | MIT | [PyPI](https://pypi.org/project/annotated-types/0.8.0/) |
| `anyio` | 4.16.0 | MIT | [PyPI](https://pypi.org/project/anyio/4.16.0/) |
| `certifi` | 2026.11.20 | MPL-2.0 | [PyPI](https://pypi.org/project/certifi/2026.11.20/) |
| `click` | 8.5.1 | BSD-3-Clause | [PyPI](https://pypi.org/project/click/8.5.1/) |
| `fastapi` | 0.168.4 | MIT | [PyPI](https://pypi.org/project/fastapi/0.168.4/) |
| `h11` | 0.16.0 | MIT | [PyPI](https://pypi.org/project/h11/0.16.0/) |
| `httpcore` | 1.0.9 | BSD-3-Clause | [PyPI](https://pypi.org/project/httpcore/1.0.9/) |
| `httpx` | 0.29.0 | BSD-3-Clause | [PyPI](https://pypi.org/project/httpx/0.29.0/) |
| `idna` | 3.22 | BSD-3-Clause | [PyPI](https://pypi.org/project/idna/3.22/) |
| `iniconfig` | 2.3.1 | MIT | [PyPI](https://pypi.org/project/iniconfig/2.3.1/) |
| `opencc-python-reimplemented` | 0.1.7 | Apache-2.0 | [PyPI](https://pypi.org/project/opencc-python-reimplemented/0.1.7/) |
| `opentelemetry-api` | 1.46.2 | Apache-2.0 | [PyPI](https://pypi.org/project/opentelemetry-api/1.46.2/) |
| `packaging` | 26.4 | Apache-2.0 OR BSD-2-Clause | [PyPI](https://pypi.org/project/packaging/26.4/) |
| `pluggy` | 1.7.0 | MIT | [PyPI](https://pypi.org/project/pluggy/1.7.0/) |
| `pydantic` | 2.14.4 | MIT | [PyPI](https://pypi.org/project/pydantic/2.14.4/) |
| `pydantic_core` | 2.50.5 | MIT | [PyPI](https://pypi.org/project/pydantic_core/2.50.5/) |
| `Pygments` | 2.21.0 | BSD-2-Clause | [PyPI](https://pypi.org/project/Pygments/2.21.0/) |
| `pytest` | 9.2.0 | MIT | [PyPI](https://pypi.org/project/pytest/9.2.0/) |
| `starlette` | 1.11.2 | BSD-3-Clause | [PyPI](https://pypi.org/project/starlette/1.11.2/) |
| `typing-inspection` | 0.4.5 | MIT | [PyPI](https://pypi.org/project/typing-inspection/0.4.5/) |
| `typing_extensions` | 4.16.0 | PSF-2.0 | [PyPI](https://pypi.org/project/typing_extensions/4.16.0/) |
| `uvicorn` | 0.58.0 | BSD-3-Clause | [PyPI](https://pypi.org/project/uvicorn/0.58.0/) |

升级或新增依赖时，须同步核对许可并更新本表与 `docs/04-VERSION-MATRIX.md`。
`CONTRIBUTING.md` 要求新增依赖前先回答许可义务问题，即为此处。

## 2. 前端依赖（`apps/web/package.json` / `package-lock.json`）

`typescript` 采用 Apache-2.0，`lucide-react` 采用 ISC，其余直接依赖为 MIT。
传递依赖由其自身 `package-lock.json` 记录，同样保留原有许可。

仓库内 `apps/web/dist/` 为免构建启动而纳入的预构建产物，其中打包了上述运行时依赖的编译结果。
对应的第三方许可全文随构建产物一并列出：见 [`apps/web/public/THIRD-PARTY-LICENSES.txt`](apps/web/public/THIRD-PARTY-LICENSES.txt)，
该文件在 `npm run build` 时自动复制到 `apps/web/dist/`。

| 组件 | 版本 | 许可（SPDX 或上游声明） | 许可与来源 |
| --- | --- | --- | --- |
| `@radix-ui/react-slot` | 1.5.4 | MIT | [npm](https://www.npmjs.com/package/@radix-ui/react-slot/v/1.5.4) |
| `@tanstack/react-query` | 5.108.9 | MIT | [npm](https://www.npmjs.com/package/@tanstack/react-query/v/5.108.9) |
| `lucide-react` | 1.95.0 | ISC | [npm](https://www.npmjs.com/package/lucide-react/v/1.95.0) |
| `react` | 19.3.1 | MIT | [npm](https://www.npmjs.com/package/react/v/19.3.1) |
| `react-dom` | 19.3.1 | MIT | [npm](https://www.npmjs.com/package/react-dom/v/19.3.1) |
| `react-resizable-panels` | 4.27.7 | MIT | [npm](https://www.npmjs.com/package/react-resizable-panels/v/4.27.7) |
| `zustand` | 5.1.1 | MIT | [npm](https://www.npmjs.com/package/zustand/v/5.1.1) |
| `@tailwindcss/vite` | 4.3.5 | MIT | [npm](https://www.npmjs.com/package/@tailwindcss/vite/v/4.3.5) |
| `@types/react` | 19.2.14 | MIT | [npm](https://www.npmjs.com/package/@types/react/v/19.2.14) |
| `@types/react-dom` | 19.2.3 | MIT | [npm](https://www.npmjs.com/package/@types/react-dom/v/19.2.3) |
| `@vitejs/plugin-react` | 6.4.0 | MIT | [npm](https://www.npmjs.com/package/@vitejs/plugin-react/v/6.4.0) |
| `tailwindcss` | 4.3.5 | MIT | [npm](https://www.npmjs.com/package/tailwindcss/v/4.3.5) |
| `typescript` | 7.1.2 | Apache-2.0 | [npm](https://www.npmjs.com/package/typescript/v/7.1.2) |
| `vite` | 8.4.5 | MIT | [npm](https://www.npmjs.com/package/vite/v/8.4.5) |


## 3. 第三方语料文本（`corpora/`）

`corpora/` 下的原典与译本来自 Project Gutenberg，均为公版作品，且文件内保留了 Project Gutenberg
原有的头部声明与尾部许可文本，未作删改。Project Gutenberg License 与公版状态不因收录进本仓库而变更。

| 作品 | 版本与来源 | 权利状态 | 原有声明保留情况 |
| --- | --- | --- | --- |
| 《論語》中文原文 | Project Gutenberg eBook #23839（Produced by Wen Yen，2007-12-13 发布） | 公版（作者卒于公元前 479 年；Gutenberg 标注 Public Domain） | 保留完整头尾声明，含 Project Gutenberg License |
| The Analects of Confucius（James Legge 英译） | Project Gutenberg eBook #3330，The Chinese Classics Vol. I（1893；2002-07-01 发布） | 公版（译者 1815–1897；Gutenberg 标注 Public Domain） | 保留完整头尾声明，含 Project Gutenberg License |

逐本授权状态、辖区、凭证与核对时间登记于 [`corpora/LICENSES.csv`](corpora/LICENSES.csv)，
说明见 [`corpora/NOTICE.md`](corpora/NOTICE.md)。

## 4. 再分发注意

- 分发本仓库或基于本仓库的产物时，须同时保留 `LICENSE`、`LICENSE-DOCS.md`、本文件与 `corpora/LICENSES.csv`。
- 若移除 `corpora/` 中的第三方文本，其许可义务随之解除；反之，导入新的第三方文本须先完成授权核验并登记。
- 不得将本仓库的 MIT 或 CC BY 4.0 声明用于描述任何第三方组件或第三方语料。
