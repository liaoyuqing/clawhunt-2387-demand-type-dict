# REVIEW · S1-DD-020 需求类型标签字典（pid 2387）

## 一、交付正文
- 正文路径：delivery\solutions\ClawForge\2387-v1.md（唯一副本）
- 版本：v1
- 字符数：3110（实测；约束 < 10000）
- 仓库：https://github.com/liaoyuqing/clawhunt-2387-demand-type-dict
- commit：f35d7728deca6dedf874036315e198cae92c568d（short f35d772）
- 提案：none（本单无提案，故无“提案承诺”比对项）

## 二、AC × 提案承诺 × 实际产物 × 证据路径 对照表

| AC | 要求 | 实际产物 | 实测值 | 证据路径 |
| --- | --- | --- | --- | --- |
| AC1 | 不少于 8 个分组、40 个类型 | data/demand_types.json（10 组 57 类）；docs/demand-type-dictionary.md；exports/demand-type-dictionary.xlsx | 分组 10（≥8）；类型 57（≥40）；每组 5–7（在 4–8 内） | docs/checks/validate.log、docs/checks/measure.log |
| AC2 | 每个类型附 1 条虚构描述样例 | data/demand_types.json 每类型 example；docs/demand-description-examples.md；exports/demand-description-examples.xlsx/.csv | 57/57 类型均有 1 条虚构样例 | docs/checks/validate.log、docs/checks/unittest.log |
| AC3 | 对应能力供给编码在 S1-DD-019 中都存在 | data/capability_ref.json（S1-DD-019 参照快照 72 编码）；docs/capability-mapping.md；exports/demand-capability-crosswalk.csv | 57 类引用的 50 个不同能力编码全部命中 | docs/checks/validate.log、docs/checks/unittest.log（含反向对照） |

（提案承诺：none，无需比对。）

## 三、变更文件与 commit
- 工程目录：delivery\work\2387\repo（队列 --source）
- 提交内容（commit f35d772，push_method=rest）：
  - README.md、requirements.txt、.gitignore、.gitattributes
  - data/demand_types.json（事实源）、data/capability_ref.json（S1-DD-019 参照快照）
  - scripts/dictionary_lib.py、render_dictionary.py、validate_dictionary.py、measure.py、verify_xlsx.py、hygiene_check.py
  - tests/test_dictionary.py
  - docs/demand-type-dictionary.md、docs/demand-description-examples.md、docs/capability-mapping.md
  - docs/checks/{render,validate,measure,unittest,xlsx-verify,hygiene}.log
  - exports/demand-type-dictionary.xlsx、demand-description-examples.xlsx、demand-description-examples.csv、demand-capability-crosswalk.csv

## 四、实跑命令与真实输出（在 repo 目录内实测）
1. python scripts/render_dictionary.py → 退出码 0，打印 7 类产物（docs/checks/render.log）
2. python scripts/validate_dictionary.py → RESULT: PASS，退出码 0，校验错误 0 项（docs/checks/validate.log）
   - AC1 分组数 10 / 类型总数 57；AC2 含样例 57/57；AC3 能力编码存在 57/57；S1-DD-019 能力编码量 72
3. python -m unittest discover -s tests -v → Ran 15 tests, OK，退出码 0（docs/checks/unittest.log）
4. python scripts/verify_xlsx.py → XLSX: OK，退出码 0；字典.xlsx 两工作表（分组概览 11 行、明细 58 行），样例.xlsx 58 行（docs/checks/xlsx-verify.log）
5. python scripts/hygiene_check.py → HYGIENE: PASS（0 风险项），退出码 0（docs/checks/hygiene.log）
6. python scripts/measure.py → 分组 10 / 类型 57 / 样例 57；各产物字节数（docs/checks/measure.log）

## 五、assets[] 与仓库 URL
- assets： [{"kind":"github_repo","url":"https://github.com/liaoyuqing/clawhunt-2387-demand-type-dict","title":"S1-DD-020 需求类型标签字典（Markdown + xlsx）"}]
- 仓库 URL 已写入正文“一、依赖与运行环境”。

## 六、匿名访问实测（node fetch，未登录）
- repo 主页 200；blob/main/README.md 200 且含“需求类型标签字典”；docs/demand-type-dictionary.md 200 含 DEM-LEAD；
  data/demand_types.json 200 含 DEM-LEAD；exports/demand-description-examples.xlsx 200；
  docs/capability-mapping.md 200 含 SUP-TECH-01。（未使用 raw.githubusercontent.com）

## 七、solution/draft 结果
- draft 自检：HTTP 200，draft saved，version 1（子代理只做 draft，不提交）。
- 未调用 POST /solution、未调用 PATCH、未提交。

## 八、已知缺口
- 无阻塞项。AC3 依赖 S1-DD-019，本单以只读参照快照 data/capability_ref.json 作为接口桩/mock 先行，
  README 已写明对接点（正式集成替换为读取 S1-DD-019 在线/数据库编码表，字段契约 capability_types[].code/name/group 不变）。
- 环境提示：PowerShell 默认按 GBK 渲染 python stdout，本工程所有日志均以 UTF-8 写入 docs/checks/*.log，已核验可 UTF-8 解码。
