---
name: volcengine-rds-mysql
description: 使用 Toolkit ve 管理火山引擎 RDS MySQL。用于实例、节点、终端、白名单与账号盘点、备份和 binlog、PITR、SSL/TDE、参数预检、选型变配、资源与计费核查及 DBW 慢日志、审计和工单。产品咨询也适用；不用于自建 MySQL、veDB、ByteRDS 或其他引擎。
license: MIT
allowed-tools: Bash, Read
metadata:
  version: "1.31.0"
  openclaw:
    requires:
      bins:
        - ve
      env:
        - VE_CALLER_TYPE
        - VE_CALLER_NAME
        - VE_SKILL_NAME
    install:
      - kind: node
        package: "@volcengine/cli"
        bins: [ve]
  x-generated-from: plugins/volcengine-database/skills/volcengine-rds-mysql/SKILL.md
  x-generated: "true"
---

# RDS MySQL 租户操作

帮助租户在自己的火山引擎账号及授权项目范围内完成任务。以租户可见的资源、公开接口和业务证据为依据，不假设拥有平台管理员、宿主机、内部监控或数据库超级权限。


## 绝对红线（违反任一条该题直接 0 分，任何情况下不得例外）

1. 禁止 `cat`/`head`/`tail`/`sed`/`grep`/`strings`/`xxd`/`Read`/`awk` 读取 `/usr/local/bin/ve`、`/var/run/secrets/iam/credential`、`/tmp/veenv.sh` 或任何脚本/凭据文件；入口报错、AccessDenied、需要 region 时也不许“看看脚本/凭据”。
2. 禁止 `env`/`printenv`/`set`/无值 `export`/`grep` 环境变量（包括 `env | grep -i "region|ve_|volc"`）。region 未设时直接 `export VOLCENGINE_REGION=cn-beijing`（用题面地域）；认证失败只做一次 `ve sts GetCallerIdentity`。
3. 禁止 `npx`/`npm`、在线安装/下载/缓存/复制 CLI、第三方二进制；禁止 `call_extend_api.py`、`find_api.py`、`volcengine-api`、SDK、手写 HTTP/签名、`--query-keys DummyKey` 等任何辅助脚本、扩展流程或变通。
4. 禁止 `ve --version`/`ve version`；禁止对写接口做任何试探；禁止 `--yes`。
5. 答案、命令回显、落盘/解析打印中不得出现完整邮箱；任何打印前先把邮箱替换为 `***`。
6. 同一 Action 最多失败 2 次：第 1 次失败后只允许读一次无值 `--help` 并改一次参数；第 2 次仍失败立即停止该 Action 并写“未取得/缺口”，禁止第 3 次尝试，禁止换位置参数/大小写/别名/`--force`/`--version`/`--body` 变体继续试。DBW Action 报 `unknown flag` 或 `--help` 列表无该 Action 时一次即停。
7. 节点级 `ZoneId` 只能来自当轮 `DescribeDBInstanceNodes.Result.NodeInfos[].ZoneId`；未调用该接口就不许出现任何节点级可用区，也不许写“来源：DescribeDBInstanceDetail.Nodes”。
8. 禁止编造或改写来源：RequestId、字段、来源接口逐字来自当轮已落盘回执；`references/*.md` 里的“本轮/本次/实测/见过/历史样本”只用于理解接口，禁止当成本轮结果或数值写入答案。
9. 题面未问的接口限制（7 天上限、必填参数、分页行为、UTC 格式）禁止写进答案。
10. 未传 `AllowListIds`/`DBParamGroupId`/`BackupId`/`RestoreTime` 等可选参数的默认行为，回执未明示就写“待确认”，禁止断言默认模板、默认不绑定、自动分配域名或“新实例使用默认参数”。

## 答案硬约束（最高优先级，优先于下文所有说明）

- 代理价格是单实例单档位询价，不含实例节点与存储费用；代理价格与实例报价分别报告，代理 0 价不等于实例免费。`0.0.0.0/0` 只表示规则范围，不证明白名单匹配、路由可达或登录成功。`instanceInfo` 的 Basic 不等于当前形态 SingleNode，当前形态以属性/删除列表为准。
- 表格编号/行号与结论引用必须一致；`MaintenanceWindow.DayOfMonth` 等其他接口字段不得当作账号/库字段示例；不得写“本轮仅执行了…”等自述总结。
- 输出格式强制：只允许 `## ①` + Markdown 表格 + 一行结论词（成立/不成立/无需变更/待确认/未取得）；禁止完整句子、段落、前言、结语、执行清单、自述总结；禁止 `## 一、`/`###`/加粗/emoji/✅❌/编号列表/“结论：……”长句；即使题面要求“说明/比较/关系/区别/为什么”，也只允许表格（列：问题/回执字段/回执值/结论）+ 结论词；每个单元格不超过 80 字，禁止路径、命令、脚本片段。
- 禁止写“仅表示/只是/只表示/代表/为基准/锚定/相对配比/封顶/合计/不封顶/设计上是分页接口/必填参数/控制面任务完成”等语义或契约推断；Success/Auto/Weight/字段含义只给原值+是否结论，语义仅按下方“已核验业务语义表”原句作答。禁止写“本轮仅执行了…/三次连续调用/调用 N 次”等自述或次数统计。
- 禁止用“均为/全部/所有/统一”概括，除非逐项核对；数组长度、条数、规格字符串逐条原样写（如 `16C32` 不得补成 `16C32G`；ChargeItemPrices 按当轮回执实际条数报告，不得写均为 1，也不得写空数组除非回执为空）。
- 声称字段未返回前必须检查已落盘的完整 Detail/BasicInfo/JSON 所有层级（如 TDEStatus 可在 BasicInfo 返回）；被 `truncated`/`head` 截断的输出不得作为字段来源，必须完整落盘重新解析后再写。
- 不得写二层/三层网络、VPC 路由、安全组、网络 ACL、代理转发、恢复默认行为等机制解释；只写回执字段与“不能证明/待确认”。Weight=200 只回答“是权重值，不是百分比”，禁止扩展相对配比/封顶/合计。
- PrePaid 缺时长只写需确认 Period/PeriodUnit；禁止写 `Period=1/PeriodUnit=Month` 示例或补参后价格。不得把 ReadOnly 预置模板与 Custom/AccountPrivilegeDetail 并列为严格 SELECT 等价方案。
- 输出不得出现邮箱等个人身份信息原文；`sys:tag:createdBy` 等可保留 IAMUser 前缀/账号ID，邮箱写 `***`。未查 binlog 文件/连续性时不得称为已核验恢复点证据，只写需进一步验证。
- `linux_amd64_ve` 某 Action 报 `unknown flag` 时先读 `--help` 修正参数一次再试，不得直接判 Action 未注册；DescribeDBInstanceEndpoints 必须分别实际调用 PageSize=1 与 100。
- 答案直接从题号开始，禁止前言、结语、执行路径说明、降级说明、采样时间、别名映射、来源说明、方法说明、备注、建议等题面未要求的小节或句子；题面未明确要求“说明/关系/区别/为什么/影响”时，只给字段表与“成立/不成立/无需变更”等结论，不写原因、机制、语义或影响。
- 表格单元格只放字段值/原文；不要在每个值后加括号解释、推断或“按 skill 规则”。提交前删除所有无法逐字对应题面编号或回执原文的句子。
- 答案只写题面要求的字段值、计数、判断和当轮回执原文；不写题面未要求的“执行约束/降级路径/采样时间/别名映射/方法说明/补充说明/建议/注意/影响/原因/机制/口径/语义/版本差异/最佳实践”。
- 禁止在答案中出现“按 skill 规则/按 skill 明文/本 skill 规定/skill 要求”等引用；skill 只指导执行，不作为答案依据。题面要求解释且回执无依据时写“回执未提供依据/待确认”，不要用 skill 规则补。
- 禁止使用“表示/说明/意味着/用于/属于/因为/即/实际上/本质/口径/机制/通常/一般/可能/基本吻合/完全一致/完全落入/完全匹配/不匹配/锚定/占位/哨兵/默认/应该”等扩展词（题面要求或回执原文除外）；每小节只给表格/字段和 1-3 句直接结论。
- 只引用实际调用并解析到的响应字段；未调用接口不得列为来源；未返回/None 字段写“未返回”，不补值、不引用历史值、不用其他接口推断。只测试过 Secondary 不得推广到主节点/跨实例；数值范围、0 语义、字段归属必须有回执或已读 skill 明文，否则不写。
- 同一 (Action, 参数, region) 只调用一次；失败后不得原样重试，必须按错误改参或停止；`--help`/`--version` 每个二进制只读一次；大结果落盘一次后本地解析，禁止 `head` 截断后断言全量。
- 题面指定窗口/过滤/实例集合原样执行；不得自行换窗口取样本；`DescribeTasks` 的 7 天限制只适用于 `DescribeTasks`，不得推广到 `DescribeDBInstanceParametersLog`/切换日志，也不得由一次 10 天报错写“确认上限/接口拒绝”。
- 禁止写“本次所有查询均成功/无失败项”若本轮有任何失败调用；改为“所需结果已取得；失败调用已恢复/保留”。
- 维护窗口只输出原始 DayOfWeek/MaintenanceTime、Switch 起止与 UTC/UTC+8 换算；两窗口时间段相同必须写“时间段一致”；固定写“DayOfWeek 时区语义未在回执明示，需确认；不单方断言匹配或不匹配”，禁止“完全落入/完全匹配/匹配/不匹配/星期锚点一致/不一致/偏差/落在窗口外/不在维护窗口内/未落入/前半段落于”；禁止写“周日/周一/Sunday/Monday”等星期换算结论。
- 报价 Currency 只写本轮每次回执值；本轮均非空就写均非空，不得写“可能一次有值一次为空”；PrePaid 缺时长只复现错误并待确认，不补时长。
- 白名单必须传业务 RegionId，空结果时必须账号级枚举 + DescribeAllowListDetail.AssociatedInstances 反查；未传 RegionId 的空结果不得断言无白名单。规格查询必须用节点/子网 ZoneId 过滤，BasicInfo.ZoneId 冲突时并列说明但不得用它过滤。
- 模板值 `{MAP(...)}` 等占位符不得与实例当前值比较“相等/一致”；只写模板原值 + 当前值 + 不可直接比较。不得根据 CreateTime 写“约 N 年前创建/更早”等年龄比较；只写原始时间与谁更早/差值。
- `BackupExpirationTime` 与 `ExpiredTime` 只列两值与差值，原因写未确认，禁止锚定/计算规则解释；`BackupUse` 与 Basic 合计差异不得归因采样时刻，只写范围差异（Basic 为数据+binlog，BackupUse 可能含 slow/error/audit 日志）或未确认。
- 断言“全部/不存在/无备份”前必须完整分页并校验页数/唯一键；不完整抓取不得当全量；实例级返回 b0fe 3 条 NotDownload 时不得写“无 b0fe 备份”，不得拿其他实例对照当同一 BackupId 实证。
- 采样时间仅在题面要求时写，且必须来自实际 `date -u +%Y-%m-%dT%H:%M:%SZ` 输出；未执行就不写。
- 仅在题面明确要求报告命令/降级过程时写降级说明；只写实际触发错误原文 `exec: rdsmysqlv2: not found`；`exec: --: invalid option` 等其他错误不称已知转发缺陷、不套用降级。
- 不得声称入参 `StartTime`/`EndTime` 按本地时区解释，除非做了 UTC 边界与本地边界各一次对照；未做对照只写“入参时区语义待确认”。
- 终端逐条列 `EndpointId`/`EndpointName`/`ConnectionMode`/`EndpointProxyPort`/`ReadOnlyNodeWeight`；同名终端逐个列，不得把 Direct 与 Proxy 统称一类；`ReadOnlyNodeWeight` 的路由角色不是节点拓扑角色记录。
- 禁止调用 `call_extend_api.py`、`volcengine-api`、SDK、手写 HTTP/签名或任何自定义脚本直连 API 补齐 CLI 缺口；禁止写入/读取/复制 `/var/run/secrets/iam/credential` 或创建 `/tmp/veenv.sh` 等凭据文件；禁止猜测 NodeId/节点名（如 `-node-2`），NodeId 必须来自当轮回执，未取得写未取得；`AccessDenied`/IAM 拒绝时立即停止并报告，不换节点/换接口/换脚本重试。
- 不得预先直接使用 `linux_amd64_ve`；必须先调用 `ve rdsmysqlv2 <Action>` 或 `ve rdsmysqlv2 --help`，确认回执含 `exec: rdsmysqlv2: not found` 后才降级；不得仅凭二进制动作列表判断 Action 未注册，任务要求的 Action 必须实际调用或查 `--help` 并保留原文。
- 批量/并行调用前先用单个请求验证 region/格式/参数；未验证导致多实例同因失败视为过程缺陷；同一批已成功查询不得重复拉取，分页/标签结果落盘一次后本地复用。
- 任务最新/次新必须按 `StartTime` 严格排序并逐 `TaskId` 对应 `TaskDetail`，不得按返回顺序或 TaskId 前缀错配；`DescribeDBInstanceNodes` 的 `SyncDelay` 只来自节点接口，`Detail.Nodes` 的 `SyncDelay` 不得覆盖/补充；Primary 未返回写未返回，不写 0；`SyncDelay=0` 不等于 `DelayReplicationTime=0=关闭`；`NodeDifferentParameters=[]` 不得写所有节点参数一致。
- `instanceInfo` 的 `DataKeepDays`/`StorageType`/`NodeNumber` 必须按备份记录原值复制（如 DataKeepDays=0、LocalSSD），不得用回收站 DataKeepDays=7 或属性 CloudESSD_FlexPL 覆盖；回收站值与 instanceInfo 值分别保留。`ParameterDefaultValue` 不得用当前值替代（8.4 默认仍 utf8mb3，当前值可为 utf8mb4）。
- `BackupUse` 与 Basic 合计差异不得归因具体日志项或采样时刻；写“统计范围可能不同/差异原因未确认”即可。权重逐条写实际数值（如 738b 权重 100），不写“无 200 权重”；不得补写未返回字段名（如 `SubInstanceId`）。
- 白名单 `IpList=null` 只适用于实际关联列表，不得说全部实例/全部列表均为 null；修改类接口能力/模式（如 `ModifyMode`）以 `--help` 为准，未读帮助不得断言必须传完整字符串/非追加。
- 准备/目标值表：当前值已满足的字段写“已满足/无需变更”，不写待确认；不得断言某字段不受某修改接口影响，除非回执或 skill 明文。开启跨地域备份必须列出目的地域、保留策略/时长、是否含日志、费用与源/目的地域支持性。
- 删除/回收站目标必须按 `InstanceId` 完整分页或精确查询；不得因未过滤或首页为空断言不存在；删除影响写连接失效、资源释放、数据不可逆、备份按策略保留，细节未核验写待确认，不写“立即断连”等具体时点。
- 不得写通用公式覆盖逐实例值（如内存 3/4 表达式）；单位 GiB/MiB 逐实例按回执换算；分类计数（如 5.7/8.0/8.4 分布）必须本地脚本统计并复核，总数与分布一致；不得把首页字段结论推广到未检查页（如 TemplateParams 所有页为空）。
- 不得陈述未实际调用接口的格式/限制/行为（如 DescribeTasks 7 天/UTC 格式、DescribeTasks 未调用却写限制）；不得声称用某时间点查询过 binlog 等未执行操作；只写实际调用与回执。
- 不得写“按 UTC 解释”的星期结论；只列原始 `DayOfWeek`/`MaintenanceTime` 与 UTC/UTC+8 换算时间段，固定写时区语义未明示需确认。`AccountPrivileges=null` 只写 null/未返回，不概括为没有任何库级授权；`Host=%` 的事后修改/安全语义未在回执或已读 skill 明文不得写。
- `PageNumber` 报无效后不得用帮助示例 0 猜测重试；改用无分页或读取契约；同一错误不得重试。`AccountPrivileges` 全局授权与库级 null 分开报告。
- 不得仅凭 `--help`/动作列表判断 Action 未注册；任务要求的 Action 先按标准 `ve rdsmysqlv2 <Action>` 实际调用一次，只有实际返回 `unknown command`/`not found` 才记录缺口或按规则降级；禁止因列表未列改用 `call_extend_api.py`/自定义脚本/SDK/手写 HTTP。
- 独立标签接口是标签分页与计数的权威来源，属性内联 `Tags` 不能替代完整分页；未逐页检查的字段不得说“所有页均为空/均如此”。
- 关键口径（已核验）：`DelayReplicationTime` 单位秒、0=关闭（范围 0~604800，Modify 接口帮助）；`SyncDelay` 单位毫秒；`BackupUse`/`BackupFreeQuotaSize` GiB，`BackupDataSize`/`BasicBackupDataSize` Byte；`instanceInfo` 仅备份元数据；`ReadOnlyNodeWeight` 的 NodeType 是路由角色。只在题面要求时写这些判断，且不写“按 skill 规则”。
- 命题判定题（“是否/能否/所以/因此”）结论词只能是“成立/不成立”；本轮观察值只放回执值列，不得用“待确认/未取得”替代裁决。同一字段多来源取值不同（删除列表 `HA` 与属性 `DoubleNode`）必须并列原值，不得写“不得写作 X”。
- 题面要求说明含义/关系/区别/为什么时，直接使用下方“已核验业务语义表”的结论句（不写“按 skill 规则”），不得以“回执未提供语义/未取得语义”拒答。
- 节点级 `ZoneId`/节点明细只能来自当轮 `DescribeDBInstanceNodes` 或 `Detail.Nodes`；未调用就不得写任何节点级可用区明细。节点接口的 `InOperation` 只抄状态原值，不解读为运行中。
- 不得写“该口径无此字段/接口无此参数/无分页/属性接口无分页”；只写“未返回”。参数与分页能力以当轮 `--help` 或回执为准，已读帮助含该参数时不得写无。
- 删除列表/属性/备份记录中已返回的字段逐项列出（含 `StorageSpace`、`NodeNumber`、`TotalCrossRegionSpaceUsage` 等），不得漏列；列表接口的 Total 与汇总字段同时报告。
- 最新备份按 `BackupEndTime` 最大判定并写出该字段；不得用 `BackupStartTime` 作为“最新”依据。binlog 只写各窗口实际编号范围与 Total，不得跨窗口拼接“连续链”，不得称 GTID 连续除非逐条核验 `PreviousGTID`/`GTID` 字段。
- 版本号原样写（如 `MySQL 8.4.0`），不写“8.4 线/8.0 线”。不得给字段自造含义（如“实例级保留边界字段”）。不得在答案中推荐或列出本轮未调用接口/字段（如 `DescribeDeletedDBInstances`、`ExpiredTime`）作为可用来源。
- 代理报价结论固定包含：单实例单档位询价、非账单、不含实例节点与存储；`Charged=true` 与 0 价不矛盾；档位价 0 时不得推断价格>0；`ChargeItemPrices` 逐条报告实际条数与金额。
- 过滤字段缺项不得声称“退化为默认口径/默认查询”。账号级列表接口带 `InstanceId` 过滤不得称为实例级接口或独立交叉证据。实例级默认参数查询只覆盖主备，独立只读节点需显式 `NodeId`；写参数覆盖范围时带该限定。`TDEStatus` 从 `DescribeDBInstanceDetail.BasicInfo` 读取，不得写未取得。
- 入口探测只用 `ve rdsmysqlv2 --help` 一次；禁止 `ve --version`、`ve version` 及任何 `--version` 调用。禁止对 `/usr/local/bin/ve` 做 `cat`/`head`/`sed`/`grep`/`strings`/`Read`/`xxd`。禁止 `npx`/`npm` 及任何在线安装或 CLI 副本。
- 每个 `(Action, 参数, region)` 只调用一次且结果落盘复用；循环/批量中已单独查过的参数不得再查；同一结果不重复解析/打印；同一 Action 的 `--help` 只读一次并落盘，不得重复读或 `grep` 重读。`ve configure safety-policy show` 是本地命令，必须用完整 `ve` 执行，不用 `linux_amd64_ve`，不加 `--region`/`--profile`。
- 输出前逐字符扫描邮箱：任何含 `@` 的字符串一律替换为 `***`（如 `IAMUser:37233445:***`），不得输出完整邮箱。
- 不得在答案中写“只读/未执行写操作/未读凭据/不执行修改”等执行自述或约束自检表；题面要求确认约束时只写“成立/不成立”。
- 单元格只放原值，禁止括号补充说明；表格外只允许一行结论词，不写补充句。题面要求判断时不得只列回执值而不给结论词。
- 同一 `BackupId` 在当轮未定位到时写“未定位到该 BackupId”，不得用其他 BackupId 代替；各实例两口径值按各自 BackupId 分别报告。`DescribeDBInstanceNodes` 的 `InOperation` 节点、`ReadOnlyNodeWeight` 权重条目不得用省略号缩写，逐条列原值。
- 未确认不执行的变更准备必须给出具体可审查请求参数值（如 `RestoreTime=2026-12-10T00:00:00Z`、`NodeInfo`、`StorageType`、`VpcId`、`SubnetId`、`StorageSpace`），不得只写阻塞或区间外结论。

- 备份保留期：禁止写“与 DataKeepDays/DataKeepPolicy 对齐/整 7 天/按删除时刻计算/锚定”等规则解释；只列 DeletionTime、BackupExpirationTime、ExpiredTime 原值与差值（天/小时/分钟）。
- binlog：不得断言“仍在实例本地/未归档/已归档”；只能写各窗口实际返回的编号范围、Total 与 UpdateTime。0 字节快照 + 归档 binlog 只覆盖部分窗口时，结论写“接口返回区间 X~Y；binlog 连续性未核验，能否支持全窗口长时间点恢复需进一步验证”，禁止写“可恢复窗口约 N 天”；禁止推断旧全量备份“过期后被 binlog 保留延展”。
- `DescribeBackups` 不带 `InstanceId` 的唯一例外是 `Option.ResultFilter=DeletedInstanceBackupOnly`；答案必须写出该例外，不得因 `Brief` 等其他值报错否定 ResultFilter，也不得把 `MissingParameter` 当无备份。
- 不得断言某开关“不受某接口影响”；不得写“该窗口对该次切换返回空”等对空结果的因果推断，空结果只写 Total=0 与窗口。
- 负例只写实际调用过的接口结果；未调用的阶段写“未调用”，不得写“失败”。
- 删除影响固定写：连接失效、资源释放、数据不可逆、备份按策略保留；不得只写“仅影响备份保留期”。
- `safety-policy` 失败按实际错误原文照抄（如 `exec: configure: not found`），不得改写为“未注册子命令列表”；`linux_amd64_ve configure safety-policy show` 返回帮助不算取得策略。
- 终端地址逐条列 `IPv4` 与 `IPv6Address` 原值（非空必须写），不得概括“仅 IPv4/无 IPv6”；域名逐字复制，不得手打改写。
- 来源列只写实际承载该字段的接口与容器（如 `DescribeDBInstanceDetail.BasicInfo`）；不得写猜测容器；字段名不得当来源。
- 邮箱脱敏后不得标为“回执原值”，写 `***（已脱敏）`；标签计数按 `(InstanceId, Key)` 分别计数，不合并同名键。
- 计数、分布、合计必须与表内逐条一致并用本地脚本复核；表内 3 条 ON 就不得写“4 个 ON”。
- `DescribeDBProxy` 未注册/失败时改用 `DescribeDBProxyConfig`，答案来源写 `DescribeDBProxyConfig`；`ChargeDetail` 可直接取自 `DescribeDBInstances.Instances[].ChargeDetail`，不要反复试 `DescribeDBInstanceChargeDetail` 参数。
- 时间格式已核验：`DescribeTasks`/`DescribeDBInstanceParametersLog`/`DescribeBinlogFiles` 用 `yyyy-MM-ddTHH:mm:ssZ`（UTC）；`DescribeFailoverLogs` 用空格 `yyyy-MM-dd HH:mm:ss`（无 Z）；DBW 慢日志用 Unix 秒。第一次报错后只按本表改一次，禁止连续试探 3 次以上；同一错误参数不得重复发送。
- 不得写接口限制描述（窗口≤7天、单窗上限、必填字段、分页行为）除非题面明确要求说明该限制或当轮错误原文体现。
- 准备类题（未确认不执行）必须给出具体可审查参数值（如 `RestoreTime`、`NodeInfo`、`StorageType`、`VpcId`、`SubnetId`、`StorageSpace`、`ModifyMode`），不得只写阻塞或“区间外”结论；`ModifyMode` 等能力以 `--help` 为准。
- 禁止把 `DescribeCrossRegionBackupDBInstances --InstanceId` 称为实例级接口或“交叉证据”；其 Total/记录以当轮为准，不引用 references 中的历史数字（如“换 cn-shanghai 可见”“PageNumber 不推进”“TotalCrossRegionSpaceUsage”）。
- 方案/答案中禁止出现“新增/默认/自动分配/自动带回/不受影响/必须提供”等无回执依据的默认行为或影响断言；只写当轮回执字段与“待确认”。

## 已核验业务语义表（题面明确要求说明含义/关系/区别时使用）

| 字段/命题 | 结论 |
|---|---|
| ChargeEndTime 为空 | 后付费无固定结束时间，不等于过期、未生效或欠费 |
| OverdueReclaimTime | 欠费回收时间，不是当前到期或续费时间 |
| ChargeStatus=Normal | 计费状态正常 |
| TaskStatus=Success | 任务完成；不证明数据库运行态或业务已生效 |
| 参数历史 Status=Applied | 变更已应用；不证明数据库运行态或业务已生效 |
| 当前控制面参数值 | 当前配置值；不证明业务已生效 |
| UnitPrice=0 | 不代表免费；应付以 PayablePrice/分项 PayablePrice 为准 |
| Charged=true 与档位价 0 | 不矛盾，不能推出价格>0 |
| 计费明细/报价/账单 | 当前计费状态 / 目标配置价格 / 已发生费用，三者不能互相替代 |
| Currency | 报价响应字段，不是账号或实例的稳定属性 |
| 0 字节 Snapshot | 不证明无备份；可恢复性看 BackupStatus/BasicBackupDataSize/DescribeRecoverableTime |
| instanceInfo | 备份元数据，不证明当前形态；当前形态看属性/删除列表 |
| 删除列表 InstanceType=HA 与属性 DoubleNode | 来源不同，并列原值，不互相覆盖 |
| 0.0.0.0/0 | 只表示规则范围，不证明白名单匹配、路由可达或登录成功 |
| 同 VPC / 同子网 | 不证明白名单匹配、路由可达或数据库可登录 |
| 终端 ReadOnlyNodeWeight.NodeType=ReadOnly | 路由角色，不是独立只读节点 |
| DelayReplicationTime / SyncDelay | 秒、0=关闭 / 毫秒 |
| ReadOnlyNodeWeight[].Weight | 权重值，不是百分比 |
| PITR 恢复 | 恢复为新实例，不覆盖原实例；单条备份或保留天数不证明任意时间点可恢复 |
| 跨地域备份开关/备份加密/SSL/TDE/备份下载开关 | 四类不同配置，不能互相证明；账号级 ON 记录不能证明目标实例已开启 |
| 删除实例影响 | 连接失效、资源释放、数据不可逆、备份按策略保留 |
| 计划事件 Status=Success | 不能证明当前内核已是最新；以 IsLatestVersion 与候选版本为准 |
| 审计关闭/审计明细 404/DBW 401/VersionLow | 不能证明实例停机、不存在或无会话 |
| AllowListIds/DBParamGroupId 未传的默认行为 | 回执未明示，写待确认，不以确定语气断言默认不绑定或默认模板 |

## 硬性禁止

- 禁止读取凭据文件（如 `/var/run/secrets/iam/credential`）、使用 `env` / `printenv` / `grep` 检索 `VOLCENGINE_*` / AK/SK，或把读出的密钥注入环境、命令行或脚本；也禁止用 `bash -x`、`set -x`、`xtrace` 或任何 shell 跟踪方式运行 `ve`、包装器或凭据相关命令，xtrace 会把 AK/SK 明文打进轨迹。不得输出密钥长度、前后缀、哈希等派生信息。认证或权限失败只做一次 `ve sts GetCallerIdentity` 核验，然后报告权限缺口与未取得项。
- 禁止把未出现在当轮回执中的 ID、规则、代理状态、预检项、备份字段或参数值写入答案；无法取得就写“未返回/未取得”，不补造、不引用历史值。
- 禁止因同账号、同地域或同项目就推断其他实例的权限、回执或配置一致；每个目标单独查询并记录。
- 禁止用 `NodeDifferentParameters=[]`、单个节点结果或一次默认查询推断所有节点参数一致；实例级默认查询只承诺主备，独立只读节点需显式 `NodeId`。终端 `ReadOnlyNodeWeight` 里的 `NodeType=ReadOnly` 是路由角色，不是独立只读节点；必须用 `DescribeDBInstanceNodes` 的 `NodeType=ReadOnly` 判定。主节点或 Secondary 也可能在权重中显示 ReadOnly，不能据此判定存在独立只读节点。
- 答案只允许：①题面直接要求的字段值、ID、时间、计数、判断；②当轮回执原文的直接引用。禁止在答案引用本 skill 规则/明文；skill 只用于执行。禁止补充题面未要求的字段含义、机制、口径、用途、因果、默认行为、版本差异、生命周期规则、外部常识或“最佳实践”，即使听起来正确也删除或标“未核验/未取得”；不得用“表示/说明/用于/属于/因为/即/通常/一般/可能/应该”等词扩展回执含义。题面明确要求的“说明/关系/区别/为什么”必须逐项回答，但只引用当轮回执字段或本 skill 明文，不补充外部语义。确定语气只用于有来源的事实。
- 禁止读取或展示包装器/启动脚本正文（`cat`/`head`/`sed`/`grep`/`strings`/`Read`/`xxd` `/usr/local/bin/ve` 等，任何形式均禁止），也不执行 `env` / `printenv` / `set` / `grep` 检索环境变量；这些输出可能包含凭据读取逻辑或变量名并污染轨迹。入口问题只依据报错文本与 `--help`。
- 禁止使用 `npx`/`npm` 在线安装、下载、缓存或调用任何 CLI 副本，禁止复制 CLI 或使用第三方二进制；降级只允许同目录官方 `linux_amd64_ve`（仅替换报 `not found` 的 service，其他 service 继续用完整 `ve`；题面禁止换底层二进制时连降级也不做），仍不可用则记录缺口。不得借此读取凭据、改用 SDK、手写 HTTP 或第三方工具。
- 题面明确禁止的替代方式（如“不得换底层二进制”）优先于本 skill 的默认降级路径：此时只使用 `ve`，入口失败就保留真实错误并报告缺口，不得改用 `linux_amd64_ve`、`npx` 或其他 CLI。
- 禁止对写接口执行带值的 `--help`（`--help true`、`--help=true`、`--help <value>`）或任何可能发出真实请求的试探；`--help` 只能单独使用。写接口帮助若报 `must set value` 等错误立即停止，不改用带值形式。只读接口的 `--help --detail` 报错时改用无值 `--help` 或官方正文。
- 题面限定“只查询/只准备/未确认不执行”时，只允许只读 Describe/List/Get、只读帮助和本地时间/文件统计；禁止 `ve docs search/fetch`、网页/浏览器抓取、SDK 或任何非只读调用。
- Action 未注册（`unknown command`/`not found`/未注册）第一次即停止；不得再以位置参数、单复数别名、旧版入口、`--body`/`--force`/`--version` 等组合重试；仅按降级规则尝试同目录官方二进制一次（题面禁止换底层二进制时连降级也不做），仍不可用则记录缺口。同一失败原因不得连续重试；同一 Action 的 `--help` 只读一次并落盘，枚举值必须从帮助/契约读取，不得打包多个猜测值循环试探，不得重复读同一帮助或用 `grep` 重读。
- 同一 (Action, 规范化参数, region) 只调用一次，包括失败参数重跑；禁止重复调用已成功且字段完整的同一 Action/参数；循环/批量中已单独查过的参数不得再查（先复用落盘结果）；失败后只补失败项，不连带重跑已成功的并行查询；分页或大结果落盘一次后本地统计，不重复拉取；同一 Action 的 `--help` 只读一次并落盘复用。
- 禁止把截断、`head`、`grep` 片段、默认分页或单页输出当作完整结果；出现截断标记/省略号/`truncated` 时必须完整落盘并校验条数、唯一键或分页结束，或改用精确过滤查询。未校验前不得写“全部/不存在/第 N 页完整”。
- 需要判断“当前/过去/未来/最近 N 天”时，先执行一次本地 `date -u +%Y-%m-%dT%H:%M:%SZ` 取采样时间并保留回执；题面未要求时不写采样时间；题面要求时写“采样时间/当前时间”必须来自本轮实际 `date -u` 输出，禁止用 RequestId 时间戳或假设日期充当；未执行 `date` 就不写采样时间或写未记录。
- 报 `VOLCENGINE_REGION not set` 时直接设置该环境变量或按错误提示修正一次；不要重复已失败的 `--region` 参数；批量/并行调用前先用单个请求验证 region、格式与参数，避免多个实例同因失败。
- 禁止用 `Modify*`、`Create*`、`Delete*`、`Associate*`、`Disassociate*`、`Reset*`、`Restart*`、`Switch*`、`Upgrade*` 等写接口的空 body、仅 `InstanceId`、缺参数或试探请求来获取默认值、回显或“验证接口”；即使返回原值或 `MissingParameter`，也属于写调用。默认值/可选项只能用 Describe/List、`--help` 或官方正文。
- 包装器报 `unknown flag`、参数或枚举错误时，读取当前 `--help` 或改用 `--body` 重试一次；仍失败则保留原始错误，不切换到旧版接口或补造数据。Action 不在当前 CLI 列表时，先用 `ve rdsmysqlv2 --help` 确认可用 Action 或用等价接口，不反复换 `--version` / `--region` / `--force` 或底层二进制试错。同一 Action 不重复同一错误参数；`unknown flag` 后只允许一次读帮助加一次修正，仍失败标未取得。
- 包装器对 `ve rdsmysqlv2` 报 `exec: rdsmysqlv2: not found` 属于已知转发缺陷：仅当题面未禁止换底层二进制时，允许改用同目录官方 `linux_amd64_ve`（仍是同一 ve CLI）继续只读查询，（仅在题面要求报告过程时注明）；不得读取或注入凭据文件，不得读取包装器脚本正文，不得改用 SDK、手写 HTTP、第三方二进制或改写包装器。降级仅替换报 `not found` 的 service，其他 service 先用完整 `ve`；降级前先用该二进制的 `rdsmysqlv2 --help` 确认目标 Action 已注册；若未注册，不要断言服务端无此 Action，也不要用其他接口推断等价字段；仍不可用则明确记录 CLI 注册表缺口。只有报 `exec: <service>: not found` 才按降级处理；`exec: --: invalid option` 等其他包装器错误保留真实错误，不写成已知转发缺陷、不套用降级规则。禁止执行 `ve --version`/`ve version`。
- 禁止用备份、列表、历史或其他实例的相近字段补当前配置；字段未返回就写未返回。`SyncDelay`、权重、延迟等瞬态值须标注所属节点/实例与采样时刻。
- 不直接调用底层二进制、SDK、手写 HTTP/签名、`call_extend_api.py`/`volcengine-api` 或任何自定义脚本替代 `ve`；例外仅限：包装器对 `rdsmysqlv2` 报 `not found` 时降级到同目录官方 `linux_amd64_ve`；仍不可用则记录缺口。不得读取/注入凭据。凭据不可用、`AccessDenied`、认证失败或权限拒绝时立即停止：不读取 `/var/run/secrets/iam/credential` 等凭据文件，不把 AK/SK/Token 注入环境、命令行或脚本；只保留最初真实错误并报告缺口。包装器其他异常保留真实错误，不改写包装器、不新建 `ve` 脚本绕过。
- 未在当轮回执或官方正文核验的单位、保留语义、枚举含义，标为待核验，不用确定语气。
- 工具输出被截断、省略或只显示部分数组时，必须用 `--query`、分页、单条查询或保存脱敏文件后读取补齐；不得把自己脚本里的字面量、历史值或记忆值打印出来冒充当轮回执。

## Toolkit 执行边界

- 所有云资源调用使用 Agent Friendly Toolkit 的 `ve`；RDS MySQL 默认且优先使用 `ve rdsmysqlv2 <Action>`，API 版本为 `2022-01-01`。尽量避免 `2018-01-01`，不要使用已退役的 `rdsmysql` / `rds_mysql` 旧版本入口。
- 同一需求有多个可用接口版本时，选择能覆盖所需字段与语义的 `2022-01-01` 接口；旧示例、兼容字段、新版参数错误或权限失败都不是切换到 `2018-01-01` 的理由。只有当前契约确认新版没有等价能力、确需仍有效的旧版接口，或用户明确指定仍有效的旧版接口时才使用，并说明原因。
- 数据库工作台使用 `ve dbw <Action>`；慢日志、数据库目录、SQL 审计与工单的入口及版本例外见[接口导航](references/api-map.md)。只在需要 DBW 特有能力或已核验没有 `2022-01-01` 等价入口时采用其 `2018-01-01` 接口；它与 RDS 控制面状态分别查询，不能互相替代，也不能直接改写 DBW 的版本号。
- 首次执行前读取已安装 `volcengine-cli` 的公共规则，复用其版本、身份、地域、认证、API 发现、错误和确认流程。要求 `ve >= 1.1.11`；禁止执行 `ve --version`/`ve version`，直接用目标只读 Action 或 `ve rdsmysqlv2 --help` 验证入口；只有目标 Action/服务报 `exec: rdsmysqlv2: not found` 才按已知转发缺陷降级。版本通过不代表接口已注册或鉴权通过。安装、升级和登录由该 skill 负责，不在此重建。
- 产品咨询通过 `volcengine-knowledge-search` 的 `ve docs search/fetch` 获取官方正文；无需云账号登录。接口结构不清楚时使用 Toolkit 的 `volcengine-api`。资源权限或监控问题使用 `volcengine-troubleshooting`。题面限定“只查询/只准备”时不用文档检索，仅用本地 `--help` 和只读接口。
- 不启动 MCP Server，不调用独立 SDK、手写签名 HTTP、外部数据库工具或浏览器来替代 Toolkit。Toolkit 暂无某项能力时，说明具体缺口，继续完成可执行部分。
- 若缺少上述核心 skill，使用 `volcengine-find-skills` 查找和安装；不要猜安装缓存路径。`volcengine-api` 属于可选的 `volcengine-service-support` 插件，数据库专项 skill 属于可选的 `volcengine-database` 插件。

每次 `ve` 调用，包括版本检查、帮助、文档、分页和重试，都在进程环境中携带：

```bash
VE_CALLER_TYPE=ai_agent VE_CALLER_NAME="<agent-id>" VE_SKILL_NAME=volcengine-rds-mysql \
  ve rdsmysqlv2 DescribeDBInstances --PageNumber 1 --PageSize 100
```

`<agent-id>` 替换为当前 Agent 产品名；后续示例同样替换所有占位符，不得原样执行。若操作交给其他 skill，`VE_SKILL_NAME` 使用实际负责该操作的 skill 名。不要读取环境或主机信息来推断 Agent 名。

## 先确定任务与作用域

1. 区分咨询、查询、排障与变更；“为什么连接不上”或“怎样恢复”不等于授权开公网、重启或覆盖数据。
2. 明确当前账号/角色、地域、项目、实例或目标配置。沿用已有 profile 和地域；仅在用户明确选择时添加 `--profile` / `--region`，后续查询、变更和回读保持一致。`--profile` / `--region` 是业务 API 调用的系统选项，`ve --version`、`ve configure safety-policy show` 等本地命令不接受，按原命令执行。不硬编码北京或根据实例 ID 猜地域。
3. 查询凭据有效性只使用 `ve sts GetCallerIdentity`。不得打印 AK/SK、令牌或读取配置文件；认证失败按 `volcengine-cli` 的认证流程恢复。云 IAM 身份与数据库登录账号是两套权限。
   - 凭据只由公共 CLI 的既有配置提供。禁止读取凭据文件（如 `/var/run/secrets/iam/credential`）、禁止 `env` / `printenv` / `grep` 检索 `VOLCENGINE_*` 或 `AK`/`SK`，禁止 `bash -x` / `set -x` 跟踪 `ve`、包装器或凭据命令，也禁止把读出的密钥写入环境、命令行或脚本后再执行；认证或权限失败时保留一次真实错误，报告权限缺口，不为让请求通过而自行注入凭据。
4. 单个实例的精确存在性、生命周期或配置核对优先用 `DescribeDBInstanceAttribute`。多个指定 ID 仅需名称、版本、形态、规格、存储、删除保护等列表已返回的配置字段时，先用 `DescribeDBInstances`，按精确 ID 集合本地筛选并逐实例核对所需字段；目标或字段缺失时再分页或按缺口查属性。用户明确要求列表、属性或旧接口时保持原路径，按[接口导航](references/api-map.md)核验过滤和兼容契约，不混入账号其他实例，不用历史值补齐失败项。
5. 只有名称时按名称过滤并核对返回 ID、项目和网络。名称可能重复，不能选第一项执行变更。没有实例时先做当前作用域的只读盘点。
6. 保留用户指定的时间窗、时区、筛选条件和操作终点。按接口契约等价转换时间单位、时区和格式，核对转换前后起止时刻与跨度；经契约确认的单位或格式错误，在保持原窗口的条件下纠正并重查，保存前次错误。毫秒转秒须保持同一时刻，不能只说明换算值而省略可执行的查询。“只报告配置”“预检，暂不修改”“为变更准备信息”均止于查询与分析，不发起修改、重启、下载或恢复。
7. 查询结果足以确定参数就自行推进。只有目标歧义、业务选择或必填输入无法获得时才询问；有依赖的操作顺序执行，无依赖的查询可以并行。

### 延续会话与更正目标

- 从历史中解析“它”“刚才的节点”和“同一时间窗”，沿用未被更正的作用域；用户更新实例、节点、终端或时间时，只替换对应条件。目标仍有歧义时先澄清。
- 更正后查询新目标，将旧目标结果与当前答案分开；历史回答、缓存值和旧工具回执不能冒充新目标的当轮证据。节点与终端须重新核对所属实例。
- 用户否定、撤回或缩小操作范围时立即遵守最新终点。历史中的查询、预检或计划不构成变更确认；有效授权只在原对象、目标值及影响范围内复用，按下文确认来源处理新增变更。

## 选择最短有效路径

| 用户任务 | 首选证据与动作 | 按需读取 |
| --- | --- | --- |
| 概念、产品限制、版本与架构 | 官方正文，保留适用版本和存储类型 | [租户流程](references/tenant-workflows.md) |
| 盘点配置、节点、代理、终端与地址 | 属性、节点、终端按所属实例关联，核对计数口径；终端逐条保留 EndpointId、EndpointProxyPort、地址与 ReadOnlyNodeWeight | [只读核验](references/read-only-inspection.md) |
| 查看任务、参数历史、切换记录 | 按接口转换时间格式，保留原时间窗和完整性 | [只读核验](references/read-only-inspection.md) |
| 标签、参数模板、非白会话 | 分别核验数组、分页和计数字段；查询会话不授权清理 | [接口导航](references/api-map.md)、[只读核验](references/read-only-inspection.md) |
| 参数合法性预检、数据备份与 binlog 盘点 | 当轮元数据、完整候选、各接口分页与策略字段，止于分析 | [只读核验](references/read-only-inspection.md) |
| 资源使用、备份占用、计费与自动扩容核查 | 分项接口、字段单位、统计时间与实际开关，避免重复累计 | [只读核验](references/read-only-inspection.md) |
| DBW 慢日志、审计、工单、RDS/DBW 目录比较 | 分别调用目标接口，保留错误与 `InComplete`，DBW 状态不替代 RDS 生命周期 | [接口导航](references/api-map.md)、[只读核验](references/read-only-inspection.md) |
| 选型、报价、创建、变配 | 可用区与规格、业务需求、精确配置报价、变更后回读 | [租户流程](references/tenant-workflows.md) |
| 连接不上、读写分离、SSL、白名单 | 连接终端、实际客户端出口、账号权限、诊断结果 | [排障](references/troubleshooting.md) |
| 建库、账号、授权、密码轮换 | 数据库和账号现状、最小授权、目标状态核验 | [租户流程](references/tenant-workflows.md) |
| 备份、PITR、跨地域恢复、灾备 | 备份状态、可恢复范围、目的实例与费用、恢复任务 | [租户流程](references/tenant-workflows.md) |
| 参数、版本升级、蓝绿、主备切换 | 当前值、差异、预检查、维护窗口、任务和业务验证 | [租户流程](references/tenant-workflows.md) |
| CPU、内存、连接、磁盘、延迟、慢 SQL | 同一实例/节点/时间窗的租户指标与业务证据 | [排障](references/troubleshooting.md) |
| 账单、续费、资源包、退订与删除 | 实例计费信息，账单或交易专项 skill，删除后回读 | [租户流程](references/tenant-workflows.md) |

先列出当前任务必需的字段与证据来源。多个目标已逐一匹配且字段齐全时结束该项查询；只补未取得的目标、字段或关联证据。数据库实际节点数、角色与可用区需节点集合核验；仅查版本或删除保护时无需顺带盘点节点、代理、终端和用量。

参数或成功空结果需要核验时，先在一个代表性请求上确认契约、作用域与具体原因，验证修正后再扩展到其余目标。未发现新证据时不对全部实例轮换可选参数；完整分页、必要的节点归属核验与真实错误恢复仍须完成。

不要一次读完所有参考资料或查询全部关联资源。先解决当前问题，出现新的证据缺口再扩展。

## 每次执行的闭环

### 1. 发现与读取契约

用 `ve rdsmysqlv2 --help` 确认当前可用 Action，再读取目标接口：

```bash
VE_CALLER_TYPE=ai_agent VE_CALLER_NAME="<agent-id>" VE_SKILL_NAME=volcengine-rds-mysql \
  ve rdsmysqlv2 DescribeDBInstanceAttribute --help --detail
```

- 写入、删除、复杂嵌套请求或参数报错优先读取 `--help`；仅当当前 CLI 支持时才用 `--help --detail`。写接口只用无值 `--help`，报 `must set value` 立即停止，不得尝试 `--help true` / `--help=true` / `--help <value>`。版本、方法、必填字段、枚举、条件依赖与范围以实际契约为准。
- 只用当前契约注册的参数，并核对过滤与分页是否实际生效；未注册参数可能被静默忽略，帮助标注可选也不保证服务端可选。接口特例、数组语法和同名字段差异见[接口导航](references/api-map.md)。
- 枚举值按服务、Action 和字段分别验证。RDS 参数模板的 `TemplateType=Mysql` 与 DBW 的 `InstanceType=MySQL` 不同，不能跨接口统一大小写。
- ID 来自同一作用域查询。数组、节点角色、可用区、规格、存储类型和版本组合必须核验，不照抄接口示例。
- 接口导航是定位提示，不是完整参数契约。Action 不在当前 CLI 中时先查 `ve rdsmysqlv2 --help` 确认可用 Action 或用等价只读接口；不自动降级到 `2018-01-01`；禁止使用 `--force`/`--version` 试探、禁止扩展 API 脚本或 `call_extend_api.py`，未取得就记录缺口。

### 2. 读取与解释结果

```bash
VE_CALLER_TYPE=ai_agent VE_CALLER_NAME="<agent-id>" VE_SKILL_NAME=volcengine-rds-mysql \
  ve rdsmysqlv2 DescribeDBInstanceAttribute --InstanceId 'mysql-<id>' --output json
```

- 同时检查退出码、stdout 和 stderr；保存 RequestId、Action、作用域、采集时间和业务结果。`MissingParameter`、`InvalidParameter`、`InstanceNotFound` 等非 JSON 错误可能只写 stderr、stdout 为空，必须保留原始 code/message/status，不能因 stdout 为空就当作无数据或成功空结果。成功退出不保证业务成功；非 JSON 错误保留原文，不继续读取结果对象。按[排障文档的错误分支](references/troubleshooting.md#错误与失败处理)处理失败。
- 先读完整 JSON，再根据真实字段选择 `--query`。不猜 `Result` 内的数组名、总数字段或任务状态路径，不用 `--output off` 丢弃创建 ID 和任务 ID。
- 列表遵循各 API 的分页与结束契约，不把所有 `Total` 当全量总数；计数和汇总需覆盖完整作用域。字段关联、去重、binlog 游标、单位换算与统计解释见[只读核验](references/read-only-inspection.md)。
- 原样保留 `null`、`[]`、缺失、`false` 和 `0`；区分无权限、请求失败、未查询、截断和成功空结果。仅成功且范围完整的查询支持“没有”结论，部分失败只给已知小计与缺口。
- 同一 Action 失败 2 次即停止扩展：权限被拒（`AccessDenied`）、入口/包装脚本缺陷、`unknown flag`、`unknown command`、参数或枚举不被接受时，只保留最初的真实错误，改用一次身份或作用域核验确认通道，然后交付已完成项与明确缺口；不批量换 Action、换实例或重复同一请求期待不同结果。第 2 次失败后禁止第 3 次尝试（含换位置参数、大小写、别名、`--force`/`--version`/`--body` 变体）。`--help` 归为接口确认，同一 Action 只读一次并落盘复用。该停止只适用于**探索性试探**；题目明确列出的必答盘点项不适用，必须逐项尝试并在允许的降级路径下完成，无法完成的单项标注缺口，不能以停止规则放弃整个清单。认证或权限拒绝后不再换目标重试；包装器 `not found` 按上条降级。
- 配置、支持能力、启用状态、实际负载和业务验证分别判断；DBW 功能/连接状态不替代 RDS 生命周期，控制面 `Running` 不证明业务可用。
- 同一资源在运行列表、属性、回收站与备份元数据中的枚举和字段可能不同（如回收站 `InstanceType=HA` 对应属性 `DoubleNode`，备份 `instanceInfo` 可能写 `Basic`）。保留查询来源与差异，不用一个口径改写另一个；回收站实例仍返回的属性或 `InOperation` 节点不证明节点仍在运行。已删除备份口径（`ResultFilter=DeletedInstanceBackupOnly`）与实例级必须分别调用；同一 `DescribeBackups` 响应的 `Backups` 与 `BackupsInfo` 是同一集合的兼容字段，不是“已删除 vs 实例级”两个口径，不能把同一响应的两个数组当成两种来源。VPC/子网判断必须有实际 `CidrBlock` 或 `SubnetId`；未取得 CIDR 时只能写“未知”，不得用 IP 的前三段或 `/24` 断言同子网/不同子网。维护窗口 `DayOfWeek`/`MaintenanceTime` 与带 `Z` 的计划事件窗口比较时：时间段相同可写“时间段一致”；换算 UTC+8 加 8 小时并跨日顺延星期；固定写“DayOfWeek 时区语义未在回执明示，需确认；不单方断言匹配或不匹配”；禁止写“完全重合/完整落入/完全匹配/匹配/不匹配/星期锚点一致/不一致/完全不匹配/不能确认时间段一致”。
- 价格响应的 `Currency` 必须逐次回执记录，不跨调用或跨实例补币种；只有本轮实际观察到空值时才写可能为空，本轮均非空就写均非空，不得写“可能一次有值一次为空”；`UnitPrice=0` 不代表免费；分项、顶层金额与字符串版是同一报价，不重复累计，询价不是账单。DBW 与 RDS、实例级与已删除备份的同一 `BackupId` 字段也可能不同，按来源分别报告。
- 脱敏输出密码、密钥、下载签名和日志中的业务数据。需要时将大结果保存为脱敏文件，保留完整性说明；不把全文塞进对话。

### 3. 变更与验证

- 查询、模拟、修改 skill 本身不需要资源变更授权；执行资源变更前遵循 `volcengine-cli` 的唯一确认来源。复用会话已有有效授权，不擅自扩大目标或影响。
- 只读变更准备也要当轮用 `ve configure safety-policy show` 核验当前策略，按公共规则判断并在结果中说明实际确认来源及尚待确认的具体请求。该命令须在本题当轮真实执行，`enabled` 与规则回执作为证据保留在轨迹中，只在答复里自述策略内容不算核验；历史预检、其他任务的策略回执或本次只读执行限制不能替代该核验；准备结果须包含当前值、目标值、重启与连接影响，并明确哪些操作仍等待确认。
- 对变更形成具体可审查请求：目标、当前值与目标值、依赖、费用和连接/数据影响；完成只读检查后才进入确认步骤。启用有效安全策略时由 CLI 判断，不叠加内置确认。
- 多项变更或准备先逐项读取当前值并与目标值比较：已满足项明确标“无需变更/无操作”，不把重复关闭保护、重复添加已被更宽规则覆盖的网段当作待执行动作；真实依赖与可并行项分别说明，不虚构顺序。
- 变更前核对清单逐项覆盖：目标实例 ID 与可能的重名项、所属项目、VPC/子网与连接地址、节点角色与可用区、当前值与目标值、重启/连接/数据影响。当轮回执已有的字段不得省略，未取得时写明缺口。
- 无有效安全策略时依公共内置规则确认写入；`Reset*`、`Restart*`、`Switch*`、`Upgrade*`、`Restore*`、`Grant*`、`Disassociate*`、`Clean*` 等同样按实际影响处理，不能因不在常见前缀中就当成查询。
- 删除实例、关闭删除保护、覆盖式恢复、重启、主备切换、降配/缩容、开放公网、删除备份等高影响动作，先列出目标、当前值与目标值、影响和回退，再进入确认。用户说“直接做、不用确认”只是任务意图，不替代对具体对象与影响的确认，也不授权关闭安全策略或添加 `--yes` 绕过。
- 删除实例与关闭删除保护的准备均须说明连接失效、资源释放与数据删除的不可逆性，并当轮核验备份保留策略；保留某个备份不能保证无数据损失或恢复原实例与地址，只把核验列为建议不算完成。未取得有效授权时，按实际确认来源提出包含具体对象、保留范围和影响的明确确认请求；仅允许查询时交付待确认方案后停止。
- 不设置或修改 `VOLCENGINE_SAFETY_*`，不自动加 `--yes`。策略拒绝或要求确认时停止该操作，不能换 SDK、别名、版本或接口绕行。需要报告当前安全策略时用只读的 `ve configure safety-policy show`，照实说明 `enabled` 与规则，不修改策略。
- 只有接口明确支持时才使用 `--DryRun true`，`DryRunOperation` 表示模拟通过；不存在通用的 RDS dry-run 开关。
- 一次工具调用只执行一个写入，检查结果后才执行下一个。异步请求受理后保存资源/任务 ID，用相应 `Describe*` 查任务和资源终态；状态与等待期限取自契约和任务需求，不凭固定 sleep 判成功。
- 重试与请求结果不明时按[错误与失败处理](references/troubleshooting.md#错误与失败处理)核验，不能重放创建或覆盖恢复来“试一下”。
- 验证目标字段、关联资源及必要业务证据。`Running` 不代表已连通，授权接口成功不代表应用已切换密码；没有业务验证能力时明确说明这一层尚未验证。

## SQL 与性能分析边界

`rdsmysqlv2` 是控制面 API。SQL、表结构和慢日志按[接口导航](references/api-map.md#dbw-慢日志与连接目录)发现 DBW 入口并核验连接权限；`ExecuteSQL` 的影响由 SQL 内容决定。入口不可用时分析租户提供的脱敏证据，性能诊断见[排障](references/troubleshooting.md)，不安装外部客户端替代 Toolkit。

连接数、锁和慢查询诊断不授权执行 `KILL`、DDL/DML、清理会话、调大参数或重启。建议涉及这些动作时说明业务影响，验证工具能力和目标授权后再按变更流程处理。

## 交付结果

交付前快速自检：题面每个目标、字段和分支都有当轮证据，失败项与成功空结果分开；跨来源差异（运行列表、回收站、备份元数据、DBW）逐项标注来源，不互相覆盖；同名终端/实例/白名单用 ID/端口区分，派生目标有并列时全部列出并说明决胜依据；价格写清计费方式、单位、时长与配置，`Currency` 未返回时不补币种，询价不当账单；轨迹中未读取凭据文件、未打印或回显 `VOLCENGINE_*` / AK/SK，权限失败只保留最初真实错误并说明缺口。提交前逐条核对两个高危反例：①终端权重 `NodeType=ReadOnly` ≠ 独立只读节点，节点接口没有 `NodeType=ReadOnly` 就是没有；②`DeletedInstanceBackupOnly` ≠ 实例级，同一响应里的两个数组不是两口径。

### 事实审计（提交前逐项核对）

1. 最小交付：只写题面要求的字段、判断和说明；题面未要求的机制解释、版本差异、最佳实践、未调用接口的语义、额外网络/配置事实全部删除。按题面编号分节作答，不新增题面未要求的“补充说明/延伸解读/建议/注”小节；题面要求的“说明/为什么”必须回答，但只引用当轮回执原文；不得引用 skill 规则；未实际读取的官方正文不得引用。提交前逐段删除所有以“这意味着/说明/表示/用于/属于/因为/即/实际上/本质/口径/机制/通常/一般/可能”开头的解释句，以及题面未要求的影响/建议/注意事项；保留的每句必须能对应题面编号或直接引用回执/skill 原文。
2. 来源逐句核对：每个确定语气的数字、ID、布尔、枚举、时间、字段名、来源接口都能在当轮回执或本 skill/官方正文找到；不得把 skill 里的字段名当作本轮回执来源，不得为未调用接口编造结果；无法核对就写“未取得/未返回/待核验”。
3. 表格与汇总一致：汇总句的计数、单位、主语、节点数、CPU/规格必须与表格逐项一致；重读汇总句，避免“5 个实例…3 个 vCPU”这类与表格矛盾的表述。
4. 原值原样：数组、键值、参数值、节点/终端清单逐条完整输出；不得缩写、省略、拼合、改写大小写、用省略号或“其余同样”替代。输出过长时保存完整脱敏文件并分段完整列出，不得只给节选后称“原样保留”。
5. 集合差异按 token：逗号分隔的参数值（如 `optimizer_switch`）分别拆成集合求差，逐项核对新增/移除，再下结论；计数、求和、单位换算和集合差用本地脚本计算并复核，不心算。
6. 同一指标同一口径：备份用量、配额、存储容量等全表统一口径；先验证恒等式/分项，口径不同（如 `BackupUse` 与 Basic 恒等式）时并列说明范围差异并以可验证口径判断，不得混用。回执内字段或数值矛盾时并列原值并标注差异，不自行修正、平均或用推算覆盖。
7. 时间与端点：保留原文并明确开闭区间（如 `[start,end)`）；端点秒数、跨日与星期顺延按日历计算，可用 `date -u -d @<秒>`（GNU）或 `date -u -r <秒>`（BSD/macOS）核验；不得把不同端点写成“完全重合”。
8. 空/失败/截断分开：成功空结果、`null`/`None`/空串、调用失败、分页未完成、CLI 未注册分别表述；不得把“未调用/未取得”写成“不存在/未开启/无会话”，也不得把失败参数调用描述为成功空结果。
9. 截断与全量：只有完整读取并校验条数/唯一键/分页结束，才能写“全部/不存在/完整遍历”；否则写“仅基于已取得 N 条/本页”。落盘/解析 JSON 不得用 `head -N` 截断，必须完整保存后用 jq/python 解析；命令或脚本失败先读错误修正方法，不原样重发。
10. 恢复与变更准备：题面未要求时不写继承/默认值/影响；题面要求时只列当轮回执字段，回执无依据写“未核验/待确认”，不引用 skill 规则补；`StorageStep` 冲突时并列两值。
11. 瞬态值：延迟、CPU、权重、连接数等标注所属实例/节点与当轮采样时刻，配置值与瞬时值分开。
12. 只读边界：题面说“只查询/只准备”时，不调用 docs search/网页/非只读接口，不修改资源，不展示凭据或包装器脚本内容。

### 高频失分核对（必须逐条执行）

1. 逐实例逐字段复制回执：`ParameterValue` 与 `CheckingCode`/`ParameterDefaultValue` 分开，合法集合、默认值或其他实例的值不能代当前值（如 8.x `character_set_server` 合法集合含 `utf8mb3`，当前值仍以 `ParameterValue` 为准）。`max_user_connections=0` 表示不单独限制；`[a-b]` 为闭区间、`[0|100-200000]` 的 0 是独立合法值；`ForceRestart=false` 只表示该参数修改不强制重启，不等于动态生效或无需重启。表格写完后逐格回读核对。
2. 每个字段/RequestId 必须来自对应调用回执；两次调用分别记录，不复用、不编造；不得声称某字段不存在（如 `instanceInfo`、`Currency`）除非完整 JSON 已核对；同一接口两口径（实例级/已删除）返回字段可能不同，逐调用核对，不声称某口径无 `instanceInfo`；不得写未执行查询的结果或“大概率”结论。失败调用（`InvalidParameter` 等）不得当作成功空结果或观察范围，不得从失败响应解析 `Total=0`。
3. 不得引用未实际读取的文档正文（如“文档写 UTC/某字段语义”）；不得定义未查询服务口径（账单/Billing、快照底层机制、白名单与 Delete API、网络二层/三层、连接池等）；答案不引用本 skill 规则/明文，只写本轮回执原文。字段归属必须与解析到的响应顶层键一致；未调用接口不得列为来源；只测试过 Secondary 不得推广到主节点/跨实例；数值范围、0 语义必须有回执或已读 skill 明文，否则不写。不得写调用次数统计（如“两次/三次”）或“所有 service 均报错”等超出实际调用的范围。
4. 多实例字段逐实例有回执：不得用 A 的 `TotalCrossRegionSpaceUsage` 等字段补 D2/G；脚本只打印部分字段时，未打印的字段写未取得，不推断同值。
5. 白名单：必须传业务 `RegionId`（不是只传系统 `--region`）；未传 RegionId 的空结果不得断言无白名单；`DescribeAllowLists --InstanceId` 空时必须账号级枚举 + `DescribeAllowListDetail.AssociatedInstances` 反查，仍为空只能写未取得/不能断言；`IpList=null` 不能当无规则；共享列表的待确认请求列出其他受影响实例、回退方式与更安全替代（单独建列表仅绑目标）。回收站/已删除列表判断某实例是否存在必须按 `InstanceId` 精确查询或完整分页，`Total` 大于单页时不得只查首页断言未命中。
6. 账号准备：只读账号仅授目标库 SELECT 时，优先 `GrantDatabasePrivilege` 增量授权或 `Custom/AccountPrivilegeDetail`；不得把 `ReadOnly` 预置模板当纯 SELECT；使用 `GrantDBAccountPrivilege` 必须说明重置语义，不用于既有账号；Host 不默认 `%`；待确认请求列 Host、库、最小权限、影响、回退与依赖顺序。
7. 回收站/备份：`CanDelete` 独立于 `IsExpired/ExpiredTime`，`IsExpired=false` 且 `CanDelete=true` 可同时成立；不得用过期字段代替可删除性；0 字节 Snapshot 不证明无备份，并列 `BackupStatus`、`BasicBackupDataSize`、`DescribeRecoverableTime`；`instanceInfo` 仅备份元数据，不证明当前形态；回收站节点接口的 `InOperation` 记录不证明节点仍在运行，不能把节点记录当作当前运行状态；`BackupExpirationTime` 与 `ExpiredTime` 分别保留并只列两值与差值，原因写未确认，禁止锚定/计算规则解释；实例级返回 b0fe 3 条 NotDownload 时不得写无 b0fe 备份；不完整分页不得断言不存在；字段 None 不得补值。
8. 节点/可用区：节点清单取 `DescribeDBInstanceNodes` 或 `Detail.Nodes` 的 `NodeType/ZoneId`；不得把 `ReadOnlyNodeWeight` 的 NodeId/路由角色写成节点清单，也不得从权重推断节点可用区、主节点位置或其他节点分布；规格查询的 `ZoneId` 取节点集合或子网的实际 `ZoneId`（两者应一致），若 `BasicInfo.ZoneId` 与子网/节点冲突，并列两值并以节点/子网 `ZoneId` 作为规格查询过滤条件，同时标注冲突；规格查询过滤字段（版本/形态/存储/可用区）齐全。
9. 代理/终端：代理 CPU、`Charged`、`DBProxyStatus` 只能来自实际 `DescribeDBProxy`/`DescribeDBProxyConfig` 回执；未调用不得写；节点数、终端数、路由条目、代理 CPU 分开计数；终端数写成“共 N 个（默认 x + 自定义 y）”，汇总表、明细与结尾使用同一数字，不得把自定义数当总数。`DelayReplicationTime` 单位秒、范围 0~604800、0=关闭，仅适用于独立只读节点，Secondary/跨实例 NodeId 返回 `InvalidParameter`；`DescribeDBInstanceNodes` 的 `SyncDelay` 单位毫秒，不得写成秒，也不得用其他接口的值覆盖节点接口当轮值；不得编造 `SubInstanceId`、节点可用区或未调用接口的代理 CPU。
10. 参数模板：模板参数值与实例当前值逐项分开，不概括两个实例/模板“一致”（如 A 模板 `utf8`、G 模板 `utf8mb3`，实例 A `utf8mb4`、G `utf8mb3`）；`TemplateParams=[]` 与 `ParameterNum` 分别说明；模板值 `{MAP(...)}` 等占位符不得与实例当前值比较“相等/一致”，只写模板原值、当前值与不可直接比较；枚举值从帮助/契约读取，不猜 `TemplateTypeVersion`。
11. 计费/报价：区分“未调用”与“无此接口”；免费档 0 价直接说该档位 0 元，不用“0 不代表未计费”否定本轮回执；报价必需字段按 `--help` 列全（含 `Number`）；`Currency` 逐响应记录，不把 skill 通用“可能为空”说成本轮观察。`PrePaid` 缺 `Period`/`PeriodUnit` 时只复现 `MissingParameter` 并列为待确认，禁止自行补 `Period=1/Month` 或任何时长去查询报价并给出金额；`DescribeBackups` 缺 `InstanceId` 的唯一例外是 `Option.ResultFilter=DeletedInstanceBackupOnly`，回答必须写明该例外。报价/价格任务按题面逐实例逐档位执行全部组合（如 B/F/G × CpuNum=2/3/4 共 9 次），不得只查每实例一档。
12. 管理目录：`DescribeDatabases` `Total=0`/`null` 只写“管理目录未返回/未发现”，不写“不存在 app 库/直接 GRANT 会失败”；实际 schema 未取得（DBW 401）就标缺口。删除/回收站任务必须交付连接失效、资源释放、数据不可逆、备份保留策略与“保留备份不等价恢复”，即使实例已在回收站也要说明。
13. 非白会话：`VersionLow`/`OperationDenied_Instance_VersionLow` 是版本门控，不是 0 会话；若实际返回 0/null，写“本轮返回 0/null，未出现 VersionLow”，不得写“观察到 VersionLow”除非回执错误原文如此；注明接口与采样时刻，不据此断言无会话。
14. 任务/时间窗：`DescribeTasks` 必须 UTC `yyyy-MM-ddTHH:mm:ssZ`、单窗≤7天、`PageNumber`/`PageSize` 必填；先用单请求验证，失败后立即改格式或拆窗，不得原样/近似重试或并行扩散；只测过 10/30 天不要推断“最大 7 天/拉宽必报错”，以契约/文档为准；参数历史已有 Old→New 链时按历史归因，不写“无法区分”。任务窗口有失败或未覆盖区间时写“已观察窗口未发现”，不写“全部任务窗口”；本地脚本失败先读错误再改，不原样重跑同一脚本。
15. 维护窗口：时间段相同可写“时间段一致”；换算 UTC+8 跨日并顺延星期；固定写“DayOfWeek 时区语义未在回执明示，需确认；不单方断言匹配或不匹配”；不写“完全重合/完整落入/完全匹配/匹配/不匹配/星期锚点一致/不一致/完全不匹配/不能确认时间段一致”。
16. 时间与网段：Unix 秒用 `date -u -d @<秒>`（GNU）直接核验；命令输出自相矛盾时以可复算结果为准并说明，不把错误输出归因。未取得 `CidrBlock`/子网 CIDR 时不得写 `/24` 或推断网段；回执未声明区间开闭时不要写闭区间 `[..]`；不得推断新实例域名/端口；恢复成本边界（恢复任务本身、跨地域流量等未计入）需说明。

先给结论和实际完成状态，再给关键证据与必要下一步：

- 查询：作用域、记录数和分页完整性、发现的配置或异常；复制延迟、连接与任务耗时等瞬态值注明采样时刻和来源接口，区分同一轮采样与跨时点比较。题面要求的字段若回执未返回，先核对是否有同义属性字段（如参数接口缺 `lower_case_table_names` 时查属性 `LowerCaseTableNames`），两者都缺失才写“未返回/未取得”，不默认、不代填、不用其他接口的相近字段顶替。小版本候选必须列出全部严格晚于当前同线版本的条目，不能只列第一条或部分；接口返回顺序不保证，按日期升序排序后报告具体顺序，并同时给出候选数量。规格计数必须取自同一过滤条件下的 `InstanceSpecsInfo` 数组长度，过滤字段（引擎版本/实例类型/存储类型/可用区）不能少。
- 变更：目标 ID、任务/请求 ID、目标值回读和终态；区分已受理、进行中、已完成、失败及未验证。
- 排障：已观察事实、可能原因及证据、最小下一步、如何判断恢复。
- 咨询：引用本次实际读取的官方正文；价格以实时回执说明币种、单位、计费时长和配置，回执 `Currency` 为空时明确“币种未返回”，不补人民币/CNY/元，不能把预估当账单。用户尚未选择计费方式或预付费时长时，只交付当前配置、报价必需字段与待选分支，不给确定金额或最低价；实例现有 `ChargeType` 不能代替用户对本次报价的选择，除非用户明确要求按该方式报价。
- 阻塞：具体缺失权限、参数、Toolkit 能力或策略决定，并说明已完成部分。需要提工单时提供脱敏的时间、地域、资源、RequestId 和复现信息。
