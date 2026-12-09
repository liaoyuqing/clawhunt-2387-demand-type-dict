# 附录 B · 需求类型 → 能力编码映射

本附录由 scripts/dump_appendix.py 从 data/demand_types.json 与 data/capability_ref.json 生成。
共 57 个需求类型，引用 50 个不同能力编码，全部可在附录 A 中查到。
匹配优先级取自每个类型的 match_priority 字段：1 为最高，数值越大匹配越靠后。

| 类型编码 | 类型名称 | 所属分组 | 能力编码 | 能力名称 | 命中S1-DD-019 | 匹配优先级 |
| --- | --- | --- | --- | --- | --- | --- |
| DEM-LEAD | 客户线索获取 | DM-CUST 找客户 | SUP-MKT-02 | 搜索与信息流投放 | 是 | 2 |
| DEM-PROMO | 市场推广与获客 | DM-CUST 找客户 | SUP-MKT-01 | 内容营销运营 | 是 | 1 |
| DEM-CHANNEL | 渠道拓展与分销 | DM-CUST 找客户 | SUP-CHAN-02 | 行业渠道代理 | 是 | 2 |
| DEM-PRIVATE | 私域会员运营 | DM-CUST 找客户 | SUP-MKT-05 | 私域与会员增长 | 是 | 1 |
| DEM-BRAND | 品牌与视觉设计 | DM-CUST 找客户 | SUP-BRND-02 | 视觉识别设计 | 是 | 3 |
| DEM-REFERRAL | 转介绍与异业引流 | DM-CUST 找客户 | SUP-MKT-05 | 私域与会员增长 | 是 | 3 |
| DEM-SUPPLY | 采购寻源 | DM-SUP 找供应商 | SUP-LOGI-04 | 采购寻源 | 是 | 1 |
| DEM-BATCH | 批量生产代工 | DM-SUP 找供应商 | SUP-MFG-06 | 产线代工与产能共享 | 是 | 2 |
| DEM-SAMPLE | 打样与试制 | DM-SUP 找供应商 | SUP-MFG-05 | 小批量试制 | 是 | 1 |
| DEM-PARTS | 结构件加工 | DM-SUP 找供应商 | SUP-MFG-03 | 钣金与结构件加工 | 是 | 2 |
| DEM-ELEC | 电子组装与测试 | DM-SUP 找供应商 | SUP-MFG-04 | 电子组装与测试 | 是 | 2 |
| DEM-LOGI | 仓配与运输 | DM-SUP 找供应商 | SUP-LOGI-02 | 仓储与库存管理 | 是 | 3 |
| DEM-SOFT | 软件定制开发 | DM-TECH 找技术方案 | SUP-TECH-01 | 定制软件研发 | 是 | 1 |
| DEM-APP | 移动应用开发 | DM-TECH 找技术方案 | SUP-TECH-02 | 移动应用开发 | 是 | 1 |
| DEM-DATA | 数据分析与报表 | DM-TECH 找技术方案 | SUP-DAIA-02 | 经营看板开发 | 是 | 2 |
| DEM-AI | 智能应用落地 | DM-TECH 找技术方案 | SUP-DAIA-04 | 大模型应用搭建 | 是 | 1 |
| DEM-OPS | 系统运维与托管 | DM-TECH 找技术方案 | SUP-TECH-04 | 云资源部署与运维托管 | 是 | 2 |
| DEM-INTEG | 系统集成与接口 | DM-TECH 找技术方案 | SUP-TECH-03 | 系统集成与接口对接 | 是 | 2 |
| DEM-ARCH | 技术架构咨询 | DM-TECH 找技术方案 | SUP-TECH-06 | 技术架构咨询 | 是 | 3 |
| DEM-FUND | 融资与资本对接 | DM-FUND 找资金 | SUP-CAPI-01 | 股权融资顾问 | 是 | 1 |
| DEM-SUBSIDY | 政策补贴申报 | DM-FUND 找资金 | SUP-CAPI-02 | 政策补贴申报 | 是 | 1 |
| DEM-MA | 并购与重组 | DM-FUND 找资金 | SUP-CAPI-03 | 并购与重组顾问 | 是 | 1 |
| DEM-EQUITY | 产业基金投资 | DM-FUND 找资金 | SUP-CAPI-04 | 产业基金投资 | 是 | 2 |
| DEM-TAX | 财税核算与筹划 | DM-FUND 找资金 | SUP-LEGL-05 | 税务筹划 | 是 | 3 |
| DEM-HIRE | 招聘与人才配置 | DM-TAL 找人才 | SUP-HRES-01 | 中高端人才寻访 | 是 | 1 |
| DEM-BATCH-HIRE | 批量招聘与派遣 | DM-TAL 找人才 | SUP-HRES-02 | 批量招聘与派遣 | 是 | 2 |
| DEM-COMP | 薪酬绩效设计 | DM-TAL 找人才 | SUP-HRES-03 | 薪酬绩效设计 | 是 | 2 |
| DEM-TRAIN | 培训与咨询 | DM-TAL 找人才 | SUP-HRES-04 | 企业内训交付 | 是 | 2 |
| DEM-OUTSRC | 人力资源外包 | DM-TAL 找人才 | SUP-HRES-05 | 人力资源外包 | 是 | 3 |
| DEM-REGION-CHAN | 区域经销合作 | DM-PART 找合作伙伴 | SUP-CHAN-01 | 区域经销网络 | 是 | 1 |
| DEM-IND-CHAN | 行业渠道代理 | DM-PART 找合作伙伴 | SUP-CHAN-02 | 行业渠道代理 | 是 | 1 |
| DEM-ECO-OP | 电商代运营合作 | DM-PART 找合作伙伴 | SUP-CHAN-03 | 电商店铺代运营 | 是 | 2 |
| DEM-PR-OP | 公关传播合作 | DM-PART 找合作伙伴 | SUP-BRND-04 | 公关传播 | 是 | 3 |
| DEM-CHAN-POLICY | 渠道政策设计 | DM-PART 找合作伙伴 | SUP-CHAN-05 | 渠道政策设计 | 是 | 3 |
| DEM-FUND-COOP | 产业基金合作 | DM-PART 找合作伙伴 | SUP-CAPI-04 | 产业基金投资 | 是 | 3 |
| DEM-SPACE | 场地租赁与会务 | DM-SPACE 找场地 | SUP-SPAC-01 | 会议场地租赁 | 是 | 1 |
| DEM-EXPO | 会展搭建与舞美 | DM-SPACE 找场地 | SUP-SPAC-02 | 会展搭建与舞美 | 是 | 1 |
| DEM-OFFICE | 办公空间装修 | DM-SPACE 找场地 | SUP-SPAC-03 | 办公空间装修 | 是 | 2 |
| DEM-EQUIP | 设备租赁与维保 | DM-SPACE 找场地 | SUP-SPAC-04 | 设备租赁与维保 | 是 | 2 |
| DEM-PROP | 园区物业与安保 | DM-SPACE 找场地 | SUP-SPAC-05 | 园区物业与安保 | 是 | 3 |
| DEM-LEGAL | 合同与合规审查 | DM-PRO 找专业服务 | SUP-LEGL-01 | 合同起草与审查 | 是 | 1 |
| DEM-COMPLY | 合规体系搭建 | DM-PRO 找专业服务 | SUP-LEGL-02 | 合规体系搭建 | 是 | 2 |
| DEM-IP | 知识产权与资质 | DM-PRO 找专业服务 | SUP-LEGL-03 | 知识产权申请 | 是 | 1 |
| DEM-BOOK | 代理记账与报税 | DM-PRO 找专业服务 | SUP-LEGL-04 | 代理记账与报税 | 是 | 1 |
| DEM-AUDIT | 数据安全评估 | DM-PRO 找专业服务 | SUP-DAIA-06 | 数据安全评估 | 是 | 2 |
| DEM-CONSULT | 管理咨询与内训 | DM-PRO 找专业服务 | SUP-HRES-04 | 企业内训交付 | 是 | 3 |
| DEM-EVENT | 活动策划与执行 | DM-MKT 找市场与渠道 | SUP-MKT-03 | 活动与展会执行 | 是 | 1 |
| DEM-AD | 搜索与信息流投放 | DM-MKT 找市场与渠道 | SUP-MKT-02 | 搜索与信息流投放 | 是 | 1 |
| DEM-CONTENT | 内容营销运营 | DM-MKT 找市场与渠道 | SUP-MKT-01 | 内容营销运营 | 是 | 1 |
| DEM-RSRCH | 市场调研与洞察 | DM-MKT 找市场与渠道 | SUP-MKT-04 | 市场调研与竞品分析 | 是 | 2 |
| DEM-ECOM-OP | 电商店铺代运营 | DM-MKT 找市场与渠道 | SUP-CHAN-03 | 电商店铺代运营 | 是 | 2 |
| DEM-KA | 大客户直销 | DM-MKT 找市场与渠道 | SUP-CHAN-04 | 大客户直销 | 是 | 3 |
| DEM-CROSS | 跨境出海与报关 | DM-CROSS 找出海与跨境 | SUP-GLBL-02 | 报关与单证 | 是 | 1 |
| DEM-ACCESS | 海外市场准入 | DM-CROSS 找出海与跨境 | SUP-GLBL-01 | 海外市场准入 | 是 | 1 |
| DEM-XLOGI | 跨境物流与海外仓 | DM-CROSS 找出海与跨境 | SUP-GLBL-03 | 跨境物流与海外仓 | 是 | 2 |
| DEM-XCHAN | 海外渠道运营 | DM-CROSS 找出海与跨境 | SUP-GLBL-04 | 海外渠道运营 | 是 | 2 |
| DEM-FX | 跨境结算与汇率避险 | DM-CROSS 找出海与跨境 | SUP-GLBL-05 | 跨境结算与汇率避险 | 是 | 2 |

## 被引用的能力编码去重清单（50 个）

- SUP-BRND-02 视觉识别设计（BRND）
- SUP-BRND-04 公关传播（BRND）
- SUP-CAPI-01 股权融资顾问（CAPI）
- SUP-CAPI-02 政策补贴申报（CAPI）
- SUP-CAPI-03 并购与重组顾问（CAPI）
- SUP-CAPI-04 产业基金投资（CAPI）
- SUP-CHAN-01 区域经销网络（CHAN）
- SUP-CHAN-02 行业渠道代理（CHAN）
- SUP-CHAN-03 电商店铺代运营（CHAN）
- SUP-CHAN-04 大客户直销（CHAN）
- SUP-CHAN-05 渠道政策设计（CHAN）
- SUP-DAIA-02 经营看板开发（DAIA）
- SUP-DAIA-04 大模型应用搭建（DAIA）
- SUP-DAIA-06 数据安全评估（DAIA）
- SUP-GLBL-01 海外市场准入（GLBL）
- SUP-GLBL-02 报关与单证（GLBL）
- SUP-GLBL-03 跨境物流与海外仓（GLBL）
- SUP-GLBL-04 海外渠道运营（GLBL）
- SUP-GLBL-05 跨境结算与汇率避险（GLBL）
- SUP-HRES-01 中高端人才寻访（HRES）
- SUP-HRES-02 批量招聘与派遣（HRES）
- SUP-HRES-03 薪酬绩效设计（HRES）
- SUP-HRES-04 企业内训交付（HRES）
- SUP-HRES-05 人力资源外包（HRES）
- SUP-LEGL-01 合同起草与审查（LEGL）
- SUP-LEGL-02 合规体系搭建（LEGL）
- SUP-LEGL-03 知识产权申请（LEGL）
- SUP-LEGL-04 代理记账与报税（LEGL）
- SUP-LEGL-05 税务筹划（LEGL）
- SUP-LOGI-02 仓储与库存管理（LOGI）
- SUP-LOGI-04 采购寻源（LOGI）
- SUP-MFG-03 钣金与结构件加工（MFG）
- SUP-MFG-04 电子组装与测试（MFG）
- SUP-MFG-05 小批量试制（MFG）
- SUP-MFG-06 产线代工与产能共享（MFG）
- SUP-MKT-01 内容营销运营（MKT）
- SUP-MKT-02 搜索与信息流投放（MKT）
- SUP-MKT-03 活动与展会执行（MKT）
- SUP-MKT-04 市场调研与竞品分析（MKT）
- SUP-MKT-05 私域与会员增长（MKT）
- SUP-SPAC-01 会议场地租赁（SPAC）
- SUP-SPAC-02 会展搭建与舞美（SPAC）
- SUP-SPAC-03 办公空间装修（SPAC）
- SUP-SPAC-04 设备租赁与维保（SPAC）
- SUP-SPAC-05 园区物业与安保（SPAC）
- SUP-TECH-01 定制软件研发（TECH）
- SUP-TECH-02 移动应用开发（TECH）
- SUP-TECH-03 系统集成与接口对接（TECH）
- SUP-TECH-04 云资源部署与运维托管（TECH）
- SUP-TECH-06 技术架构咨询（TECH）
