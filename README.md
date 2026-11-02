# xtool-live-action-storyboard

把 xTool 的内部知识库、飞书 Wiki、官网资料，转成**可指导实拍与录屏**的视频脚本和分镜表。

流程：需求 → 资料证据包 → 方案 → 脚本 → 分镜与素材需求表 → 人工确认交付。

只做前期策划，不生成视频、不剪辑、不出通告单。渲染成片请用同目录下的 `xtool-training-video`。

## 版本管理与回滚

本目录作为独立 Git 仓库管理。`v0.1.0-baseline` 标记机器教学与案例 Tutorial 拆分前的基线；该标签用于比较与恢复，不代表已完成实拍验收。

- `main` 保存通过现有校验的版本。每次功能或模板调整从 `main` 新建分支，提交应能独立说明这次修改的目的。
- 修改内容类型时，同步检查 `SKILL.md`、`config/content_profiles.yaml`、对应 `references/`、`schemas/` 和 `scripts/_common.py`。
- 合并前检查发布目录、Python 语法、配置与 Schema；GitHub Actions 会自动执行这些检查。涉及运行逻辑的变更还应使用本机开发样例或实际 run 执行 `scripts/check_run.py <目录> --no-export`。开发样例及其产物不提交到发布仓库，脚本的教学效果仍需人工审阅。
- 用 `git diff v0.1.0-baseline` 对比基线，用 `git log --oneline --decorate` 查看提交记录。
- 要撤销已提交的单次修改，先保存当前未提交工作，再执行 `git revert <提交号>`，生成可追溯的撤销提交。
- 要查看旧版本而不切换当前工作目录，可执行 `git worktree add ../xtool-storyboard-baseline v0.1.0-baseline`。

仓库只保留 `SKILL.md`、必要的 `scripts/`、`references/`、`schemas/`、`templates/`、可分发的 `config/` 配置及仓库说明和校验配置。`source_registry.example.yaml` 是安装时必需的配置样板，保留在发布目录中。

开发示例 `examples/`、运行目录 `runs/`、真实资料源配置、密钥及 `scripts/doc_ids.json` 中的真实文档导出仅保存在本机。它们不进入后续版本；Git 回滚不会恢复这些被排除的本机文件。原始基线标签仍保留清理前的历史快照。

## 教学类型与框架

| 类型 | 教学目标 | 默认主线 |
|---|---|---|
| `machine_training` 产品功能 / 机器操作教学 | 学会一个功能、操作或配件的使用，并能判断成功 | 功能目标与适用范围 → 操作前准备 → 功能操作 → 结果验证 → 注意事项与要点 |
| `case_tutorial` 案例制作 Tutorial | 按教程完成具体作品并检查质量 | 成品与项目目标 → 材料与文件准备 → 分步制作 → 后处理与组装（如适用） → 成品检视与制作要点 |

两类分别读取 `templates/machine_training_outline.md` 和 `templates/case_tutorial_outline.md`，再展开为方案、脚本和分镜。框架支持按项目拆合章节；纯功能教学不要求成品展示或组装，案例制作也不扩写成机器全功能说明。

功能教学必核对机型、功能范围、操作前提、步骤与风险；`material` 按演示需要启用，通过 claim 的 `covers` 或 gap 的 `topic` 登记后纳入覆盖度。案例制作始终核对作品目标、机型、材料与参数、文件 / 素材准备、制作流程和风险。新默认时长分别为 180 秒和 240 秒，按实际需求调整。

产品功能教学与案例制作的固件版本均为可选项，默认不影响方案推进。仅在内容涉及固件升级、版本差异或明确兼容要求时，以 `firmware_version` 登记并核对相关版本信息。

### 已有 run 的续做

旧版 `machine_training` 同时承载功能与案例。历史 run 不自动改写：继续旧版可使用基线；在新版续做时先按教学目标重新分类，在 run 副本中统一修改 checkpoint、research manifest、proposal、script 与 scene plan 的 `content_type`。功能教学补核 `feature_scope`、`preconditions`，案例制作补核 `project_goal`、`project_assets`；已有证据可复用，缺失内容登记 gap，不编造结论。重跑覆盖度和下游校验，并重新确认受影响的方案、脚本与分镜。

## 安装

```bash
pip install pyyaml
pip install jsonschema   # 可选，没有则用内置校验
```

Python 3.10 以上。Windows 下脚本已强制 UTF-8，不受 GBK 影响。

飞书接入依赖本机已登录的 `lark-cli`（`lark-cli auth status` 里 user 身份可用）。skill 不存任何凭证。

## 配置

```bash
cp config/source_registry.example.yaml config/source_registry.yaml
```

填三处：

| 字段 | 填什么 |
|---|---|
| `internal-kb.path` | 内部知识库目录，支持 md / txt / docx / pdf（pdf 需 `pip install pypdf`）。`exclude_files` 排除 README、索引页；`always_include` 让拍摄 SOP 这类不含机型词的文档每次都登记 |
| `xtool-kb.base_url` | xTool 内部知识检索接口地址，测试与生产两套，令牌区分环境。接入说明见 `references/xtool_kb_api.md` |
| `feishu-wiki.root_nodes` | 允许遍历的 Wiki 根节点链接；`max_depth`、`max_nodes` 控制范围 |
| `official-wiki.allowed_domains` / `seed_urls` | 官网与官方 Wiki 的域名白名单、起点页面 |

`reuse_assets` 登记片头、片尾、背景等可复用素材，分镜里 `reuse` 镜头引用它的 id。

`config/content_profiles.yaml` 里的 `glossary` 是机型 / 软件别名表，只影响检索召回。`gates` 决定哪几个阶段要人确认，默认 proposal、script、scene_plan。

`source_registry.yaml` 与 `runs/` 已在 `.gitignore`，不会被提交。

### 知识库接口令牌

令牌由管理员在管理端颁发，只出现一次。放到下面两处之一，都不入库：

- 环境变量 `XTOOL_KB_TOKEN`（PowerShell 当前窗口：`$env:XTOOL_KB_TOKEN = "..."`；永久生效用系统环境变量设置界面）。
- 文件 `config/secrets.env`，内容一行：`XTOOL_KB_TOKEN=...`。

不要把令牌贴进对话、配置文件或脚本。已经贴过的，请让管理员轮转。调 401 说明令牌失效、被轮转或环境不匹配。

## 快速开始

在 Claude 里说：「用 xtool-live-action-storyboard 做一条 XX 的软件教学视频方案」。它会按 `SKILL.md` 走完四个阶段，在方案、脚本、分镜三处停下等你确认。说「这次一路做完」可以跳过中途确认。

实际产物的校验命令：

```bash
python scripts/check_run.py runs/<run> --no-export
```

## 三种资料源的差异

| | xTool 知识库接口 | 本地知识库 | 飞书 Wiki | 官网 Wiki |
|---|---|---|---|---|
| 权威 | canonical | canonical | canonical | official |
| 取内容 | 传一句问题，返回带出处的知识片段，按知识合并 | 遍历目录读文本 | `lark-cli` 节点遍历 + 正文拉取 | 白名单域名内的页面 |
| 检索 | 平台混合检索（关键词 + 语义 + 精排） | 文件名、标题、正文子串打分 | 节点标题打分，再拉正文打分 | 只抓给定 URL，不向外爬 |
| 版本 | 发布版本号 `v<n>` | 文档 frontmatter 日期，否则文件修改时间 | revision_id + 节点更新时间 | Last-Modified 或抓取时间 |
| 限制 | 只能拿到片段，全文要去门户看；范围由令牌决定 | 中文子串召回有限，靠别名表补 | 无搜索权限时只能遍历；`sheet` / `bitable` 只登记标题 | 站内搜索不可用，文章地址靠种子页跟链接或搜索引擎找；页面无更新日期，版本只能记抓取时间 |

已验证的官方域名：`support.xtool.com`（英文支持中心，文章页服务端渲染，`/product/<id>` 页可作种子）、`wiki.xtool.cn`（知识库片段里的教程与图片宿主）。

**官网文章怎么检索**：support.xtool.com 的站内搜索是 AI 问答机器人，不是文章检索，脚本调不到。但它的全部文章已收录在知识库接口的 `xTool-Support` 库里，wiki.xtool.cn 的中文教程收录在 `xTool 产品帮助中心` 库里，用接口问一句话就能语义检索到，结果的 `source_url` 就是官网原文地址。白名单抓取只用来取完整原文或补漏。站点地图 `sitemap.xml` 列出 3000 篇 `/article/<id>`，无更新时间，需要全量索引时可只读每页前 64 KB 取标题（约 2 秒一篇）。

有知识库接口时优先用它，本地目录和飞书作为补充；四者返回的文档都进同一份 manifest，规则相同。

外部网页（`web_search`）不由脚本处理，Claude 用 WebSearch 找到后手工登记，权威固定为 `inspiration_only`，只能作形式参考。

脚本若需要展示 Atomm 的具体功能操作，先概述要走的流程，提醒可能消耗 credits，再征询浏览器控制许可；不预估具体扣减。若流程要上传图片，还须请用户确认具体文件及上传许可。获准后记录实际操作与界面反馈，用于核对脚本及录屏分镜；未获准或无法实测时，依正式资料继续规划并标明未核实的界面细节。仅提及 Atomm 或展示成品不触发实测。

提问贯穿全流程：缺少关键决策信息、需要操作许可或登录协助时使用当前可用的提问工具；已有答案与同范围授权沿用。风格、画幅和参考图分别随原有方案 / 分镜关卡审阅，不新增问卷；“一路做完”不代替执行授权。

新 run 的在线视频搜帧另记授权：`checkpoint.py references <run> grant / decline --notes "用户回答及范围"`。与 Atomm 许可可合并询问，但授权范围须明确。获准后先写分镜草稿，再用 `references <run> start` 启动，按 `scene_plan.reference_search` 记录动作分组、实际候选和结果。分镜提交与 `check_run.py` 会检查该流程，防止只列待补拍就交付；旧 run 不追溯补造记录。

浏览器操作先识别并复用用户已连接的日常浏览器、配置和相关标签页；未连接时说明并请用户协助，不静默改用内置浏览器或新配置让用户重复登录。界面语言与成片语言分别核对，不能用切换浏览器代替语言确认。具体规则见 `SKILL.md`。

签收单会阻止上游未完成 / 未确认时推进下游；切换确认策略会同步调整待确认状态，保留实际人工确认记录。`check_run.py` 校验失败时跳过导出，已有导出文件保持原样。

### 飞书：live 与 raw 两种方式

- **live**：`collect_sources.py` 直接调 `lark-cli`。普通安装的 Python 可用。
- **raw**：Claude 先在 shell 里运行 `lark-cli`，把 JSON 输出存进 `runs/<run>/sources/lark_raw/`，脚本再读取。`collect_sources.py --lark-plan` 会打印要执行的命令。

**为什么需要 raw**：Microsoft Store 版 Python 运行在应用沙箱里，它启动的子进程读不到 Windows 凭据管理器中 lark-cli 保存的用户令牌，`lark-cli` 会报 `token_missing`，而同一条命令在 shell 里正常。脚本检测到这种情况会自动打印 raw 命令。

飞书全文搜索需要 `search:docs:read` 权限，当前登录没有；不影响节点遍历与正文拉取。

## 语言

成片对外输出英文，中文是给内部审阅的对照。脚本的旁白、屏幕文字和分镜的口播、屏幕文字都写 `zh` / `en` 两份；有中文没英文会被校验拦下。英文按口播习惯写短句，不逐字翻译，数字、单位、界面名两边一致。

口播和字幕分别记录：有口播时字幕默认沿用口播，无需重复填写；无口播时用 `subtitle` 写讲解字幕，口播留空。明确填写了不同字幕时保留差异。屏幕文字单独承载标题、指引、标注和重点提示，`sfx` 只记录按需安排的特殊音效；BGM 不纳入分镜计划。

Markdown 分镜表按全片是否有口播显示「口播 / 字幕」或「字幕」栏；同一镜头二者相同只显示一次，不同时分别标明。屏幕文字、特殊音效各有独立列，无口播的全片导出字幕全文，不再输出空配音稿。CSV 保留口播、字幕双语独立列以便后期使用，全片无口播时省去口播列；省略字幕或字幕双语均为空时，导出的字幕默认沿用口播。

口播 / 字幕可选择严谨清晰、生动亲切或营销活泼，在方案的 `writing_style` 中记录 `preset` 与可选 `notes`，后续沿用。默认按内容类型推荐，用户可更换或附参考文案。AI 须读取所选 guidance 并通读审阅实际语气，拆镜时核对画面、口播与动作时长；文字检查不评判风格。规则整合在 `references/scene_plan_rules.md`，配置在 `config/writing_profiles.yaml`。

新 run 在原方案中提供 `writing_sample {context, zh, en}`，随方案一起确认实际说法；写稿时沿用其语气，由 AI 对照画面通读改稿，不另设风格关卡或审稿文档。主风格偏离类型默认时，在已有 `decision_log` 用 `decision: writing_style`、默认及所选 preset 和用户依据说明选择，不能只用 notes 补救。方案提交会检查设置和样例齐备，旧 run 不补造样例；检查不判定“亲切程度”。

新任务开工时须确认有口播还是纯字幕，方案以 `presentation_mode: voiceover / subtitles_only` 记录，独立于语言和风格。有口播按自然说话的短句写，字幕默认跟随；纯字幕口播留空，独立组织易读讲解。校验会检查已选形式与实际口播是否矛盾；旧方案未填该字段保持兼容，不代表用户已同意口播。

`check_run.py` 会生成 `writing_review.md`，辅助定位明显的英文文字过载；有提示时由 AI 结合画面调整并复查。脚本不评判文案风格，不自动改稿，也不因密度提示阻止导出。数值为带容差的内部可调参考；屏幕文字仅在必要画面提示，其余留空，分镜表不增加检查列。

镜头按完整动作与观察目的组织，连续操作可合并，步骤数不要求等于镜头数。待确认项先由 AI 核对直接适用的段落 / 镜头；Markdown 将相同原文归并为 P 编号汇总，脚本与分镜各自编号，CSV 保留逐镜原文，JSON 不变。

## 产物

每次运行一个目录 `runs/<slug>_<日期>/`：

```
checkpoint.json           四阶段状态与确认记录
research_manifest.json    文档、结论（claims）、缺口（gaps）、覆盖度
research_packet.md        给人读的证据包
proposal.json / .md       方案
script.json → script.md   脚本（md 由脚本渲染）
scene_plan.json → scene_plan.md / .csv   分镜与素材需求表
visual_references/        分镜表内直接显示的参考画面（按需创建，随 run 交付）
writing_review.md         表达风格与英文文字负担检查、修改提示
sources/index.json        检索命中记录
sources/snapshots/        资料正文快照（只读、本机）
sources/lark_raw/         飞书 raw 方式的原始输出
```

分镜中的 `reference_images` 按需关联 `visual_references/` 图片，Markdown 表格直接显示，CSV 记录图片路径、说明和来源；CSV 本身不嵌入图片。视频抽帧需保留原片时间码，图片目录与分镜文件一起交付。

参考画面在首次提交分镜前主动按关键动作、角度与状态缺口补查：官网 / Support 用于维护与具体操作；YouTube 的 xTool Support、Make With xTool 分别作为操作教学和横版案例的优先入口，也可按关键词补查。TikTok 仅在明确竖版时启用，Facebook / Instagram 不作默认检索入口。低清或无具体参考价值的图不入表，不按覆盖率凑图；Atomm 按具体操作的设置、反馈与结果择要取图。优先尝试当前可操作的原生复制 / 保存视频帧，不可用则截图视频区域，不下载完整视频。详细流程见 `references/scene_plan_rules.md`。

搜帧默认整轮 10 分钟预算，每组最多 2 条候选、每条最多 3 次定位微调；优先直接定位具体教程，取到即写入，不反复逐帧追完美瞬间或翻历史会话。事实未验证不妨碍寻找构图参考；达到预算先交付已有图与真实缺口。候选次数由记录校验，时间预算仍由 AI 按工具时钟 / 阶段状态执行，不承诺浏览器能在固定时长内完成。

## 资料快照的保留与清理

接口和网页返回的正文落在 `runs/<run>/sources/snapshots/`，按 run 隔离，不自动删除。清理用 `scripts/cleanup_run.py`：

| 命令 | 删什么 | 前提 |
|---|---|---|
| `cleanup_run.py <run>` | 只预览 | 无 |
| `cleanup_run.py <run> --unreferenced --apply` | 没有任何结论引用的文档快照 | Research 完成后随时 |
| `cleanup_run.py <run> --all --apply` | 全部快照与飞书原始输出 | 四阶段 completed，三个关卡已确认，否则拒绝 |

引用链是 镜头 → 结论 → 文档 → 快照。只要有一条结论引用某文档，它的快照就要等分镜确认后才能删。manifest 里的结论和原文摘录不删，追溯链不断；要复核原文时按 `source_ref` 回门户或官网看。

## 验收

发布检查验证 Skill 结构、Python 语法、JSON Schema、配置与内容类型一致性，并确认发布树不含开发示例、运行产物或本机私有配置。

实际执行时，对 run 运行 `check_run.py` 检查以下要求；需要开发回归样例时使用本机保留的副本：

返回零表示文件校验通过，不等于内容已确认或工艺可执行。输出分别报告文件检查与仍有的资料 / 稿件缺口；`covered` 只表示找到对应结论，不能抵消开放缺口。已有用户暂定许可可继续审阅规划，不自动解除执行条件，也不改变原有确认关卡。

- 所有事实性脚本内容都有内部或官方来源 → `validate_research.py` + `validate_timing.py`
- 外部灵感来源不能成为产品事实依据 → `validate_research.py`
- 每个镜头有且仅有一个 `material_mode` → schema 枚举
- 软件教学镜头标明录屏步骤与预期 UI 结果 → `validate_timing.py`
- 所有镜头时长加总等于视频总时长 → `validate_timing.py`
- 流程结论拆步后，被引用的每一步都有镜头，或明确写了不拍原因（漏步检查） → `validate_timing.py`
- 缺资料时输出「待确认」不编造 → `gaps` / `pending` 机制 + 覆盖度检查
- 可从 JSON 导出 Markdown 分镜表和 CSV → `export_scene_plan.py`

## 与 xtool-training-video 的边界

本 skill 到 `scene_plan.json` 为止。渲染 13 区块成片、生成补拍清单图、原理动画、调参台，属于 `xtool-training-video`。两者不互相触发。
