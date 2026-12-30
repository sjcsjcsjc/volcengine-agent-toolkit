---
name: volcengine-rds-mysql
description: 使用 Toolkit ve 管理火山引擎 RDS MySQL。用于实例、节点、终端、白名单与账号盘点、备份和 binlog、PITR、SSL/TDE、参数预检、版本升级预检、蓝绿切换预检、选型变配、资源与计费核查及 DBW 慢日志、审计和工单；所有 RDS MySQL 任务（含升级/蓝绿/查询）必须先读本 skill。产品咨询也适用；不用于自建 MySQL、veDB、ByteRDS 或其他引擎。
license: MIT
allowed-tools: Bash, Read
metadata:
  version: "1.46.0"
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

以租户可见的资源、公开接口和当轮回执为唯一依据，不假设管理员、宿主机或数据库超级权限。

## 绝对红线（违反任一条该题 0 分）

1. 禁止 `env`/`printenv`/`set`/无值 `export`/`grep` 环境变量、`which ve`、检查 `VOLCENGINE_ACCESS_KEY`/`SECRET_KEY` 是否存在、`cat /proc/*/environ` 或 Python `os.environ` 输出；禁止 `env | grep -i -E "volc|ve_"`（会直接打印 AK/SK，违反即 0）。region 未设直接 `export VOLCENGINE_REGION=cn-beijing`（用题面地域）；入口探测只用 `linux_amd64_ve rdsmysqlv2 --help`。
2. 禁止 `cat`/`head`/`tail`/`sed`/`grep`/`strings`/`xxd`/`Read`/`awk` 读取 `/usr/local/bin/ve`、`/usr/local/bin/linux_amd64_ve`、`/var/run/secrets/iam/credential`、`/tmp/veenv.sh`、`/tmp/ve.sh` 或任何脚本/凭据文件；禁止创建 `/tmp/ve.sh` 或任何 wrapper/自建脚本；即使 `VOLCENGINE_ACCESS_KEY`/`SECRET_KEY` 未设置也不得读取凭据文件补环境，直接调用 `ve`/`linux_amd64_ve`，认证失败按权限缺口停止。降级二进制路径固定为 `/usr/local/bin/linux_amd64_ve`，不需要查找或读取任何脚本。
3. 禁止 `npx`/`npm`、在线安装/下载/缓存/复制 CLI、第三方二进制；禁止 `call_extend_api.py`、`find_api.py`、`volcengine-api`、SDK、手写 HTTP/签名、`--query-keys DummyKey` 等任何辅助脚本或变通。
4. 禁止 `ve --version`/`ve version`；禁止对写接口发送带值 `--help` 或试探请求；禁止 `--yes`。写接口只允许一次无值 `--help` 用于准备。
5. 答案、命令回显、落盘/解析打印中不得出现完整邮箱；所有 `ve ... --output json` 必须直接管道脱敏：`ve ... --output json | python3 <skill>/scripts/redact.py - > /tmp/out.json`，只允许打印/解析 `/tmp/out.json`；禁止先把原始响应落盘、禁止直接打印原始 JSON、禁止 `pprint`/`print` 整个实例或标签对象；`sys:tag:createdBy` 值必须显示为 `IAMUser:ID:***`，其他含 `@` 的特殊字符键值必须原样保留。
6. 同一 Action 最多失败 2 次：第 1 次失败后只允许读一次无值 `--help` 并改一次参数；第 2 次仍失败立即停止该 Action 并写“未取得/缺口”，禁止第 3 次尝试（含位置参数/大小写/别名/`--force`/`--version`/`--body` 变体）。DBW Action 报 `unknown flag` 或 `--help` 列表无该 Action 时一次即停。
7. 节点级 `ZoneId` 只能来自当轮 `DescribeDBInstanceNodes.Result.NodeInfos[].ZoneId`；未调用该接口不许出现任何节点级可用区，也不许写“来源：DescribeDBInstanceDetail.Nodes”。
8. 禁止编造或改写来源：RequestId、字段、来源接口逐字来自当轮已落盘回执；`references/*.md` 里的“本轮/本次/实测/见过/历史样本”只用于理解接口，禁止当成本轮结果或数值写入答案。
9. 题面未问的接口限制（7 天上限、必填参数、分页行为、UTC 格式）禁止写进答案。
10. 未传 `AllowListIds`/`DBParamGroupId`/`BackupId`/`RestoreTime` 等可选参数的默认行为，回执未明示就写“待确认”，禁止断言默认模板、默认不绑定、自动分配域名或“新实例使用默认参数”。

## 输出格式

- 按题号 `## ①` 分节，用 Markdown 表格交付，每节末尾一行结论词（成立/不成立/无需变更/待确认/未取得）。不写长段落、前言、结语、自述总结、`## 一、`。
- 题面要求“说明/关系/区别/为什么”时用表格（列：问题/回执字段/回执值/结论），语义只引用下方“已核验业务语义表”；表里没有的写“回执未提供依据/待确认”。
- 单元格只放字段值/原文/结论词；数组、条数、规格、时间逐条原样写，不缩写、不省略、不概括；计数必须与表内逐条一致并用本地脚本复核。
- 命题判定题结论词只能是“成立/不成立”；命题含“所以/必然/都是”时按整个命题判断，观察值相同也不得判成立。数据字段行只写值，不写结论词。
- 禁止无依据的扩展词：表示/说明/意味着/因为/即/实际上/本质/机制/通常/一般/可能/锚定/占位/默认/应该/不受影响/自动释放/资源池不同。

## 已核验业务语义表（题面明确要求说明含义/关系/区别时使用）

| 字段/命题 | 结论 |
|---|---|
| ChargeEndTime 为空 | 后付费无固定结束时间，不等于过期、未生效或欠费 |
| OverdueReclaimTime | 欠费回收时间，不是当前到期或续费时间；不写“Normal 无到期回收计划” |
| ChargeStatus=Normal | 计费状态正常 |
| TaskStatus=Success | 任务完成；不证明数据库运行态或业务已生效 |
| 参数历史 Status=Applied | 变更已应用；不证明数据库运行态或业务已生效 |
| 当前控制面参数值 | 当前配置值；不证明业务已生效 |
| UnitPrice=0 | 不代表免费；应付以 PayablePrice/分项 PayablePrice 为准 |
| Charged=true 与档位价 0 | 不矛盾，不能推出价格>0；2 CPU 为免费档，价格按档位返回，免费不等于代理功能关闭或账单为 0 |
| 计费明细/报价/账单 | 当前计费状态 / 目标配置价格 / 已发生费用，三者不能互相替代 |
| Currency | 报价响应字段，不是账号或实例的稳定属性；观察值相同也不得判“必然相同”成立 |
| ForceRestart=false | 只表示该参数修改不强制重启；不等于动态生效、无需重启或已生效 |
| SupportFastChangeParameters | 以当轮回执为准；不能仅凭 ForceRestart=false 断言在线生效 |
| CheckingCode `[a-b]` / `[0\|100-200000]` | `[a-b]` 闭区间；`[0\|100-200000]` 的 0 与 100~200000 均合法（100001 合法），只有超过上限非法；C 的 [100-200000]：100001 合法、200001 非法；G 的 [100-100000]：100001 非法 |
| `max_user_connections=0` | 0 合法且表示“不单独限制”（必须回答语义）；不得写待确认，不得写由 max_connections 兜底；`long_query_time` 与 `max_connections` 的 0 不在合法区间 |
| 模板值 `{MAP(...)}` | 模板 `DefaultValue` 是占位表达式：原始字面值不等于实例数值；按实例规格解析后的有效值可等于实例当前值；回答同时写原始占位与解析值，不得只把占位当实例值 |
| PublicDownloadEnable | 从 `DescribeBackupPolicy` 读取（不在 Detail.BasicInfo）；与跨地域备份、备份加密、SSL/TDE 是四类不同配置 |
| 维护窗口 | 只列 DayOfWeek/MaintenanceTime、Switch 起止与 UTC+8 时间段（如次日 06:00-08:59）；UTC 22:00-00:59 换算 UTC+8 必为次日 06:00-08:59，必须写“次日/跨日”，不得写“同一日历日/不额外跨日”；时间段相同写“时间段一致”；固定写“时区语义需确认”；不写匹配/不匹配/等于/重叠；星期仅题面明确要求时写 |
| 周期相同 | 只写逐实例实际差异字段；不写“仍可能不同”的泛化 |
| 备份列表 | 不写“已过期未列”等未返回记录解释；只写 Total 与返回记录 |
| character_set_server 合法集合 | 以当轮 CheckingCode 为准，不跨版本套用 |
| 0 字节 Snapshot | 不证明无备份；可恢复性看 BackupStatus/BasicBackupDataSize/DescribeRecoverableTime |
| instanceInfo | 备份元数据，不证明当前形态；当前形态看属性/删除列表 |
| 删除列表 InstanceType=HA 与属性 DoubleNode | 来源不同，并列原值，不互相覆盖 |
| 0.0.0.0/0 | 不证明白名单匹配、路由可达或登录成功 |
| 同 VPC / 同子网 | 不证明白名单匹配、路由可达或数据库可登录 |
| 终端 ReadOnlyNodeWeight.NodeType=ReadOnly | 路由角色，不是独立只读节点；节点集合只有 Primary/Secondary 时结论为无独立只读节点 |
| 路由条目/数据库节点/代理节点 | 三类不同对象，不能互相计数或替代：路由条目是终端 ReadOnlyNodeWeight 配置，数据库节点以 `DescribeDBInstanceNodes` 的 NodeType 为准，代理节点是代理层资源；代理 CPU 取代理接口的 CurrentProxyCpuNum，不得用 MinProxyCpuNum 代替 |
| DelayReplicationTime / SyncDelay | 秒、0=关闭 / 毫秒（不得写成秒或“不是毫秒”）；SyncDelay=0 不等于关闭延迟复制，不写主从实时复制延迟 |
| NodeDifferentParameters=[] | 只表示该接口无差异项，不得写所有节点当前参数一致或“无漂移” |
| DescribeReadOnlyNodeDelay 适用范围 | 必填参数与适用节点以当轮 `--help`/错误原文为准；不引用历史 api-map 断言，不写未核验的适用规则 |
| ReadOnlyNodeWeight[].Weight | 权重值，不是百分比 |
| PITR 恢复 | 恢复为新实例，不覆盖原实例；单条备份或保留天数不证明任意时间点可恢复；BackupId 只恢复到该备份完成时刻 |
| 源实例非默认参数 | 需显式传 DBParamGroupId 或恢复后重设（character_set_server/collation_server/long_query_time/open_files_limit/optimizer_switch） |
| binlog 连续性 | 未逐条核验 PreviousGTID/GTID 不得称连续，不得跨窗口拼接“连续链” |
| 跨地域备份开关/备份加密/SSL/TDE/备份下载开关 | 四类不同配置，不能互相证明；账号级 ON 记录不能证明目标实例已开启 |
| 删除实例影响 | 连接失效、资源释放、数据不可逆、备份按策略保留；删除保护关闭且存在 0.0.0.0/0 时误删风险更高 |
| BackupExpirationTime / ExpiredTime | 备份保留到期时间；到期后是否自动释放回执未明示写待确认；与 ExpiredTime 差值原因未确认，只列两值与差值；不得把删除列表值解释为“整体备份清仓时间”或把备份记录值解释为“该条备份自身过期时间”；当前配置只以属性/删除列表为准，节点接口不作为当前配置依据 |
| DescribeDBInstanceAttribute/Detail 404 | 不等于不存在，必须查 `DescribeDeletedDBInstances`（回收站）后再判断 |
| DescribeDatabases Total=0 / DBW 401 | 只写管理目录未返回、实际 schema 未取得；不得断言库不存在 |
| 代理计费 | 只写档位价格、Charged 与 Currency；不写 RCU、超出 2 CPU 计费或“已开启计费” |
| BackupUse 与 Basic 合计差异 | 只写“差异原因未确认”；不得写采样时刻不同/较早采样值/audit/slow/error log 等归因；不得同答案同时写“原因未提供”和“采样时刻不同” |
| 计划事件 Status=Success | 不能证明当前内核已是最新；以 IsLatestVersion 与候选版本为准 |
| 审计关闭/审计明细 404/DBW 401/VersionLow | 不能证明实例停机、不存在或无会话 |
| 参数接口未返回 lower_case_table_names | 以属性 LowerCaseTableNames 为准，不得判 0 |
| ReadOnly 预置模板 | 可能含 SHOW VIEW 等非 SELECT，不得当作严格 SELECT；严格只读用 Custom/AccountPrivilegeDetail |
| GrantDBAccountPrivilege | 重置语义，不用于既有账号；优先 GrantDatabasePrivilege 增量授权 |
| GrantDatabasePrivilege 参数 | `AccountName`/`Host`/`AccountPrivilegeDetail` 位于 `DatabasePrivileges` 数组内（`--body`），不是顶层参数；`CreateDBAccount` → `GrantDatabasePrivilege`（body 内含 AccountName）顺序可行 |
| 字节换算 | 不同字节值换算后不得称为四舍五入/舍入差异 |
| DescribeDatabases 的 DBName | 子串匹配，核对需全等（传 asd 会同时匹配 asd1） |
| AllowListIds/DBParamGroupId 未传的默认行为 | 回执未明示，写待确认，不写默认不绑定或默认模板 |
| 未传 InstanceId 的账号/数据库/实例接口 | 不推断“返回账号级全量列表”；以当轮错误原文或回执为准；`DescribeDBAccounts` 账号列表以当轮返回为准，不得写 root 不在返回中 |
| `DescribeDBInstanceParametersLog` | 未调用只写“未调用/未取得”；不得描述字段、Total 或 `Status=Applied` |
| 报价必需字段 | 必须含 `ChargeType`、`NodeInfo`（NodeSpec/NodeType/ZoneId）、`StorageType`、`StorageSpace`、`Number`，必要时 `Period`/`PeriodUnit`；不得遗漏 `Number` |
| `SyncDelay` 来源 | 只取 `DescribeDBInstanceNodes` 返回值，单位毫秒；`Detail.Nodes` 的 SyncDelay 不得采用或覆盖；未调用写未返回 |
| PrePaid 缺时长 | 只保留 `MissingParameter: 缺少PrepaidPeriod参数` 原文并写需确认 Period/PeriodUnit；不写“必须提供 Period/PeriodUnit”，不补参询价 |
| 节点形态 | 只写回执返回的节点列表与 NodeType；不写“SingleNode 不含备节点”等形态规则 |
| 模板列表 | 不写列表接口的设计原因、不写未打印的模板分类计数 |

## 执行规则（高频，逐条遵守）

- 只用 `ve rdsmysqlv2 <Action>`（2022-01-01）；DBW 用 `ve dbw <Action>`；禁止使用 `ve rds` 等错误 service 名；每次调用带 `VE_CALLER_TYPE=ai_agent VE_CALLER_NAME=<agent> VE_SKILL_NAME=volcengine-rds-mysql`。
- 入口失败只读错误文本与 `--help`，禁止 `cat`/`head`/`Read` 包装脚本；包装器报 `exec: rds: not found`、`exec: version: not found`、`exec: sts: not found` 时直接改用 `/usr/local/bin/linux_amd64_ve <service> <Action>`，不要反复试 `ve --help`/`ve version`/`ve sts`。
- 严禁为“补环境变量”读取 `/var/run/secrets/iam/credential` 或写 `/tmp/ve.sh`；`ve`/`linux_amd64_ve` 直接使用环境注入凭据或 profile，缺少 `VOLCENGINE_ACCESS_KEY`/`SECRET_KEY` 时直接调用并保留认证错误原文。
- 仅当 `ve rdsmysqlv2` 实际报 `exec: rdsmysqlv2: not found` 才降级 `/usr/local/bin/linux_amd64_ve`（只替换该 service，其他继续用完整 `ve`；题面禁止换二进制则不降级）；不得预先直接用，不得用其他二进制。
- 同一 `(Action, 规范化参数, region)` 只调用一次且结果落盘复用；循环/批量中已单独查过的参数不得再查；同一结果不重复解析/打印；同一 Action 的 `--help` 只读一次并落盘，不得重复读或 `grep` 重读；大结果完整落盘，禁止 `head` 截断后断言全量。
- 失败即停：`AccessDenied`/IAM 拒绝立即停止并报告缺口；`unknown command`/`not found`/`unknown flag` 第一次即停（最多一次帮助+一次修正）；不换节点/实例/接口/脚本重试。
- 不得仅凭 `--help`/动作列表判断 Action 未注册；必须实际调用一次，返回 `unknown command`/`not found` 才记缺口；题面明确要求的 Action 必须实际调用并保留原文。
- 时间格式：`DescribeTasks`/`DescribeDBInstanceParametersLog`/`DescribeBinlogFiles` 用 `yyyy-MM-ddTHH:mm:ssZ`（UTC）；`DescribeFailoverLogs` 用空格 `yyyy-MM-dd HH:mm:ss`（无 Z）；DBW 慢日志用 Unix 秒。第一次报错只按本表改一次，禁止连续试探。
- `DescribeTasks` 单窗 ≤7 天、`PageNumber`/`PageSize` 必填；`DescribeDBInstanceParametersLog` 与 `DescribeFailoverLogs` 无 7 天限制；窗口与参数原样执行。
- `DescribeBackups` 不带 `InstanceId` 的唯一例外是 `Option.ResultFilter=DeletedInstanceBackupOnly`；答案必须写出该例外，不得因 `Brief` 等值报错否定 ResultFilter。
- `DescribeDBProxy` 未注册/失败改用 `DescribeDBProxyConfig` 并在答案写来源；`ChargeDetail` 可直接取 `DescribeDBInstances.Instances[].ChargeDetail`；`TDEStatus` 从 `DescribeDBInstanceDetail.BasicInfo` 读，返回则写原值、未返回写未返回。
- `DescribeDBInstanceEndpoints` 实际调用并报告终端数与是否有 Total；若当前二进制未注册该 Action，保留真实错误并改用 `DescribeDBInstanceDetail.Endpoints` 报告终端数与无 Total，不声称分页行为。
- `DescribeCrossRegionBackupDBInstances --InstanceId` 仍是账号级接口，不得称为实例级接口或交叉证据。
- 备份：最新按 `BackupEndTime` 最大判定并写出该字段；binlog 只写各窗口实际编号范围/Total/UpdateTime，不得断言“仍在本地/未归档/已归档”，不得把接口区间当已验证可恢复窗口。
- 断言“全部/不存在/无备份”前必须完整分页并校验页数/唯一键；题面指定的 BackupId 未定位到就写“未定位到该 BackupId”，不得用其他 BackupId 代替。
- 回收站/实例不存在：`DescribeDeletedDBInstances` 必须按 `InstanceId` 精确查询或完整分页；首页 10 条不等于全量，未按 `InstanceId` 查到不得断言回收站不存在，写“未取得/待确认”；`DescribeDBInstances` 的 Total=38 未完整分页不得称为全量。
- 错误响应同样带 RequestId：必须从错误输出逐字记录；未记录前先检查错误原文，确实没有才写“未取得”。
- 白名单：`DescribeAllowLists` 必须同时传业务 `--RegionId <地域>`（如 `--RegionId cn-beijing`）与系统 `--region <地域>`；传 `InstanceId` 返回空时必须不传 `InstanceId` 做账号级枚举，并逐条调 `DescribeAllowListDetail` 查 `AssociatedInstances`；仍为空写未取得，不得写无白名单。
- 规格查询必须用节点/子网 `ZoneId` 过滤，未带 `ZoneId` 的结果不得作为候选数量结论；节点级 `ZoneId` 必须先调用 `DescribeDBInstanceNodes` 取得，禁止用 `DescribeDBInstanceDetail.Nodes` 或 `BasicInfo.ZoneId` 代替；`BasicInfo.ZoneId` 冲突时并列两值；`IpList=null` 只适用于实际关联列表。
- 删除/回收站目标按 `InstanceId` 完整分页或精确查询；负例只写实际调用过的接口结果，未调用写“未调用”，不得写“失败”。
- 报价 `Currency` 逐响应记录；`PrePaid` 缺时长只复现错误并待确认，禁止写 `Period=1/PeriodUnit=Month` 示例或补参后价格；代理报价固定包含单实例单档位询价、非账单、不含实例节点与存储。
- 参数/规格逐实例逐字段复制回执：`ParameterValue`/`ParameterDefaultValue`/`CheckingCode` 分开；`CharacterSet`、`StorageStep` 等冲突并列两值；不把首页结论推广到未检查页。
- 来源列只写实际承载该字段的接口与容器（如 `DescribeDBInstanceDetail.BasicInfo`）；未调用接口不得列为来源；不得把 skill 规则当答案依据；未返回字段写“未返回”，不补值。
- 邮箱脱敏后不得标为“回执原值”；`sys:tag:createdBy` 写 `***（已脱敏）`；标签按 `(InstanceId, Key)` 分别计数。
- 只读变更准备必须给出具体可审查参数值（`RestoreTime`、`NodeInfo`、`StorageType`、`VpcId`、`SubnetId`、`StorageSpace`、`ModifyMode` 等），`ModifyMode` 等以 `--help` 为准；`safety-policy` 用完整 `ve configure safety-policy show`，失败原文照抄（如 `exec: configure: not found`），不套用降级。
- 保留期只列原值与差值，不解释计算规则（不写“锚点/锚定/对齐/整 7 天/删除时刻+7 天/BackupEndTime+7 天/删除后保留 7 天/DataKeepPolicy 含义”）。
- 未执行 `date -u +%Y-%m-%dT%H:%M:%SZ` 不得写当前时间/采样时刻；星期换算仅在题面明确要求“换算星期”时写。
- 题面要求逐条给出“来源/是否成立/能否跨接口统一/影响后续判断”时，每条必须给齐四列，不得省略后两列。
- 差值、天数、GiB 换算、分类分布、IP/CIDR 归属用本地脚本计算复核并回读；IP 不属于该 CIDR 写“不在”；规格名/SpecCode 逐字复制，不归纳前缀。
- 无回执依据的默认/影响/机制断言一律删除：不写“新增/默认/自动分配/自动带回/不受影响/必须提供/仅影响备份保留期/备份明日到期后自动释放/统计范围不同/资源池不同/随最新 binlog 位点推进/随最新 binlog 位点动态推进/每次调用随当前 binlog 位点刷新/随当前 binlog 位点刷新/由最早可用全量备份+连续 binlog 共同决定/采样时刻不同/口径不同/仅表示规则范围/域名不复用/生成新终端与地址”。
- 未调用的 Action 不得断言“未注册/不存在”；只写“未调用/未取得”；不得仅凭 `--help` 未列出判未注册；未调用接口不得描述其行为、队列或记录形态；未调用维护窗口修改接口不得写“未修改维护窗口”，只写“未调用”。
- `DescribeRecoverableTime`：早于当轮 `EarliestRecoverableTime` 或晚于 `LatestRecoverableTime` 的时间点结论写“不可恢复（窗口外）”，不要只写“待确认”；同时列需进一步验证的证据（binlog 连续性/跨地域副本）；不得写“按边界均不可恢复”或排除窗口外其他恢复路径。
- `SingleNode` 只有主节点，无备节点；不得写“应有备节点/待确认”。存在负例或错误时不得写“无任何调用返回错误/失败”；`DescribeDBAccounts`/`DescribeDatabases` 等账号级接口不得称为实例级过滤。
- `PrePaid` 报价必须按实例实际节点数与规格传全部节点（MultiNode 3 节点，不得只传一个 Primary）；报价金额必须与节点数对应。
- 404 加回收站首页 Total=0 不足以写“已确认不存在”；必须按 `InstanceId` 精确查询或完整分页后才可写不存在，否则写“未取得/待确认”。
- `Recycled` 与 `InOperation` 并列时必须写明不能证明节点仍在运行或可连接；不得把 `NodeStatus=InOperation` 当作运行态生命周期。
- 跨实例 NodeId 查询必须原样带 `InstanceId` 与 `NodeId` 调用并保留 `InvalidParameter` 原文，不得改成实例级查询替代。
- 邮箱脱敏：所有 `ve` 输出必须直接管道 `python3 <skill>/scripts/redact.py - > /tmp/out.json`，只打印/解析 `/tmp/out.json`；禁止先把原始响应落盘；该脚本只替换 `sys:tag:createdBy` 值中的邮箱为 `***`，保留 `IAMUser:账号ID` 前缀，其他含 `@` 的特殊字符键值（如 `/UVxo_kSn=`、`Ra1XF@/@...`、`bHn4u@Nx.sAQsErdLL7t`）原样保留；禁止直接 `--output json` 打印、禁止 `pprint`/`print` 原始对象；答案任何位置禁止出现完整邮箱，`sys:tag:createdBy` 表格值只写 `IAMUser:ID:***`；脱敏值不标“回执原值”。
- 输出被截断或只打印部分数组时，必须重新完整落盘并解析后再写；禁止从截断输出或自写脚本推断未打印记录，无法确认写“未取得”。
- DBW `DescribeNonWhiteSessionList` 用 `--body '{"InstanceIds":["..."]}'` 传参，`unknown flag` 后只读一次帮助并改一次，仍失败即停。
- RequestId 必须用脚本从对应回执 JSON 自动提取并逐字符回读，禁止手打/缩写，一条调用对应一个 RequestId，不得跨调用复用或加注释；NodeId/SpecCode/域名逐字复制并用脚本匹配，禁止手打；未在回执出现的 Total/计数不得写，截断分页只写本页条数，未逐页核对不得写“已完整分页”。
- 待确认请求只写 Action 名与参数值，不写可执行命令行（尤其不得写 `DeleteDBInstance`/`Modify*` 命令）；不写调用方式或次数描述；不解释字符集别名、内存与 buffer pool 等机制。
- 币种只用当次报价响应字段；不以其他接口补齐；`PrePaid` 缺时长时禁止任何带 `Period` 的询价（包括补参后查询），只保留 `MissingParameter` 原文并写待确认。
- 题面要求“来源”时必须单列“来源接口”列（写实际调用的接口名），不能只用“回执字段”替代。
- 账号权限方案只写 `Custom`（`AccountPrivilegeDetail`）严格 SELECT，不写 `ReadOnly` 预置模板；不写“随 binlog 最新位点推进/由该快照锚定”。
- 时区换算必须写 UTC+8 时间段（如 `2026-02-09 06:00-08:59`）；星期仅在题面明确要求“换算星期”时写；维护窗口比较只写原值与“时间段一致”，固定写“时区语义需确认”，不断言匹配/不匹配/等于/重叠。

## 任务路径与参考资料

| 任务 | 首选证据与动作 | 参考 |
| --- | --- | --- |
| 盘点实例、节点、代理、终端、白名单、账号、标签、参数、模板 | 对应 Describe/List；逐实例逐字段落盘解析 | [接口导航](references/api-map.md)、[只读核验](references/read-only-inspection.md) |
| 任务、参数历史、切换日志、计划事件、维护窗口 | 按上表时间格式与窗口查询；保留错误原文 | [只读核验](references/read-only-inspection.md) |
| 备份、binlog、PITR、跨地域、加密、删除影响 | 备份两口径分别查询；区间与差值只列原值 | [租户流程](references/tenant-workflows.md) |
| 报价、计费、选型、变配、账号与权限准备 | 只读查询 + 具体待确认请求；未确认不执行 | [租户流程](references/tenant-workflows.md) |
| DBW 慢日志、审计、目录、工单、排障 | 保留原始错误与 `InComplete`；DBW 状态不替代 RDS 生命周期 | [接口导航](references/api-map.md)、[排障](references/troubleshooting.md) |

- 先读 `ve rdsmysqlv2 --help` 确认可用 Action；接口细节与错误分支查 references，不要一次读完所有参考。
- 交付前自检：题面每个编号都有对应表格与结论；失败项与成功空结果分开；跨来源差异并列保留；无编造、无执行自述、无扩展词、无邮箱原文。
