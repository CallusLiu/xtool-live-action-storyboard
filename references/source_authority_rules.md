# 资料权威规则

这是整个 skill 的底线规则。任何阶段与本文冲突，以本文为准。

## 1. 三档权威

| authority | 来源 | 能证明什么 |
|---|---|---|
| `canonical` | 内部知识库、飞书 Wiki、已验证 SOP、参数表、市场口径文件 | 一切事实：规格、兼容性、步骤、参数、UI、售后判断、安全要求、可/不可声称事项 |
| `official` | xTool 官网、官方 Wiki、官方教程、产品页、软件下载页（域名在白名单内） | 一切事实 |
| `inspiration_only` | 任何外部网页、视频、社区帖子、搜索结果 | 只能证明「别人是怎么拍的」：镜头节奏、教学形式、视觉案例、章节安排 |

优先级：`canonical` > `official` > `inspiration_only`。

### 1.1 xTool 内部知识库检索接口（`xtool_kb_api`）

- 权威 `canonical`。它返回的每个片段自带知识标题、目录路径、片段标题路径、发布版本号，脚本按知识合并成一篇文档，快照里每个片段一节。
- `evidence_excerpt` 直接抄片段原文（`chunk`），`source_ref` 写门户链接或 `xtool-kb://knowledge/<id>`，并在 claim 里带上片段标题路径，方便回查。
- `version_or_date` 用发布版本号 `v<n>`。版本号变了就是内容更新过，旧 claim 要重新核对。
- 片段里的 `[图: xxx]` 占位说明原文有图，文字没说清的部位（接口位置、按键位置）要回门户看图再下结论，或标待确认。
- 返回里带 `degraded` 之类降级标记时，脚本会在备注里提示。降级结果只影响召回质量，不影响权威等级，但要多换几种问法确认没有漏掉更相关的知识。
- 带 `source_url` 的知识是平台从官网等站点采集后治理入库的，仍按 `canonical` 用，因为经过了平台审核发布。
- 接口是「问一句话」而不是「搜关键词」。检索时用完整问题（「LM-Demo 切 3 mm 胶合板用什么参数」），一次查不全就多问几句，不要把关键词堆成一句。
- 接口后面挂着多个知识库（2026-09-23 实测）：`xTool-Support` 收录 support.xtool.com 的英文文章，`xTool 产品帮助中心` 收录 wiki.xtool.cn 的中文教程，另有 `用户服务知识库`、`xTool-DE` 等。**官网文章优先通过接口检索**，它有语义召回；官网白名单抓取只用来取某篇已知地址的完整原文，或补接口没收录的页面。
- 接口结果带 `source_url` 且域名在官网白名单内时，claim 的 `source_ref` 写 `source_url`，方便对外引用；authority 仍按接口来源写 `canonical`。

## 2. 外部来源的硬边界

`inspiration_only` 的资料**不得**用于确认以下任何一项，哪怕它看起来很权威、很详细、和内部说法一致：

- 产品规格、兼容性、参数、功能边界
- 操作步骤、售后判断、故障处理方案
- 软件 UI、版本差异、下载路径
- 安全要求、风险提示

在 manifest 里，这类文档只能支撑 `kind: style_reference` 且 `usable_for: [style_reference]` 的 claim。`validate_research.py` 会拦截违规。

搜索引擎结果页不是官方来源。只有结果里 URL 的域名在白名单内，那个页面才能标 `official`。

## 3. 写 claim 的规则

一条 claim 是「一句可以被一份文档的一段原文证明的话」。

- **具体**：写「3 mm 椴木胶合板切割参数为 100% / 6 mm/s / 1 遍」，不写「切割参数见参数表」。
- **原文摘录不改写**：`evidence_excerpt` 必须是文档原句或原表格行，可截断，不可润色、不可合并两处。
  例外：`inspiration_only` 的外部参考通常没有快照，摘录可以是转述，但要以「（转述）」开头，并且这类 claim 本来就只能描述形式。
- **一条 claim 一个来源**：两份文档都支持同一结论，写两条 claim 或在 `conflict_note` 说明，不要一条 claim 挂两个 doc_id。
- **带版本**：软件、固件、包装清单这类会变的事实，`version_or_date` 必填。文档没写版本就填文档更新时间，并在 claim 里注明「文档未注明版本」。
  `collect_sources.py` 会优先读文档 frontmatter 里的 `version` / `updated` / `date`，都没有才退回文件修改时间并标注「文件修改时间」。看到这个标注就说明版本不可靠，要在 claim 里手工补文档正文里的版本信息。
- **流程类结论必须拆步**：资料本身分步写的（用户指南的 1、2、3，FAQ 的操作列表），结论下面挂 `steps`，编号 `C36.1`、`C36.2`……每步一句话，`excerpt` 抄资料里那一步的原句。不允许把多步合成一句总述就完事。总述留在 `claim` 字段供人快速看。资料标为 Optional 的步骤加 `optional: true`。
  拆步的目的是让分镜引用到步、校验器逐步查漏：镜头引用 `C36.3` 而不是 `C36`，被引用的流程结论里没有镜头的步骤会报错。
- **kind 选对**：
  - `fact` 规格、兼容、功能边界、清单、口径
  - `procedure` 操作或诊断步骤、UI 路径
  - `safety` 风险、禁止事项、停止条件
  - `style_reference` 只描述形式与视觉

## 4. 资料不足时

- 找不到来源的事实，**不写进 claim**，写进 `gaps`：说清缺什么、找谁确认、阻碍哪个阶段。
- 只有间接证据（比如旧版本文档、非本机型文档）时，可以写 claim 但 `status: pending`，`pending_reason` 写清为什么不够。
- 引用 pending claim 的脚本段落和镜头必须在 `pending_items` 里说明，成片前必须解决。
- 不得为了凑齐必确认项而把弱证据标成 confirmed。

## 5. 冲突处理

内部与官方说法不一致：以内部为准，`conflict_note` 记录官方说法与出处，并加一条 gap 提醒相关人核对官网是否过期。
两份内部文档不一致：取更新时间更晚的，`conflict_note` 记录另一份，同时加 gap。

## 6. 软件 UI 类事实的额外要求

软件界面变化最快，也最容易过时。

- claim 必须写明软件名、版本号、操作系统。
- 文档更新时间距今超过 6 个月，或版本号与当前发布版本不一致时，claim 保持 confirmed，但镜头的 `pending_items` 里加一句「录屏时核对界面是否一致」。
- 别名表（`content_profiles.yaml` 的 glossary）只用于检索召回。「A 是 B 的旧称」本身是一条产品事实，没有来源就不要在脚本里说。

## 7. 隐私

- 资料快照只存在本机 run 目录，不上传任何第三方服务。
- `runs/`、`sources/snapshots/`、真实的 `source_registry.yaml` 都在 `.gitignore` 中，不得提交。
- 飞书凭证由本机 lark-cli 管理，skill 内不出现任何 token、密钥、appSecret。
