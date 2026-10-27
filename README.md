# xtool-live-action-storyboard

把 xTool 的内部知识库、飞书 Wiki、官网资料，转成**可指导实拍与录屏**的视频脚本和分镜表。

流程：需求 → 资料证据包 → 方案 → 脚本 → 分镜与素材需求表 → 人工确认交付。

只做前期策划，不生成视频、不剪辑、不出通告单。渲染成片请用同目录下的 `xtool-training-video`。

## 版本管理与回滚

本目录作为独立 Git 仓库管理。`v0.1.0-baseline` 标记机器教学与案例 Tutorial 拆分前的基线；该标签用于比较与恢复，不代表已完成实拍验收。

- `main` 保存通过现有校验的版本。每次功能或模板调整从 `main` 新建分支，提交应能独立说明这次修改的目的。
- 修改内容类型时，同步检查 `SKILL.md`、`config/content_profiles.yaml`、对应 `references/`、`schemas/`、`scripts/_common.py` 和受影响示例。
- 合并前运行全部离线示例的 `scripts/check_run.py <示例目录> --no-export`。GitHub Actions 会自动执行同样的校验；校验通过说明现有格式、时长与引用规则满足要求，脚本的教学效果仍需人工审阅。
- 用 `git diff v0.1.0-baseline` 对比基线，用 `git log --oneline --decorate` 查看提交记录。
- 要撤销已提交的单次修改，先保存当前未提交工作，再执行 `git revert <提交号>`，生成可追溯的撤销提交。
- 要查看旧版本而不切换当前工作目录，可执行 `git worktree add ../xtool-storyboard-baseline v0.1.0-baseline`。

仓库保留 Skill、脚本、配置示例、模板及虚构产品的离线示例。真实资料源配置、密钥、`runs/` 中的产物与快照，以及 `scripts/doc_ids.json` 中的真实文档导出仅保存在本机。版本回滚不会恢复这些被排除的文件。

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

手动跑一遍示例：

```bash
cd scripts
python check_run.py ../examples/software_tutorial_example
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

### 飞书：live 与 raw 两种方式

- **live**：`collect_sources.py` 直接调 `lark-cli`。普通安装的 Python 可用。
- **raw**：Claude 先在 shell 里运行 `lark-cli`，把 JSON 输出存进 `runs/<run>/sources/lark_raw/`，脚本再读取。`collect_sources.py --lark-plan` 会打印要执行的命令。

**为什么需要 raw**：Microsoft Store 版 Python 运行在应用沙箱里，它启动的子进程读不到 Windows 凭据管理器中 lark-cli 保存的用户令牌，`lark-cli` 会报 `token_missing`，而同一条命令在 shell 里正常。脚本检测到这种情况会自动打印 raw 命令。

飞书全文搜索需要 `search:docs:read` 权限，当前登录没有；不影响节点遍历与正文拉取。

## 语言

成片对外输出英文，中文是给内部审阅的对照。脚本的旁白、屏幕文字和分镜的口播、屏幕文字都写 `zh` / `en` 两份；有中文没英文会被校验拦下。英文按口播习惯写短句，不逐字翻译，数字、单位、界面名两边一致。

分镜表里口播、说明字幕、音效合为「口播 / 声音 / 字幕」一栏：无口播的片子每镜写 `subtitle`（替代口播的完整句子，底部居中，zh + en），音效只在必要时写；屏幕文字独立一栏，`kind` 标类型（标题卡 / 指引 / 标注 / 要点卡），内容写死，颜色、位置、大小、效果只给一两个词的建议。CSV 版把这些拆成独立列。

## 产物

每次运行一个目录 `runs/<slug>_<日期>/`：

```
checkpoint.json           四阶段状态与确认记录
research_manifest.json    文档、结论（claims）、缺口（gaps）、覆盖度
research_packet.md        给人读的证据包
proposal.json / .md       方案
script.json → script.md   脚本（md 由脚本渲染）
scene_plan.json → scene_plan.md / .csv   分镜与素材需求表
sources/index.json        检索命中记录
sources/snapshots/        资料正文快照（只读、本机）
sources/lark_raw/         飞书 raw 方式的原始输出
```

## 资料快照的保留与清理

接口和网页返回的正文落在 `runs/<run>/sources/snapshots/`，按 run 隔离，不自动删除。清理用 `scripts/cleanup_run.py`：

| 命令 | 删什么 | 前提 |
|---|---|---|
| `cleanup_run.py <run>` | 只预览 | 无 |
| `cleanup_run.py <run> --unreferenced --apply` | 没有任何结论引用的文档快照 | Research 完成后随时 |
| `cleanup_run.py <run> --all --apply` | 全部快照与飞书原始输出 | 四阶段 completed，三个关卡已确认，否则拒绝 |

引用链是 镜头 → 结论 → 文档 → 快照。只要有一条结论引用某文档，它的快照就要等分镜确认后才能删。manifest 里的结论和原文摘录不删，追溯链不断；要复核原文时按 `source_ref` 回门户或官网看。

## 示例与验收

`examples/` 下四个离线示例，全部基于 `examples/_fixture_kb/` 里**虚构**的 LM-Demo 机型与 Studio-Demo 软件。它们演示的是流程与格式，不是真实产品事实。

| 示例 | 类型 |
|---|---|
| `machine_training_example/` | 机器功能教学 |
| `product_unboxing_example/` | 产品开箱 |
| `service_troubleshooting_example/` | 售后排障 |
| `software_tutorial_example/` | 软件教学 |

验收（对每个示例运行 `check_run.py`，全部通过）：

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
