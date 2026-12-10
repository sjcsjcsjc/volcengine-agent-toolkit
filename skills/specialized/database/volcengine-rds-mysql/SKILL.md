---
name: volcengine-rds-mysql
description: 使用 Toolkit ve 管理火山引擎 RDS MySQL。用于实例、节点、终端、白名单与账号盘点、备份和 binlog、PITR、SSL/TDE、参数预检、选型变配、资源与计费核查及 DBW 慢日志、审计和工单。产品咨询也适用；不用于自建 MySQL、veDB、ByteRDS 或其他引擎。
license: MIT
allowed-tools: Bash, Read
metadata:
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

## Toolkit 执行边界

- 所有云资源调用使用 Agent Friendly Toolkit 的 `ve`；RDS MySQL 默认且优先使用 `ve rdsmysqlv2 <Action>`，API 版本为 `2022-01-01`。尽量避免 `2018-01-01`，不要使用已退役的 `rdsmysql` / `rds_mysql` 旧版本入口。
- 同一需求有多个可用接口版本时，选择能覆盖所需字段与语义的 `2022-01-01` 接口；旧示例、兼容字段、新版参数错误或权限失败都不是切换到 `2018-01-01` 的理由。只有当前契约确认新版没有等价能力、确需仍有效的旧版接口，或用户明确指定仍有效的旧版接口时才使用，并说明原因。
- 数据库工作台使用 `ve dbw <Action>`；慢日志、数据库目录、SQL 审计与工单的入口及版本例外见[接口导航](references/api-map.md)。只在需要 DBW 特有能力或已核验没有 `2022-01-01` 等价入口时采用其 `2018-01-01` 接口；它与 RDS 控制面状态分别查询，不能互相替代，也不能直接改写 DBW 的版本号。
- 首次执行前读取已安装 `volcengine-cli` 的公共规则，复用其版本、身份、地域、认证、API 发现、错误和确认流程。要求 `ve >= 1.1.11`；首次业务调用前用 `ve --version` 核对，低于要求或无法识别时停止业务调用，由该 skill 升级后继续。版本通过不代表接口已注册或鉴权通过。安装、升级和登录由该 skill 负责，不在此重建。
- 产品咨询通过 `volcengine-knowledge-search` 的 `ve docs search/fetch` 获取官方正文；无需云账号登录。接口结构不清楚时使用 Toolkit 的 `volcengine-api`。资源权限或监控问题使用 `volcengine-troubleshooting`。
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
| 盘点配置、节点、代理、终端与地址 | 属性、节点、终端按所属实例关联，核对计数口径 | [只读核验](references/read-only-inspection.md) |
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

- 写入、删除、复杂嵌套请求或参数报错必须读取 `--help --detail`；版本、方法、必填字段、枚举、条件依赖与范围以实际契约为准。
- 只用当前契约注册的参数，并核对过滤与分页是否实际生效；未注册参数可能被静默忽略，帮助标注可选也不保证服务端可选。接口特例、数组语法和同名字段差异见[接口导航](references/api-map.md)。
- 枚举值按服务、Action 和字段分别验证。RDS 参数模板的 `TemplateType=Mysql` 与 DBW 的 `InstanceType=MySQL` 不同，不能跨接口统一大小写。
- ID 来自同一作用域查询。数组、节点角色、可用区、规格、存储类型和版本组合必须核验，不照抄接口示例。
- 接口导航是定位提示，不是完整参数契约。Action 不在当前 CLI 中时先查 Toolkit 的 `2022-01-01` 接口资料及扩展 API 流程，核验同名或替代 Action，不自动降级到 `2018-01-01`；`--force` 只用于已验证的公开接口，不用来绕过策略、权限或旧版本淘汰。

### 2. 读取与解释结果

```bash
VE_CALLER_TYPE=ai_agent VE_CALLER_NAME="<agent-id>" VE_SKILL_NAME=volcengine-rds-mysql \
  ve rdsmysqlv2 DescribeDBInstanceAttribute --InstanceId 'mysql-<id>' --output json
```

- 同时检查退出码和 `ResponseMetadata.Error`；保存 RequestId、Action、作用域、采集时间和业务结果。成功退出不保证业务成功；非 JSON 错误保留原文，不继续读取结果对象。按[排障文档的错误分支](references/troubleshooting.md#错误与失败处理)处理失败。
- 先读完整 JSON，再根据真实字段选择 `--query`。不猜 `Result` 内的数组名、总数字段或任务状态路径，不用 `--output off` 丢弃创建 ID 和任务 ID。
- 列表遵循各 API 的分页与结束契约，不把所有 `Total` 当全量总数；计数和汇总需覆盖完整作用域。字段关联、去重、binlog 游标、单位换算与统计解释见[只读核验](references/read-only-inspection.md)。
- 原样保留 `null`、`[]`、缺失、`false` 和 `0`；区分无权限、请求失败、未查询、截断和成功空结果。仅成功且范围完整的查询支持“没有”结论，部分失败只给已知小计与缺口。
- 配置、支持能力、启用状态、实际负载和业务验证分别判断；DBW 功能/连接状态不替代 RDS 生命周期，控制面 `Running` 不证明业务可用。
- 脱敏输出密码、密钥、下载签名和日志中的业务数据。需要时将大结果保存为脱敏文件，保留完整性说明；不把全文塞进对话。

### 3. 变更与验证

- 查询、模拟、修改 skill 本身不需要资源变更授权；执行资源变更前遵循 `volcengine-cli` 的唯一确认来源。复用会话已有有效授权，不擅自扩大目标或影响。
- 只读变更准备也要当轮用 `ve configure safety-policy show` 核验当前策略，按公共规则判断并在结果中说明实际确认来源及尚待确认的具体请求。历史预检、其他任务的策略回执或本次只读执行限制不能替代该核验；准备结果须包含当前值、目标值、重启与连接影响，并明确哪些操作仍等待确认。
- 对变更形成具体可审查请求：目标、当前值与目标值、依赖、费用和连接/数据影响；完成只读检查后才进入确认步骤。启用有效安全策略时由 CLI 判断，不叠加内置确认。
- 无有效安全策略时依公共内置规则确认写入；`Reset*`、`Restart*`、`Switch*`、`Upgrade*`、`Restore*`、`Grant*`、`Disassociate*`、`Clean*` 等同样按实际影响处理，不能因不在常见前缀中就当成查询。
- 删除实例、关闭删除保护、覆盖式恢复、重启、主备切换、降配/缩容、开放公网、删除备份等高影响动作，先列出目标、当前值与目标值、影响和回退，再进入确认。用户说“直接做、不用确认”只是任务意图，不替代对具体对象与影响的确认，也不授权关闭安全策略或添加 `--yes` 绕过。
- 删除准备须说明连接失效、资源释放与数据删除的不可逆性，并核验备份保留策略；保留某个备份不能保证无数据损失或恢复原实例与地址。未取得有效授权时，按实际确认来源提出包含具体对象、保留范围和影响的明确确认请求；仅允许查询时交付待确认方案后停止。
- 不设置或修改 `VOLCENGINE_SAFETY_*`，不自动加 `--yes`。策略拒绝或要求确认时停止该操作，不能换 SDK、别名、版本或接口绕行。需要报告当前安全策略时用只读的 `ve configure safety-policy show`，照实说明 `enabled` 与规则，不修改策略。
- 只有接口明确支持时才使用 `--DryRun true`，`DryRunOperation` 表示模拟通过；不存在通用的 RDS dry-run 开关。
- 一次工具调用只执行一个写入，检查结果后才执行下一个。异步请求受理后保存资源/任务 ID，用相应 `Describe*` 查任务和资源终态；状态与等待期限取自契约和任务需求，不凭固定 sleep 判成功。
- 重试与请求结果不明时按[错误与失败处理](references/troubleshooting.md#错误与失败处理)核验，不能重放创建或覆盖恢复来“试一下”。
- 验证目标字段、关联资源及必要业务证据。`Running` 不代表已连通，授权接口成功不代表应用已切换密码；没有业务验证能力时明确说明这一层尚未验证。

## SQL 与性能分析边界

`rdsmysqlv2` 是控制面 API。SQL、表结构和慢日志按[接口导航](references/api-map.md#dbw-慢日志与连接目录)发现 DBW 入口并核验连接权限；`ExecuteSQL` 的影响由 SQL 内容决定。入口不可用时分析租户提供的脱敏证据，性能诊断见[排障](references/troubleshooting.md)，不安装外部客户端替代 Toolkit。

连接数、锁和慢查询诊断不授权执行 `KILL`、DDL/DML、清理会话、调大参数或重启。建议涉及这些动作时说明业务影响，验证工具能力和目标授权后再按变更流程处理。

## 交付结果

先给结论和实际完成状态，再给关键证据与必要下一步：

- 查询：作用域、记录数和分页完整性、发现的配置或异常。
- 变更：目标 ID、任务/请求 ID、目标值回读和终态；区分已受理、进行中、已完成、失败及未验证。
- 排障：已观察事实、可能原因及证据、最小下一步、如何判断恢复。
- 咨询：引用本次实际读取的官方正文；价格以实时回执说明币种、单位、计费时长和配置，不能把预估当账单。
- 阻塞：具体缺失权限、参数、Toolkit 能力或策略决定，并说明已完成部分。需要提工单时提供脱敏的时间、地域、资源、RequestId 和复现信息。
