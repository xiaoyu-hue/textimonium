# 语料授权声明

`corpora/` 目录存放第三方原典与译本，**不属于**本仓库代码的 MIT 许可，也**不属于**文档的 CC BY 4.0 许可。
这些文本保留其原有版权状态与许可条件，本仓库仅做收录、切段与主题标引，不改变其授权。

## 收录原则

1. 只收录公版（public domain）或明确开放许可的文本；仍在版权期的文本不全文入库，仅保留坐标与极短摘录。
2. 原书公版不推导出译本公版。原文与译本分别判定、分别登记。
3. 全文入库前须在 `LICENSES.csv` 登记授权状态、辖区、凭证、来源链接、核对时间与核对人。
4. 来源方要求的声明（如 Project Gutenberg 头尾声明）随文件保留，不删除、不改写。

## 当前收录

| 文件 | 作品 | 来源 | 权利状态 |
| --- | --- | --- | --- |
| `sample_book/analects_zh_original.txt` | 《論語》中文原文 | Project Gutenberg eBook #23839 | 公版 |
| `sample_book/analects_en_legge.txt` | The Analects of Confucius，James Legge 译 | Project Gutenberg eBook #3330 | 公版 |
| `tao/tao_zh_original.txt` | 《道德經》中文原文 | Project Gutenberg eBook #7337 | 公版 |
| `tao/tao_en_legge.txt` | The Tao Teh King，James Legge 译 | Project Gutenberg eBook #216 | 公版 |
| `mencius/mencius_zh_original.txt` | 《孟子》中文原文（仅原本，无英译对勘） | Project Gutenberg eBook #24178 | 公版（美国标注） |

五份文本均保留了 Project Gutenberg 的完整头部声明与尾部许可文本。《孟子》底本为 1975 年《孟子譯解》繁體排印本转录，原文属古籍公版；现代排印与标点在其他辖区的权利状态请自行核验。使用、再分发或引用其中文本时，
须遵守 Project Gutenberg License（<https://www.gutenberg.org/policy/license.html>）与所在辖区法律；
公版状态在美国已确认，其他辖区请自行核验。

逐本授权凭证见 [`LICENSES.csv`](LICENSES.csv)；依赖与组件的许可索引见根目录
[`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md)。

## 新增语料

新增前依次完成：确认公版或开放许可、记录来源与凭证、在 `LICENSES.csv` 追加一行、补充切段规则与主题映射、
运行时执行 `python scripts/ingest.py` 与测试。缺授权记录的文本默认拒绝入库（见 `core/domain/license.py`）。
