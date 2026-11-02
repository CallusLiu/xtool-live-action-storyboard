---
name: xtool-live-action-storyboard
description: "把 xTool 内部知识库、飞书 Wiki、官网资料转成可指导实拍与录屏的视频脚本和分镜表。用于产品功能与机器操作教学、案例制作 Tutorial、开箱、排障、软件教程和产品宣传的方案与分镜规划。产出 research_packet、proposal、script、scene_plan，每条产品事实可追溯到内部或官方来源。不做视频生成、剪辑、渲染或制片排期；渲染成片请转交 xtool-training-video。"
---

# xTool 实拍视频分镜规划

## 1. 这个 skill 做什么

输入一句需求（「做一条 LM-Demo 排障视频，症状是作业中不出光」），输出四份可直接派活的文件：

| 阶段 | 产物 | 给谁看 |
|---|---|---|
| Research | `research_manifest.json` + `research_packet.md` | 你自己和审核人：每条结论来自哪份文档 |
| Proposal | `proposal.json` + `proposal.md` | 决策人：结构、时长、边界 |
| Script | `script.json` → `script.md` | 口播与后期：分段、旁白、屏幕文字、预期结果 |
| Scene Plan | `scene_plan.json` → `scene_plan.md` + `.csv` | 摄影与录屏：每个镜头拍什么、录什么、复用什么；配音与后期：英文口播、音效、屏幕文字与显示建议 |

**底线：每条产品事实必须能指回内部知识库或官方来源。** 外部网页只能借形式，不能借事实。规则见 `references/source_authority_rules.md`，本文不重复。

**不做**：生成视频、AI 视频提示词、剪辑、渲染、通告单、服化道、A/B 机位、排期。这些属于制片与后期，或属于 `xtool-training-video`。

## 2. 六种内容类型

| content_type | 用于 | 规则文件 |
|---|---|---|
| `machine_training` | 产品功能、机器操作与配件使用教学 | `references/machine_training.md` |
| `case_tutorial` | 围绕具体作品或项目的制作教程 | `references/case_tutorial.md` |
| `product_unboxing` | 开箱、配件介绍、卖点演示 | `references/product_unboxing.md` |
| `service_troubleshooting` | 售后排障、异常诊断、维护 | `references/service_troubleshooting.md` |
| `software_tutorial` | 软件功能、工作流、设置教程 | `references/software_tutorial.md` |
| `product_promo` | 宣传、功能介绍、活动素材 | `references/product_promo.md` |

每种类型的必确认项、默认时长、素材比例在 `config/content_profiles.yaml`。开工前读对应规则文件。

脚本与分镜共同参考 `references/scene_plan_rules.md` 的文字写作规则；风格与检查参考值在 `config/writing_profiles.yaml`。

**教学目标决定类型**：观众要学会一个功能或操作，选 `machine_training`；要做出一件作品，选 `case_tutorial`。例如「旋转附件如何安装和设置」与「用旋转附件制作定制杯」分别属于这两类。案例中即使有多个机器功能、录屏或试加工，也按作品制作主线组织。用户同时需要两类独立内容时分别建 run；仅说「机器教学」且无法判断目标时，再问是功能说明还是案例制作。

## 3. 前置条件

- Python 3.10+，PyYAML。`jsonschema` 可选，没有就用内置校验。
- 资料源配置：`config/source_registry.yaml`（复制 `.example.yaml` 填写）。没有真实配置时脚本会退回 example 并提示；该文件含占位值，配置完成前不要进行真实资料检索。
- 飞书：本机 `lark-cli` 已登录。**Microsoft Store 版 Python 的子进程读不到 lark-cli 令牌**，此时用 raw 方式（见 §4.2）。
- 所有脚本在 `scripts/` 目录下运行，或用绝对路径。

## 4. 工作流程

### 全流程提问与确认

- 在任何阶段发现需要用户决定的信息、操作许可或登录协助时，使用当前环境可用的提问 / 请求输入工具；不要只在开头调用，也不绑定某个工具名称。没有可用工具时用文字询问并等待实际回复。
- 已从需求、历史回复或本 run 记录确认的内容不重复问；同一范围的有效授权沿用。把影响后续执行的回答及授权范围简记在对应阶段 `notes`、证据包或实测记录中。
- 只问影响当前判断或执行的缺口；一次合并相关问题。等待回复时可继续不依赖答案的工作，依赖该回答的动作须等到用户回复后再做。
- Atomm 实测、图片上传与 Studio 桌面控制按各自规则在执行前询问；登录受阻时请用户协助。在线视频检索及使用用户浏览器取参考帧也须先获得本次范围的许可；获准后不逐平台、逐视频或逐图重复问。查文字资料的授权不自动等于浏览器搜帧许可。
- 风格与画幅在 Proposal 确认中一起审阅，参考画面随 Scene Plan 审阅；保留原有三个确认关卡。`all_at_once` 只跳过中途产物关卡，不代替操作授权、阻断信息的回答或用户登录。

### 浏览器选择与登录态

获准操作后，先用当前工具支持的浏览器 / 标签页清单识别用户已有连接。优先级为：用户指定的浏览器和标签页 → 用户已连接的日常浏览器中相关标签页 → 在同一浏览器、同一用户配置中开新标签页。未指定时优先查已连接的 Chrome / Edge 等日常浏览器，不仅凭 URL 让工具自动选择内置浏览器。多个账号或配置无法辨认时再请用户指定，不覆盖已有未保存内容。

用户浏览器未连接或工具不可用时，说明具体连接问题并请用户连接；不能静默换成 IAB、独立测试窗口或新配置再要求登录。只有用户接受替代环境后才改用，并说明登录态可能不共享。同一任务后续补图、登录和下载继续沿用所选连接；清理临时标签页时不关闭用户原有页面。

浏览器登录态与界面语言分别核对：优先沿用用户当前页面的语言；与成片语言不一致时，说明差异并确认录屏语言。不要靠另开浏览器解决语言问题，也不静默修改账号的全局语言设置。中文界面只证明当前中文操作，不据此伪造英文按钮或截图。

### 4.0 开工：确认需求与表达形式，建 run

从需求里确定 `content_type`；不确定就问。再问：

1. **对象**：机型 / 产品 / 软件名与版本。这是检索关键词的来源。
2. **观众**：没接触过 / 会基础操作没做过这件事 / 一线人员。拿不准按第一档。
3. **时长、平台与画幅**：横版还是竖版；未指定时使用 profile 默认值并在 Proposal 明示，未明确竖版时不启用 TikTok 参考搜索。
4. **表达形式**：有口播（配音或出镜）并配字幕，还是无口播、仅讲解字幕（可配 BGM）。需求未说明时，与其他缺口一起询问并等待回答，不能默认英文口播；形式与文案风格分别确认。已指定的形式不重复问。

同时简要询问是否允许“搜索公开教程视频，并在用户浏览器中截取关键画面作为分镜参考”；可与 Atomm 操作许可合并提问，但两个范围须说清、分别记录，不用仅限 Atomm 的回答代替视频搜帧授权。已有同范围明确许可不再问。

按上面的全流程规则一次询问尚缺的信息；已有答案不再问，可采用的默认值随方案确认。然后：

```bash
python scripts/checkpoint.py init runs/<slug>_<YYYYMMDD> --content-type <type> --topic "<一句话>"
```

新 run 自动登记视频参考授权为 pending。按用户真实回答运行 `checkpoint.py references <run> grant --notes "<回答与范围>"` 或 `decline --notes "<用户不启用的回答>"`；未回答时可继续独立研究，不能自行填 grant / decline。此记录不新增产物确认关卡，`all_at_once` 也不替代授权。

用户若说「这次一路做完不用逐步确认」，加 `--policy all_at_once`，或事后 `checkpoint.py policy <run> all_at_once`。

### 4.1 Research：检索、读快照、写结论

```bash
python scripts/checkpoint.py set runs/<run> research in_progress
python scripts/collect_sources.py --run-dir runs/<run> --keywords <机型> <功能> <症状> ...
```

脚本把命中的文档登记到 `research_manifest.json` 的 `documents`，正文快照存到 `sources/snapshots/`。**然后由你阅读快照**，把结论写进 `claims`，缺口写进 `gaps`。写法见 `source_authority_rules.md` §3–§4。资料里分步写的操作流程，结论必须拆成 `steps`，每步抄原句；这是后面分镜漏步检查的基础。

- 关键词给机型、软件名、功能名、症状词。别名表会自动扩展。
- 配了 `xtool_kb_api` 时，再加 `--query`，每个必确认项问一句完整问题，例如 `--query "LM-Demo 切 3 mm 胶合板用什么参数" "LM-Demo 怎么对焦"`。接口做语义检索，问法比关键词重要；备注里出现「降级」就换问法再查一次。令牌由用户放进环境变量或 `config/secrets.env`，你不要问、不要写、不要在对话里复述。
- 拍摄 / 录屏通用要求、复用素材清单这类制作 SOP 不含机型词，靠注册表的 `always_include` 始终登记。注册表没配这项时，再跑一轮 `--keywords 拍摄 录屏 复用素材 片头` 把它们补进来，否则 `global_notes` 和 `reuse` 镜头没有依据。
- 命中太多就加关键词缩小；命中为零先检查关键词拼写和注册表路径，再考虑是不是真的没资料。
- 文档标题像目录、索引、README 的不要引用，它们没有产品事实。注册表 `exclude_files` 可以直接排除。
- 外部形式参考：用 WebSearch 找，手工登记为 `authority: inspiration_only` 的 document，claim 只能是 `style_reference`。
- 官网页面：把 URL 传给 `--urls`，域名必须在白名单里。support.xtool.com 的文章页可直接抓，但站内搜索不可用：先用 WebSearch 查 `site:support.xtool.com <机型> <主题>` 找到文章地址，再把地址传给 `--urls`。搜索结果页本身不是来源，抓下来的文章才是。产品页（如 `/product/70`）可作种子，脚本会自动跟一层文章链接。

**Atomm 操作按需实测**：若脚本或分镜需要展示 Atomm 某项具体功能的入口、设置、生成 / 导出步骤或界面反馈，先简要说明准备使用的功能、流程和主要动作，提醒生成等操作可能消耗 credits，再询问是否允许控制其浏览器在已登录的 Atomm 中走完该流程；不预估具体消耗。仅提及 Atomm、展示成品或放 CTA 时不触发。用户已明确授权本次同一流程时不重复询问；未获许可前不操作浏览器。

- 获准后使用当前可用的浏览器控制工具及适用 Skill，按它们的交互与权限规则操作；只执行获准的测试范围。页面若在提交前显示本次 credits 消耗，就如实告知；否则完成后记录实际扣减。发现额外付费、发布、分享或其他未授权动作时先停下。记录实际入口、输入、逐步操作与可见反馈、最终结果、页面 URL、实测日期，以及可见的界面语言 / 版本。不要把一次成功当成所有账号或版本都适用的承诺。
- 流程需要上传图片时，说明图片会上传到 Atomm，并请用户指定或确认具体文件；可以提议使用无敏感信息的测试图。已知要上传时与浏览器控制许可一起询问，过程中才发现则在上传前询问。只有这张图获得明确上传许可后才执行，不自行翻找或选取用户的本机图片。若用户不允许上传，跳过依赖图片的实测，按下条处理未核实的步骤。
- 将去敏后的实测记录存入本 run 的 `sources/snapshots/`，在 manifest 中以 `source_id: atomm_live_ui` 手工登记；逐步可核对的 UI 操作按 `references/source_authority_rules.md` 的 Atomm 实测规则写成 claim。按需截取关键入口、设置及结果画面，去敏后放入本 run 的 `visual_references/`，供对应分镜直接引用；不把等待过程逐秒照搬。用实际动作和结果写脚本的演示动作、预期结果，再安排录屏镜头及必要的界面提示。`collect_sources.py` 不负责浏览器实测。
- 用户不允许、浏览器不可用或流程无法完成时，继续查内部 / 官方说明；无法确认的界面动作和结果写入 `gaps` / `pending_items`，不凭印象补齐。若写 Script 或 Scene Plan 时才发现需要 Atomm 实操，先回到本步骤核实，再写对应内容；这不增加新的 Proposal / Script / Scene Plan 确认关卡。

写完跑校验：

```bash
python scripts/validate_research.py runs/<run>
```

按 `templates/research_packet.md` 写 `research_packet.md`。**Research 不设关卡**：把「几篇资料、几条结论、几个待确认」用一段话告诉用户，然后直接进 Proposal。例外：覆盖度里有 `missing` 且该项 `blocks` 含 `proposal`（比如机型都没确认），停下来问，不要硬写。

```bash
python scripts/checkpoint.py set runs/<run> research completed
```

### 4.2 飞书 raw 方式（Store 版 Python 或脚本报 token_missing 时）

```bash
python scripts/collect_sources.py --run-dir runs/<run> --keywords ... --lark-plan
```

脚本打印一组 `lark-cli` 命令。**在 shell 里**逐条执行，输出存到 `runs/<run>/sources/lark_raw/`。遍历子目录时自行判断哪些节点值得拉正文（标题相关的优先，`max_nodes` 是上限不是目标）。存好后重新运行 `collect_sources.py`，它会改读 raw 目录。

飞书文档搜索（`docs +search`）需要额外的 `search:docs:read` 权限；没有就靠节点遍历。

### 4.3 Proposal：一个推荐方案，最多两个备选

读 profile 的 `narrative_structure` 与规则文件；配置了 `outline_template` 时同时读取对应骨架。`machine_training` 使用 `templates/machine_training_outline.md`，`case_tutorial` 使用 `templates/case_tutorial_outline.md`。写 `proposal.json`（schema 见 `schemas/proposal.schema.json`）与 `proposal.md`（通用文档模板 `templates/proposal.md`）。叙事骨架可按已确认需求调整，不强制相同段数或时长。

- `information_boundary.confirmed` 只放 confirmed claim；`pending` 放阻碍 script 的 gap。
- 操作与判断须清晰、准确、易执行；表达语气按所选风格。案例中的软件与机器步骤也沿用全片风格，不因进入教学段就退回说明书语气；安全与参数直接准确，不为活泼增添承诺。
- 备选方案的差异在结构或素材比例。
- `decision_log` 记一条：为什么推荐这个而不是备选。
- `writing_style.preset` 是主风格，未指定时按 `writing_profiles.yaml` 的类型默认值选择，案例用生动亲切；`notes` 只作补充，不能用“自然亲切”抵消严谨清晰的主风格。用户另选时在已有 `decision_log` 中以 `decision: writing_style` 记录用户依据，`options_considered` 写默认和所选 preset；不自行改回其他风格。
- 将已确认的表达形式记为 `presentation_mode: voiceover / subtitles_only`，并在方案中明示；成片语言与录屏界面语言分开说明。新任务写入该字段，旧产物省略时保持兼容，不推断为已确认口播。
- 在 `writing_sample {context, zh, en}` 写一小段对应实际情境的代表性文案，显示在原方案中随方案一起确认；口播体现实际说法，纯字幕体现阅读方式，不用形容词代替样例。新 run 的方案提交会检查这些设置，旧产物保持兼容；不增加确认关卡，也不在 Proposal 提前扩写全片脚本。

自查 `references/review_checklist.md` 的 Proposal 段，然后：

```bash
python scripts/validate_timing.py runs/<run>
python scripts/checkpoint.py set runs/<run> proposal completed
```

per_gate 策略下状态会变成 `awaiting_human`。**此时结束本轮**：给用户一段摘要、待确认清单，通过当前可用的提问工具提出一个明确的问题（选哪个方案、待确认项谁去确认；工具不可用则文字询问）。下一步只能由用户回复触发。用户同意后：

```bash
python scripts/checkpoint.py approve runs/<run> proposal --notes "<用户的话>"
```

用户要改：`checkpoint.py revise runs/<run> proposal --notes "<改什么>"`，改完重新 `set ... completed`。

### 4.4 Script：按时间段写，每句事实带引用

只写 `script.json`，`script.md` 由脚本渲染。字段见 `schemas/script.schema.json`。

- 段落从 0 秒开始首尾相接，总和**严格等于**目标时长。
- 每段：旁白、屏幕文字、演示动作、预期结果。事实性说法的段落 `source_refs` 指向 claim；纯片头 / 过渡段标 `fact_free: true`。
- 旁白与屏幕文字都是 `{zh, en}` 两份。**成片对外输出英文**，中文给内部审阅；英文按口播习惯写短句，数字、单位、UI 名称两边一致。
- `narration` 写实际口播；字幕 `subtitle` 默认沿用口播，无口播时独立写讲解字幕。明确填写了不同字幕时保留差异。屏幕上的标题、指引和高亮标注另写 `on_screen_text`。
- 先按方案的表达形式写稿：有口播时写适合直接说出的短句，再配字幕；纯字幕时 `narration` 双语留空，在 `subtitle` 写适合阅读的分句，不先写配音稿再隐藏它。两种形式都沿用已选风格，写法见分镜规则。
- 引用了 pending claim 的段落写 `pending_items`。
- 产品功能教学、案例制作与售后类 `global_safety_note` 必填，该段有风险就写 `risk_note`；提示依据本机型与本次操作的适用要求。
- 不输出 AI 视频提示词。
- 写作前读取已确认方案的主风格、`writing_sample` 和对应 guidance。按画面把操作写成适合观众听懂的讲解，择要说明目的、变化或判断，不把每段写成指令清单，也不逐段套固定句式；具体写法与通读审阅见分镜规则。未核实的工艺留在 `pending_items`，不以“按经验证的方法”等制作备注代替正式口播。
- 成稿后由 AI 连贯通读，逐段核对样例语气、教学信息和当前画面，发现拗口、空泛或风格漂移先改稿，再做文字负担检查；在现有 Script 阶段 notes 简记关键修改即可。文字检查只辅助定位明显过载，不代替语义审阅，也不机械截字或删除关键条件。

```bash
python scripts/validate_timing.py runs/<run>
python scripts/validate_writing.py runs/<run>
python scripts/export_script.py runs/<run>
python scripts/checkpoint.py set runs/<run> script completed
```

同样：`awaiting_human` 就结束本轮，等用户。

### 4.5 Scene Plan：每镜头一个 material_mode

读 `references/scene_plan_rules.md`。只写 `scene_plan.json`，md 与 csv 由脚本导出。

- 镜头从 0 开始首尾相接，总和等于目标时长。允许一个标注为「节奏缓冲」的镜头补差。
- 每镜头恰好一个 `material_mode`：`shoot` / `screen_recording` / `reuse` / `composite`。
- 按完整动作与观察目的组织镜头。同一主体、机位下的连续操作能清楚展示时合并，不为每句口播、每次点击或资料每一步单独拆镜；需要看清不同部位、关键结果或切换素材来源时再拆。动作与理解时间优先，镜头数量不作目标。
- 实拍镜头必填 `shooting` 四项：相机位置、画框、焦点、运镜与起落，每项一句摄影能照做的话；不写「中景 / 特写」这类抽象标签。写法与范例见 `scene_plan_rules.md`。
- 录屏镜头必填 `screen_recording`：软件版本、步骤、预期界面结果。
- 口播 `voiceover {zh, en}` 与字幕 `subtitle {zh, en}` 从脚本按镜头内容切分；有口播时字幕默认沿用口播，无口播时只写字幕、口播留空。特殊音效 `sfx` 按需填写，BGM 不纳入分镜；屏幕文字 `on_screen_text` 独立记录标题、指引、标注等，并给简短显示建议。
- `evidence_refs` 指向 claim；流程结论要引用到步（`C36.3`）；为空必须写 `evidence_note`。校验器会做漏步检查：被引用的流程结论里没有镜头的步骤报错，确实不拍的写进 `skipped_steps`。
- `pending_items` 只写直接阻碍本镜头执行的未知项，不把整段脚本的所有缺口复制给每镜。全片约定写在 `global_notes`；同一阻碍涉及多镜时沿用同一句简短原文，导出会归并并保留适用范围。
- 先写镜头草稿，按 `references/scene_plan_rules.md` 的“获准后的搜帧流程”分组处理画面需求；获准后运行 `checkpoint.py references <run> start`，记录候选与结果，不能等用户催补或用“本案例未实拍”跳过找参考。用 `reference_images` 引用合格图片，`reference_search` 记录已复用、取帧、实际淘汰、具体受阻或无需配图的结果；无需每镜都有图，也不在分镜表新增检查列。
- `global_notes` 写拍摄 / 录屏通用要求。
- 逐镜对照口播、画面与操作结果，检查信息出现时机、动作时长和风格延续，不能只核对口播拼接一致；写法见分镜规则。`writing_review.md` 只辅助发现文字过载，有提示时由 AI 调整并复查，分镜表不增加检查列。

```bash
python scripts/check_run.py runs/<run>
python scripts/checkpoint.py set runs/<run> scene_plan completed
```

`awaiting_human` 就结束本轮。用户确认后 `approve`，交付 `runs/<run>/` 整个目录。

交付时顺带问一句要不要清理资料快照，不要自己删：

```bash
python scripts/cleanup_run.py runs/<run>            # 预览：哪些被引用、哪些可删
python scripts/cleanup_run.py runs/<run> --all --apply   # 用户同意后：四阶段都确认了才允许
```

快照按 run 隔离，删一个 run 不影响别的 run。`--all` 在有阶段未确认时会被拒绝；Research 之后可以先用 `--unreferenced --apply` 清掉没被任何结论引用的文档快照。manifest 里的结论与原文摘录永远保留。

### 4.6 续做

新对话里接着做，先看：

```bash
python scripts/checkpoint.py status runs/<run>
```

它告诉你哪一步在等确认、哪一步没做。上游返工过的，下游会被标为「需重做」。

## 5. 原则

- **观众能不能照做**是唯一判据。
- **没有来源的数字不上画面。** 缺就标待确认，不编。
- **一次只问真正要拍板的事。** 关卡是给用户拍板用的，不是让 AI 推卸判断。工艺怎么拆、镜头怎么排，先给出你的版本再让人改。
- **产物是文件，对话里只给摘要。**
- 交付摘要分别说明文件校验、内容确认与执行缺口；仍有试切、界面或材料等未知项时说明当前是待确认稿。用户允许暂定的事项可继续用于审阅规划，但未解决前不能说成工艺已验证；签收不自动解除资料缺口。
- 与 `xtool-training-video` 的边界：本 skill 到 `scene_plan` 为止。要渲染成片、出补拍清单图、做调参台，交给那个 skill。

## 6. 文件索引

```
SKILL.md                      本文
README.md                     安装、配置、资料源、版本管理与验收
config/
  source_registry.example.yaml   资料源注册表模板（复制为 source_registry.yaml）
  content_profiles.yaml          六种类型的必确认项、默认值、别名表、关卡
  writing_profiles.yaml          三种表达风格、类型默认值、可调文字负担参考
schemas/                      五个 JSON Schema
scripts/
  checkpoint.py               阶段签收单：init / set / approve / revise / policy / status / next
  collect_sources.py          检索三种资料源，登记文档，落快照；--lark-plan 打印飞书 raw 命令
  validate_research.py        来源权威、覆盖度校验
  validate_timing.py          时长、连续性、引用、material_mode 校验
  validate_references.py      视频搜帧授权、镜号处理与候选结果记录检查
  validate_writing.py         风格与样例设置、英文口播/字幕负担与屏幕文字精简提示
  export_script.py            script.json → script.md
  export_scene_plan.py        scene_plan.json → scene_plan.md + .csv
  check_run.py                一键跑完以上校验与导出
references/
  source_authority_rules.md   底线规则
  scene_plan_rules.md         material_mode 语义与分镜字段
  review_checklist.md         关卡前自查
  machine_training.md / case_tutorial.md / product_unboxing.md / service_troubleshooting.md /
  software_tutorial.md / product_promo.md
templates/
  research_packet.md / proposal.md
  machine_training_outline.md / case_tutorial_outline.md
```

发布仓库不包含开发示例、测试运行目录或历史产物。`runs/` 在实际执行时创建；本机已有的 `examples/` 和 `runs/` 均不纳入版本管理。
