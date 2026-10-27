# 关卡前自查

每个关卡（Proposal、Script、Scene Plan）交给用户之前，先自己过一遍。自查的目的不是「看起来没问题」，而是把用户会发现的问题提前发现。

## 三条原则

1. **准确**：每条问题指向具体字段或镜号。「脚本有点长」不算，「S04 旁白 3 句、只有 8 秒」算。
2. **完整**：发现一处错误，全文扫同类。一处旁白念了光标动作，其余段落都查一遍。
3. **建设性**：每条问题附修法。给不出修法的降级为「疑问」，写进给用户的待确认。

## 先跑脚本

```bash
python scripts/check_run.py runs/<run_id>
```

脚本报错全部清零再往下。脚本只查结构，不查内容对不对。

## Research（不设关卡，但要自查）

- [ ] 每条 confirmed claim 的 `evidence_excerpt` 打开快照能找到原句。
- [ ] 必确认项覆盖度里没有 missing；有 pending 的在 gaps 里写清找谁确认。
- [ ] 外部参考全部是 `style_reference`。
- [ ] 软件 UI 类 claim 都带版本。
- [ ] 给用户的摘要：几篇资料、几条结论、几个待确认，一段话。

## Proposal

- [ ] `core_goal` 一句话说清观众看完能做什么。
- [ ] 推荐方案的 outline 时长相加等于目标时长。
- [ ] `information_boundary.confirmed` 只列 confirmed claim；`pending` 列了所有阻碍 script 的 gap。
- [ ] 备选方案最多两个，差异在结构或素材比例，不在情绪。
- [ ] 没有为了「电影感」加的段落。教学、排障、软件类以清晰为先。
- [ ] 给用户的问题只问真正要拍板的：选哪个方案、待确认项谁去确认、时长是否接受。

## Script

- [ ] 每段 `expected_result` 具体可观察。
- [ ] 每句含数字、参数、UI 名称、材料能力的话都有 `source_refs`。
- [ ] 旁白讲意图和结果，不讲光标或手的移动。
- [ ] 每段口播与屏幕文字都有 `en`，英文按口播习惯写短句，不是逐字翻译；数字、单位、UI 名称与中文一致。
- [ ] 机器与售后类：`global_safety_note` 有；该有 `risk_note` 的段落有。
- [ ] 排障类：停止条件出现至少两次。
- [ ] 开箱与宣传类：逐句对照 `not_claimable`。
- [ ] 引用了 pending claim 的段落都有 `pending_items`。
- [ ] 没有 AI 视频提示词、没有「电影感」描述。

## Scene Plan

- [ ] 每镜头一个 `material_mode`，含义与 `scene_plan_rules.md` 一致。
- [ ] 每个 `screen_recording` 镜头有 steps 与 expected_ui_result。
- [ ] 漏步检查零错误：被引用的流程结论每一步都有镜头，或在 `skipped_steps` 里写了原因。
- [ ] 口播 `en` 与脚本段落一致；`sfx` 只出现在真正需要的镜头；每条屏幕文字有显示建议。
- [ ] 位置关系类镜头用正俯拍；对比镜头同机位。
- [ ] 每个实拍镜头的 `shooting` 四项都能让没见过这台机器的摄影照着摆：相机在哪、框住什么、对准哪、起幅落幅。`visual_action` 里没有机位，`shooting` 里没有动作。
- [ ] `pending_items` 只有阻碍执行的项。
- [ ] `global_notes` 有拍摄 / 录屏通用要求。
- [ ] 素材模式时长分布与 proposal 的 `material_mix` 差距在 15 个百分点以内，或说明原因。

## 交给用户时怎么说

一段摘要 + 待确认清单 + 一个明确的问题。不要把整份产物贴进对话；用户会打开文件看。
