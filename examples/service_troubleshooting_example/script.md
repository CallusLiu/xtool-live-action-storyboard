# LM-Demo 作业中不出光自查（示例） · 脚本

内容类型：service_troubleshooting ｜ 目标时长：180s ｜ 段落数：11 ｜ run：service_troubleshooting_example

> ⚠ **全片安全提示 / 停止条件**：全片前提：停止当前任务并关闭机器电源，等待至少 5 分钟让模组冷却，佩戴护目镜；上盖开启期间不要给机器上电出光。不得拆开激光模组外壳，不得在上盖开启状态下强制出光测试。出现镜片有裂痕或烧蚀点、模组有烧焦气味或外壳变色、排线插头针脚变黑、5 步全部检查后仍不出光中的任一情况，停止自查，联系售后。（依据 C04–C06、C13–C19）

## 时间表

| 段落 | 时间码 | 时长 | 标题 | 依据 |
|---|---|---|---|---|
| S01 | 00:00.0–00:05.0 | 5s | 片头 | 无产品事实 |
| S02 | 00:05.0–00:25.0 | 20s | 症状确认 | C01, C02, C03, C30 |
| S03 | 00:25.0–00:45.0 | 20s | 前置检查 | C04, C05, C06, C21 |
| S04 | 00:45.0–00:55.0 | 10s | 停止条件（第一次） | C13, C14, C15, C16, C17, C18, C19 |
| S05 | 00:55.0–01:15.0 | 20s | 步骤 1 · 上盖与磁吸传感器 | C07, C08, C20 |
| S06 | 01:15.0–01:30.0 | 15s | 步骤 2 · 镜片保护贴 | C09 |
| S07 | 01:30.0–01:50.0 | 20s | 步骤 3 · 镜片烟垢或水雾 | C10, C14 |
| S08 | 01:50.0–02:20.0 | 30s | 步骤 4 · 软件侧功率与图层 | C11, C22, C23, C24, C25, C26 |
| S09 | 02:20.0–02:40.0 | 20s | 步骤 5 · 模组排线 | C12, C16 |
| S10 | 02:40.0–02:57.0 | 17s | 何时停止并联系售后（第二次） | C13, C14, C15, C16, C17, C18, C19 |
| S11 | 02:57.0–03:00.0 | 3s | 片尾 | 无产品事实 |

## 分段

### S01 片头　`00:00.0–00:05.0` · 5s

| | |
|---|---|
| **口播 EN** | （无） |
| **口播 中文** | （无） |
| **屏幕文字 EN** | LM-Demo: No Laser Output During a Job · Self-Check (Sample) |
| **屏幕文字 中文** | LM-Demo 作业中不出光 · 自查（示例） |
| **演示动作** | 通用片头（复用 intro），叠加本片标题。 |
| **预期结果** | 观众知道这是 LM-Demo「作业中不出光」的自查视频。 |
| **资料依据** | 本段不含产品事实 |

### S02 症状确认　`00:05.0–00:25.0` · 20s

| | |
|---|---|
| **口播 EN** | If your LM-Demo is connected, the job has started, and the laser module is moving, but the material shows no marks at all, or only very faint marks, this video is for you. If the machine does not move, the connection fails, or the software shows an error, that is a different problem. Do not follow this video. This procedure applies to firmware v1.4 and above. |
| **口播 中文** | 如果你的 LM-Demo 已经连接、任务已经开始、激光模组在运动，但材料上没有任何加工痕迹，或者痕迹极浅，这条视频适用于你。机器不运动、连接失败、软件报错，属于其他症状，不要按本视频操作。本流程适用于固件 v1.4 及以上。 |
| **屏幕文字 EN** | Symptom: module moves, material shows no marks / very faint marks<br>Not covered: machine does not move · connection fails · software error<br>Firmware: v1.4 and above |
| **屏幕文字 中文** | 症状：模组在动，材料无痕迹 / 痕迹极浅<br>不适用：机器不运动 · 连接失败 · 软件报错<br>适用固件：v1.4 及以上 |
| **演示动作** | 实拍机器运行中模组移动、材料表面无痕迹；文字卡依次列出不适用情形与适用固件。 |
| **预期结果** | 观众能判断自己的症状是否属于本视频范围；症状不符或固件版本不够的观众此时离开。 |
| **资料依据** | C01：「作业中不出光」的症状定义：机器已连接、任务已开始、激光模组在运动，但材料上没有任何加工痕迹，或痕迹极浅。（service/LM-Demo_排障_作业中不出光.md §症状定义）<br>C02：本视频不适用于机器不运动、连接失败、软件报错等其他症状。（service/LM-Demo_排障_作业中不出光.md §症状定义）<br>C03：本排障 SOP 适用于固件 v1.4 及以上；低于 v1.4 须先升级固件再排查。（service/LM-Demo_排障_作业中不出光.md §症状定义）<br>C30【待确认】：观众在开始排查前需要确认 LM-Demo 当前固件版本是否为 v1.4 及以上，但「在哪里查看当前固件版本、如何升级」文档未说明。（service/LM-Demo_排障_作业中不出光.md §症状定义） |
| **待确认** | C30 / gap symptom：如何查看 LM-Demo 当前固件版本、如何升级到 v1.4，文档未说明。本段暂不告诉观众怎么查，待固件 / 售后负责人补充入口后决定是否加一句提示。 |

### S03 前置检查　`00:25.0–00:45.0` · 20s

| | |
|---|---|
| **口播 EN** | Before you check anything, do three things. Stop the current job and switch off the machine. Wait at least five minutes for the module to cool down. Put on your safety glasses. For the whole check: while the lid is open, never power the machine on and fire the laser. |
| **口播 中文** | 开始检查之前，先做三件事：停止当前任务，关闭机器电源；等待至少五分钟，让模组冷却；戴上护目镜。整个检查过程中，只要上盖是打开的，就不要给机器上电出光。 |
| **屏幕文字 EN** | Before you start<br>1 Stop the job. Switch off the machine.<br>2 Wait at least 5 minutes to cool down.<br>3 Wear safety glasses. Lid open: no power, no laser. |
| **屏幕文字 中文** | 前置检查<br>1 停止任务，关闭机器电源<br>2 等待至少 5 分钟冷却<br>3 佩戴护目镜；上盖开启期间不上电出光 |
| **演示动作** | 操作者按下机身右前方的电源键关机；文字卡显示「等待至少 5 分钟冷却」；操作者戴上护目镜。 |
| **预期结果** | 机器已关机，操作者已佩戴护目镜，三条前置条件全部在屏幕上出现过。 |
| **⚠ 风险 / 停止条件** | 本段之后所有动手检查都在断电、冷却后进行；上盖开启期间不要给机器上电出光。 |
| **资料依据** | C04：前置条件 1：停止当前任务，关闭机器电源。（service/LM-Demo_排障_作业中不出光.md §前置条件）<br>C05：前置条件 2：关机后等待至少 5 分钟让模组冷却。（service/LM-Demo_排障_作业中不出光.md §前置条件）<br>C06：前置条件 3：佩戴护目镜；上盖开启期间不要给机器上电出光。（service/LM-Demo_排障_作业中不出光.md §前置条件）<br>C21：LM-Demo 电源键位于机身右前方（前置条件「关闭机器电源」镜头的动作依据）。（machines/LM-Demo_快速上手指南.md §2 开机） |

### S04 停止条件（第一次）　`00:45.0–00:55.0` · 10s

| | |
|---|---|
| **口播 EN** | First, remember four situations where you stop right away. The lens has a crack or a burn mark. The module smells burnt, or its housing is discolored. The pins on the cable connector have turned black. Or there is still no laser output after all five steps. If you see any one of these, stop here and contact support. |
| **口播 中文** | 先记住四种要立刻停下的情况：镜片有裂痕或烧蚀点，模组有烧焦气味或外壳变色，排线插头针脚变黑，五步全部检查后仍不出光。出现任何一条，停止自查，联系售后。 |
| **屏幕文字 EN** | If any of these applies, stop here and contact support:<br>· Lens has a crack or burn mark<br>· Module smells burnt or housing is discolored<br>· Cable connector pins have turned black<br>· Still no laser output after all 5 steps<br>Never: open the laser module housing · force the laser to fire with the lid open |
| **屏幕文字 中文** | 出现任一情况，停止自查，联系售后：<br>· 镜片有裂痕或烧蚀点<br>· 模组有烧焦气味或外壳变色<br>· 排线插头针脚变黑<br>· 5 步全部检查后仍不出光<br>禁止：拆开激光模组外壳 · 上盖开启状态下强制出光测试 |
| **演示动作** | 文字卡逐条出现 4 条停止条件与 2 条禁止事项，停留到读完。 |
| **预期结果** | 观众在动手前就知道哪些情况必须停止、哪两件事绝对不能做。 |
| **⚠ 风险 / 停止条件** | 禁止事项只用文字与口播，不实拍任何禁止动作。 |
| **资料依据** | C13：出现任一停止条件时，应停止自查并联系售后。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C14：停止条件 1：镜片有裂痕或烧蚀点。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C15：停止条件 2：模组有烧焦气味或外壳变色。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C16：停止条件 3：排线插头针脚变黑。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C17：停止条件 4：以上 5 步全部检查后仍不出光。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C18：禁止事项 1：不得拆开激光模组外壳。（service/LM-Demo_排障_作业中不出光.md §禁止事项）<br>C19：禁止事项 2：不得在上盖开启状态下强制出光测试。（service/LM-Demo_排障_作业中不出光.md §禁止事项） |

### S05 步骤 1 · 上盖与磁吸传感器　`00:55.0–01:15.0` · 20s

| | |
|---|---|
| **口播 EN** | Step one: check the lid. If the lid is not fully closed, the machine will move but will not fire. First, make sure the lid is completely closed. Then look at the lid's magnetic sensor for anything blocking it. If there is debris, clear it, close the lid again, and run the job again. Still no output? Go to step two. |
| **口播 中文** | 第一步，检查上盖。上盖没有完全到位时，机器只会运动，不会出光。先确认上盖完全闭合，再看上盖磁吸传感器的位置有没有异物。有异物就清理干净，重新关好上盖，再试一次。仍然不出光，进入第二步。 |
| **屏幕文字 EN** | Step 1 / 5　Is the lid fully closed? Anything blocking the magnetic sensor?<br>Check: lid not closed → moves, no laser<br>Fix: clear the sensor area, close the lid again |
| **屏幕文字 中文** | 步骤 1 / 5　上盖是否完全闭合？磁吸传感器位置有无异物？<br>判断：上盖没到位 → 只运动不出光<br>处理：清理传感器位置，重新关盖 |
| **演示动作** | 特写上盖边缘与机身接合处，操作者手压上盖确认闭合；箭头标出磁吸传感器位置；操作者清理异物后重新关好上盖。 |
| **预期结果** | 观众知道要看上盖的两处（闭合状态、传感器位置），并知道清理后重新关盖再试。 |
| **⚠ 风险 / 停止条件** | 检查在断电状态下进行；不得在上盖开启状态下强制出光测试（禁止事项 2）。 |
| **资料依据** | C07：诊断步骤必须按顺序进行，每步确认后再进行下一步。（service/LM-Demo_排障_作业中不出光.md §诊断步骤）<br>C08：步骤 1：检查上盖是否完全闭合、上盖磁吸传感器位置是否有异物；判断依据是上盖没有到位时机器只运动不出光；处理为清理传感器位置并重新关盖。（service/LM-Demo_排障_作业中不出光.md §诊断步骤 表格第 1 行）<br>C20：LM-Demo 上盖未关闭时机器不会出光（快速上手指南对步骤 1 判断依据的佐证）。（machines/LM-Demo_快速上手指南.md §3 放置材料与对焦） |
| **待确认** | gap diagnosis_steps：SOP 只写「每步确认后再进行下一步」，未写明每步处理后是否立即重新试运行；本段及步骤 2–5 的「再试一次」表述待售后确认。 |

### S06 步骤 2 · 镜片保护贴　`01:15.0–01:30.0` · 15s

| | |
|---|---|
| **口播 EN** | Step two: look under the module lens for a protective film that has not been removed. On a new machine, this is the most common cause. If the film is there, peel it off and run the job again. Still no output? Go to step three. |
| **口播 中文** | 第二步，看模组镜片下方有没有保护贴没撕。新机第一次使用，这是最常见的原因。有保护贴就撕掉，再试一次；仍然不出光，进入第三步。 |
| **屏幕文字 EN** | Step 2 / 5　Protective film still on under the lens?<br>Most common on a new machine<br>Fix: peel off the film |
| **屏幕文字 中文** | 步骤 2 / 5　镜片下方是否有保护贴未撕？<br>新机首次使用最常见<br>处理：撕掉保护贴 |
| **演示动作** | 低角度特写模组下方镜片，局部放大保护贴边缘；操作者在断电状态下撕掉保护贴。 |
| **预期结果** | 观众知道保护贴在镜片下方、长什么样，以及撕掉即可。 |
| **⚠ 风险 / 停止条件** | 断电、冷却后再靠近模组下方操作；不得拆开激光模组外壳（禁止事项 1）。 |
| **资料依据** | C09：步骤 2：检查模组镜片下方是否有保护贴未撕；这是新机首次使用最常见的原因；处理为撕掉保护贴。（service/LM-Demo_排障_作业中不出光.md §诊断步骤 表格第 2 行） |

### S07 步骤 3 · 镜片烟垢或水雾　`01:30.0–01:50.0` · 20s

| | |
|---|---|
| **口播 EN** | Step three: look at the lens itself. Smoke residue or fogging on the lens cuts the power sharply. Use a lint-free cloth with pure alcohol, and wipe gently in one direction. Caution: if the lens has a crack or a burn mark, do not wipe it. Stop here and contact support. After cleaning, run the job again. Still no output? Go to step four. |
| **口播 中文** | 第三步，看镜片本身。镜片有烟垢或水雾，能量会大幅下降。用无尘布蘸无水酒精，朝一个方向轻轻擦。注意：如果镜片有裂痕或烧蚀点，不要擦，停止自查，联系售后。擦完再试一次，仍然不出光，进入第四步。 |
| **屏幕文字 EN** | Step 3 / 5　Smoke residue or fog on the lens?<br>Check: fogged lens → power drops sharply<br>Fix: lint-free cloth + pure alcohol, wipe gently in one direction<br>⚠ Crack or burn mark: stop, contact support |
| **屏幕文字 中文** | 步骤 3 / 5　镜片是否有烟垢或水雾？<br>判断：镜片发雾 → 能量大幅下降<br>处理：无尘布蘸无水酒精，单向轻擦<br>⚠ 有裂痕或烧蚀点：停止，联系售后 |
| **演示动作** | 特写镜片表面，局部放大发雾区域；操作者用无尘布蘸无水酒精单向轻擦镜片。 |
| **预期结果** | 观众能分辨发雾与正常镜片，知道单向轻擦，并知道裂痕 / 烧蚀点是停止条件。 |
| **⚠ 风险 / 停止条件** | 全程断电；镜片有裂痕或烧蚀点时不要擦拭，停止自查联系售后（停止条件 1）；不得拆开激光模组外壳（禁止事项 1）。 |
| **资料依据** | C10：步骤 3：检查镜片是否有烟垢或水雾；判断依据是镜片发雾会使能量大幅下降；处理为用无尘布蘸无水酒精单向轻擦。（service/LM-Demo_排障_作业中不出光.md §诊断步骤 表格第 3 行）<br>C14：停止条件 1：镜片有裂痕或烧蚀点。（service/LM-Demo_排障_作业中不出光.md §停止条件） |

### S08 步骤 4 · 软件侧功率与图层　`01:50.0–02:20.0` · 30s

| | |
|---|---|
| **口播 EN** | Step four: check the layer in Studio-Demo. In the Layers panel, click the layer. The Processing Parameters panel below shows three options: Engrave, Cut, and Display Only. A layer set to Display Only is skipped during the job. Switch to Cut and look at the power field. If it shows 0%, that is the cause. Enter the power from your material settings table, then click Preview. If there is no yellow banner at the top saying a layer has zero power, the fix worked. |
| **口播 中文** | 第四步，检查 Studio-Demo 里的图层。在「图层」面板点击该图层，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个选项；设为「仅显示」的图层在加工时会被忽略。切到「切割」，看功率输入框：显示 0%，就是原因。按材料参数表填入功率，再点「预览」，顶部没有「存在功率为 0 的图层」的黄色提示条，就改好了。 |
| **屏幕文字 EN** | Step 4 / 5　Studio-Demo 2.3.x: Is layer power 0%? Is the layer set to Display Only?<br>Check: power field in the parameters panel shows 0%<br>Fix: set the correct power → Preview shows no yellow banner<br>Sample value. Use your own material settings table. |
| **屏幕文字 中文** | 步骤 4 / 5　Studio-Demo 2.3.x：图层功率是否为 0？是否「仅显示」？<br>判断：参数面板功率显示 0%<br>处理：设置正确功率 → 预览无黄色提示条<br>示例值，以你的材料参数表为准 |
| **演示动作** | 录屏：「图层」面板点击图层 → 「加工参数」面板三个选项 → 切换到「切割」→ 功率框显示 0% → 填入 100%（3 mm 椴木胶合板切割示例值）→ 点击「预览」，核对顶部无黄色提示条。 |
| **预期结果** | 观众知道在哪两处看（加工方式、功率框），以及改完后如何用预览核对。 |
| **⚠ 风险 / 停止条件** | 本步只在电脑上操作，机器保持断电；不要为了验证在上盖开启状态下强制出光测试（禁止事项 2）。 |
| **资料依据** | C11：步骤 4：在 Studio-Demo 中检查该图层功率是否为 0，或图层是否被设为「仅显示」；判断依据是参数面板功率显示 0%；处理为设置正确功率。SOP 未注明 Studio-Demo 版本。（service/LM-Demo_排障_作业中不出光.md §诊断步骤 表格第 4 行）<br>C22：Studio-Demo 2.3.x（Windows 10 / 11）：在「图层」面板点击图层后，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个选项。（software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式）<br>C23：Studio-Demo 2.3.x（Windows 10 / 11）：选择「切割」后出现功率、速度、遍数三个输入框；选择「雕刻」后额外出现「线间距」。（software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式）<br>C24：Studio-Demo 2.3.x（Windows 10 / 11）：图层行右侧出现加工方式图标（雕刻为网格、切割为剪刀）；「仅显示」的图层在预览与加工时被忽略。（software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式）<br>C25：Studio-Demo 2.3.x（Windows 10 / 11）：点击「预览」后预览窗口底部显示「预计时长 mm:ss」；若有图层功率为 0，预览窗口顶部出现黄色提示条「存在功率为 0 的图层」。（software/Studio-Demo_导入图片与设置图层_v2.3.md §4 预览）<br>C26：3 mm 椴木胶合板切割参数为功率 100%、速度 6 mm/s、1 遍（步骤 4 录屏中「设置正确功率」的示例值）。（machines/LM-Demo_材料参数表_胶合板.md 参数表「切割」行） |
| **待确认** | 英文界面名待核对：D07 只有中文界面名，「图层」「加工参数」「雕刻」「切割」「仅显示」「预览」「存在功率为 0 的图层」按直译写为 Layers / Processing Parameters / Engrave / Cut / Display Only / Preview / "A layer has 0% power"，录屏与口播定稿前需对照 Studio-Demo 2.3.x 英文界面核对。 |

### S09 步骤 5 · 模组排线　`02:20.0–02:40.0` · 20s

| | |
|---|---|
| **口播 EN** | Step five: check the module cable. See whether the connector is pushed all the way in, and whether it has come loose. If the latches on both sides of the connector are not locked, it is not fully seated. Make sure the machine is switched off. Then push the cable back in until both latches lock. If the connector pins have turned black, do not plug it back in. Stop here and contact support. |
| **口播 中文** | 第五步，检查模组排线。看插头有没有插到底、有没有松脱：插头两侧的卡扣没扣紧，就是没插到底。确认机器已经断电，把排线重新插到底，让两侧卡扣扣紧。如果看到插头针脚变黑，不要再插，停止自查，联系售后。 |
| **屏幕文字 EN** | Step 5 / 5　Is the cable fully seated? Has it come loose?<br>Check: latches on both sides not locked<br>Fix: power off, then push the connector all the way in<br>⚠ Pins turned black: stop, contact support |
| **屏幕文字 中文** | 步骤 5 / 5　排线是否插到底、有无松脱？<br>判断：插头两侧卡扣未扣紧<br>处理：断电后重新插到底<br>⚠ 针脚变黑：停止，联系售后 |
| **演示动作** | 特写模组排线插头，能看到两侧卡扣；箭头标出未扣紧的卡扣；操作者在断电状态下重新插到底。 |
| **预期结果** | 观众能看出卡扣扣紧与未扣紧的区别，知道必须断电后再插，并知道针脚变黑是停止条件。 |
| **⚠ 风险 / 停止条件** | 必须在断电状态下插拔排线；针脚变黑立即停止联系售后（停止条件 3）；不得拆开激光模组外壳（禁止事项 1）。 |
| **资料依据** | C12：步骤 5：检查模组排线是否插到底、有无松脱；判断依据是插头两侧卡扣未扣紧；处理为断电后重新插到底。（service/LM-Demo_排障_作业中不出光.md §诊断步骤 表格第 5 行）<br>C16：停止条件 3：排线插头针脚变黑。（service/LM-Demo_排障_作业中不出光.md §停止条件） |

### S10 何时停止并联系售后（第二次）　`02:40.0–02:57.0` · 17s

| | |
|---|---|
| **口播 EN** | If you have done all five steps and there is still no laser output, stop here and contact support. One more time: a crack or burn mark on the lens, a burnt smell or discolored housing on the module, or blackened pins on the cable connector. Any one of these means stop. Never open the laser module housing. Never force the laser to fire with the lid open. |
| **口播 中文** | 五步都检查完仍然不出光，停止自查，联系售后。再提醒一次：镜片有裂痕或烧蚀点、模组有烧焦气味或外壳变色、排线插头针脚变黑，任何一条都要停下。不要拆开激光模组外壳，不要在上盖开启时强制出光测试。 |
| **屏幕文字 EN** | Stop here and contact support:<br>☐ Lens has a crack or burn mark<br>☐ Module smells burnt or housing is discolored<br>☐ Cable connector pins have turned black<br>☐ Still no laser output after all 5 steps<br>Never: open the laser module housing · force the laser to fire with the lid open<br>Contact support: [entry point TBD] |
| **屏幕文字 中文** | 停止自查，联系售后：<br>☐ 镜片有裂痕或烧蚀点<br>☐ 模组有烧焦气味或外壳变色<br>☐ 排线插头针脚变黑<br>☐ 5 步全部检查后仍不出光<br>禁止：拆开激光模组外壳 · 上盖开启状态下强制出光测试<br>联系售后：【入口待确认】 |
| **演示动作** | 文字卡逐条出现 4 条停止条件与 2 条禁止事项；最后一行显示售后联系入口。 |
| **预期结果** | 观众知道 4 种必须停止的情况和 2 条禁止事项，并知道去哪里联系售后。 |
| **⚠ 风险 / 停止条件** | 禁止事项只用文字与口播，不实拍任何禁止动作。 |
| **资料依据** | C13：出现任一停止条件时，应停止自查并联系售后。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C14：停止条件 1：镜片有裂痕或烧蚀点。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C15：停止条件 2：模组有烧焦气味或外壳变色。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C16：停止条件 3：排线插头针脚变黑。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C17：停止条件 4：以上 5 步全部检查后仍不出光。（service/LM-Demo_排障_作业中不出光.md §停止条件）<br>C18：禁止事项 1：不得拆开激光模组外壳。（service/LM-Demo_排障_作业中不出光.md §禁止事项）<br>C19：禁止事项 2：不得在上盖开启状态下强制出光测试。（service/LM-Demo_排障_作业中不出光.md §禁止事项） |
| **待确认** | gap after_sales_contact：售后联系入口（电话 / 工单 / 官网 / 邮箱）文档未给出，本段最后一行暂以【入口待确认】占位，成片前必须由售后团队确认。 |

### S11 片尾　`02:57.0–03:00.0` · 3s

| | |
|---|---|
| **口播 EN** | （无） |
| **口播 中文** | （无） |
| **屏幕文字 EN** | （无） |
| **屏幕文字 中文** | （无） |
| **演示动作** | 通用片尾（复用 outro）。 |
| **预期结果** | 视频自然结束。 |
| **资料依据** | 本段不含产品事实 |

## 英文口播全文（配音稿）

**S02** `00:05.0` If your LM-Demo is connected, the job has started, and the laser module is moving, but the material shows no marks at all, or only very faint marks, this video is for you. If the machine does not move, the connection fails, or the software shows an error, that is a different problem. Do not follow this video. This procedure applies to firmware v1.4 and above.

**S03** `00:25.0` Before you check anything, do three things. Stop the current job and switch off the machine. Wait at least five minutes for the module to cool down. Put on your safety glasses. For the whole check: while the lid is open, never power the machine on and fire the laser.

**S04** `00:45.0` First, remember four situations where you stop right away. The lens has a crack or a burn mark. The module smells burnt, or its housing is discolored. The pins on the cable connector have turned black. Or there is still no laser output after all five steps. If you see any one of these, stop here and contact support.

**S05** `00:55.0` Step one: check the lid. If the lid is not fully closed, the machine will move but will not fire. First, make sure the lid is completely closed. Then look at the lid's magnetic sensor for anything blocking it. If there is debris, clear it, close the lid again, and run the job again. Still no output? Go to step two.

**S06** `01:15.0` Step two: look under the module lens for a protective film that has not been removed. On a new machine, this is the most common cause. If the film is there, peel it off and run the job again. Still no output? Go to step three.

**S07** `01:30.0` Step three: look at the lens itself. Smoke residue or fogging on the lens cuts the power sharply. Use a lint-free cloth with pure alcohol, and wipe gently in one direction. Caution: if the lens has a crack or a burn mark, do not wipe it. Stop here and contact support. After cleaning, run the job again. Still no output? Go to step four.

**S08** `01:50.0` Step four: check the layer in Studio-Demo. In the Layers panel, click the layer. The Processing Parameters panel below shows three options: Engrave, Cut, and Display Only. A layer set to Display Only is skipped during the job. Switch to Cut and look at the power field. If it shows 0%, that is the cause. Enter the power from your material settings table, then click Preview. If there is no yellow banner at the top saying a layer has zero power, the fix worked.

**S09** `02:20.0` Step five: check the module cable. See whether the connector is pushed all the way in, and whether it has come loose. If the latches on both sides of the connector are not locked, it is not fully seated. Make sure the machine is switched off. Then push the cable back in until both latches lock. If the connector pins have turned black, do not plug it back in. Stop here and contact support.

**S10** `02:40.0` If you have done all five steps and there is still no laser output, stop here and contact support. One more time: a crack or burn mark on the lens, a burnt smell or discolored housing on the module, or blackened pins on the cable connector. Any one of these means stop. Never open the laser module housing. Never force the laser to fire with the lid open.

合计 180s ／ 目标 180s
