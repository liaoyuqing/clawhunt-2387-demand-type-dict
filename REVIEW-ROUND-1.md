# REVIEW-ROUND-1 · pid 2387 【S1-DD-020】需求类型标签字典

- 时间: 2026-12-09
- 复核人: 主会话（lead）
- 子代理: delivery-2387
- 复核对象: delivery/solutions/ClawForge/2387-v1.md（3110 字符）、仓库 https://github.com/liaoyuqing/clawhunt-2387-demand-type-dict（commit f35d7728deca6dedf874036315e198cae92c568d）

## 一、主会话独立取证（全部通过）

| 项 | 命令/方式 | 结果 |
| --- | --- | --- |
| 干净 clone | git clone --depth 1 到 work/2387/clean | OK，git ls-tree 20 个文件 |
| 渲染 | python scripts/render_dictionary.py | EXIT=0，7 类产物 |
| AC 校验 | python scripts/validate_dictionary.py | RESULT: PASS，错误 0，EXIT=0 |
| 单测 | python -m unittest discover -s tests -v | Ran 15 tests, OK，EXIT=0（含反向对照） |
| xlsx 回读 | python scripts/verify_xlsx.py | XLSX: OK，EXIT=0 |
| 卫生 | python scripts/hygiene_check.py | HYGIENE: PASS（0 风险项） |
| 密钥扫描 | git grep -i -E 'cph_|gho_|ghp_|Authorization: Bearer' | 0 命中 |
| 正文卫生 | delivery-lint.mjs --require-github-url | 0 风险项，3110 字符，含仓库 URL |
| 匿名可读 | node fetch（未登录） | repo / README / 字典 / 样例表 / 能力映射 / demand_types.json / xlsx 均 200 |
| 数据独立审计 | 自写脚本读 clean/data/*.json | 10 组、57 类型、57/57 有样例、50 个不同能力编码全部命中 72 编码快照、无缺失 |

AC 逐条：AC1 通过（10 组 ≥8、57 类 ≥40、每组 5–7 在 4–8 内）；AC2 通过（57/57 一句话虚构样例）；AC3 数据层面通过（引用编码全部存在）。

## 二、平台预检

- POST /solution/precheck：HTTP 200，would_pass=false，critic.score=2，blocked_by=["reproducibility"]
- 缺陷：AC3 依赖的 data/capability_ref.json 未在“提交物（正文）”中提供，评审仅凭正文无法核对 72 个编码 → 端到端不可复现；另“产物字节数可复现”的表述脆弱。

## 三、结论：**打回（问题 1–7）**

1. 正文增加“附录 A：S1-DD-019 能力编码清单（72 个）”，使 AC3 仅凭正文可核对。
2. 正文增加“附录 B：57 类 → capability_code 映射”（或 50 个被引用编码的对照）。
3. 删除/改写“产物字节数”可复现性表述，改为“本次实跑实测（见 docs/checks/measure.log），判据为 RESULT: PASS / XLSX: OK”。
4. 仓库补一键核对命令（如 validate_dictionary.py --dump-codes）并在正文复现步骤写明。
5. 正文/附录禁词自检（localhost、127.0.0.1、裸 IP、40 位 sha、TODO、占位、xxx），字符 < 10000。
6. 新脚本重新入队推送（repo-queue.mjs enqueue，不 --wait），更新 docs/checks 日志与 REVIEW.md。
7. 只跑 draft，不跑 precheck（额度由主会话统一消耗），改完交回。

- 复核轮次不消耗平台返修额度；未提交，平台无版本产生。
