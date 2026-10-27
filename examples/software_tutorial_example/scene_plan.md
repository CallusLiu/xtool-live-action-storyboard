# Studio-Demo v2.3 导入图片并设置图层加工方式（示例） · 分镜与素材需求表

内容类型：software_tutorial ｜ 成片时长：150s ｜ 镜头数：15 ｜ run：software_tutorial_example

## 全片通用要求

- 录屏分辨率 1920 × 1080，缩放 100%，隐藏桌面图标与通知。（D05 §录屏通用要求）
- 系统语言与软件语言一致，录制前关闭其他软件。（D05 §录屏通用要求）
- 每一步操作前停顿 1 秒，让观众看到起点。（D05 §录屏通用要求）
- 录屏前核对 Studio-Demo「关于」窗口版本为 2.3.x、系统为 Windows 10 / 11；界面与 D01 文档不一致时停下反馈，不要硬录。
- 全部录屏镜头在同一台电脑、同一个工程文件、同一张示例图片上完成，不中途换素材。
- 录屏里不得出现真实用户数据、账号或含人名的文件路径；文件对话框中的路径用 blur_mask 遮盖或使用干净的演示目录。
- 同屏最多两个注意力提示（highlight_box / arrow / step_label / keystroke_badge / blur_mask / zoom），动作完成后立刻撤掉。
- 局部放大参考：小按钮与图标 2.0–3.0 倍并保留周边；对话框 1.4–2.0 倍完整显示；整页结果 1.0–1.3 倍。
- 菜单与面板切换不加转场动画。

## 分镜表

| 镜号 | 成片时间码 | 镜头目的 | 画面与动作 | 拍摄方式 | 口播 / 声音 | 屏幕文字 | material_mode | 素材需求 | 资料依据 | 待确认项 |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 00:00.0–00:05.0 (5s) | 让观众知道这是一条对外正式视频。 | 通用片头。 |  |  |  | reuse | 复用通用片头资产 intro（5 s），原样使用。<br>复用资产：intro | C13 通用片头资产 id 为 intro，时长 5 s，用于所有对外视频开头。 |  |
| 02 | 00:05.0–00:10.0 (5s) | 让观众先看到做完后的界面，知道三步的终点长什么样。 | Studio-Demo 完成态界面静止停留：画布中央有示例图片，右侧「图层」面板中该图层行右侧是剪刀图标，预览窗口打开、底部显示「预计时长 mm:ss」。 |  | EN: By the end of this video, your image will be on the canvas, its layer will show the cut icon, and the Preview window will give you an estimated time.<br>中: 这条视频做完，图片会出现在画布上，它所在的图层带着切割图标，预览窗口给出预计时长。 | EN: Import image → Set processing mode → Check in Preview<br>中: 导入图片 → 设置加工方式 → 预览核对<br>建议: 白字半透明黑底 · 底部居中 · 中号字幕 · 淡入停留至镜尾 | screen_recording | 录屏：先按镜 04–10 的步骤把工程做完，再录 5 秒完成态静止画面（预览窗口保持打开）。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 提前完成导入示例图片、图层设为「切割」、打开预览窗口；2. 画面不做任何操作，静止录制 5 秒<br>预期界面：画布中央有图片；「图层」面板中该图层行右侧为剪刀图标；预览窗口底部显示「预计时长 mm:ss」，顶部无黄色提示条<br>速度：realtime | C04 导入后图片出现在画布中央，四周有蓝色选择框和 8 个缩放手柄；右侧「图层」面板新…<br>C07 设置加工方式后，图层行右侧出现加工方式图标（雕刻为网格、切割为剪刀）；「仅显示」…<br>C09 预览窗口底部显示「预计时长 mm:ss」；若有图层功率为 0，预览窗口顶部出现黄… | gap demo_asset：示例图片文件名 / 格式 / 尺寸未定，全片录屏共用同一张，需先拿到素材。<br>英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 03 | 00:10.0–00:14.0 (4s) | 让观众知道进入第 1 步，并看到入口路径与快捷键。 | 步骤编号卡：「第 1 步 导入图片」，下方一行「「文件」→「导入」　Ctrl+I」。 |  | EN: In Studio-Demo 2.3 for Windows, go to File → Import, or press Ctrl+I.<br>中: 在 Windows 版 Studio-Demo 2.3 里，从顶部菜单「文件」选「导入」，或者按 Ctrl+I。 | EN: Step 1 Import an image　File → Import　Ctrl+I<br>中: 第 1 步 导入图片　「文件」→「导入」　Ctrl+I<br>建议: 白字深色底 · 画面居中 · 大标题 + 中号路径行 · 淡入停留至镜尾 | composite | 合成：bg-loop 底图 + 步骤编号卡文字「第 1 步 导入图片」+ 路径行「「文件」→「导入」　Ctrl+I」；只写 Windows 快捷键。 | C02 Studio-Demo 2.3.x（Windows）导入图片的入口是顶部菜单「文…<br>C18 外部软件教程视频常见形式：每步开头叠一张 3–4 秒的步骤编号卡，点击位置用高亮… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 04 | 00:14.0–00:30.0 (16s) | 让观众看到导入的完整操作和导入成功后的界面。 | 点开顶部菜单「文件」，点「导入」，文件对话框中选择示例图片并打开；图片出现在画布中央，右侧「图层」面板新增一行。 |  | EN: Pick a PNG, JPG, SVG or DXF. The image lands in the center of the canvas, and a new row appears in the Layers panel on the right.<br>中: 选一张 PNG、JPG、SVG 或 DXF。图片会出现在画布中央，右侧「图层」面板多出一行。<br>音效: 「文件」「导入」「打开」三次轻点击声；图片出现在画布时一声轻提示音 | EN: Supports PNG / JPG / SVG / DXF<br>中: 支持 PNG / JPG / SVG / DXF<br>建议: 白字黑底 · 底部居中 · 小号标注 · 文件对话框打开时淡入停留 3 s | screen_recording | 录屏：从空白工程开始，完整录下导入过程，文件对话框中的目录路径需干净或用 blur_mask 遮盖。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 点击顶部菜单「文件」；2. 点击「导入」；3. 在文件对话框中选择示例图片，点击打开；4. 停留 3 秒，让观众看清画布与「图层」面板的变化<br>预期界面：图片出现在画布中央，四周有蓝色选择框和 8 个缩放手柄；右侧「图层」面板新增一行，颜色为自动分配<br>速度：realtime<br>标注：highlight_box、blur_mask | C01 本教程适用软件为 Studio-Demo 2.3.x，操作系统为 Windows…<br>C02 Studio-Demo 2.3.x（Windows）导入图片的入口是顶部菜单「文…<br>C03 Studio-Demo 2.3.x 导入支持的图片格式为 PNG、JPG、SVG…<br>C04 导入后图片出现在画布中央，四周有蓝色选择框和 8 个缩放手柄；右侧「图层」面板新… | gap demo_asset：示例图片文件名 / 格式 / 尺寸未定，需先拿到素材。<br>英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 05 | 00:30.0–00:34.0 (4s) | 让观众知道进入第 2 步。 | 步骤编号卡：「第 2 步 设置图层加工方式」，下方一行「「图层」面板 → 「加工参数」」。 |  | EN: Next, click the layer in the Layers panel on the right.<br>中: 接下来在右侧「图层」面板点一下这个图层。 | EN: Step 2 Set the layer processing mode　Layers panel → Processing Parameters<br>中: 第 2 步 设置图层加工方式　「图层」面板 → 「加工参数」<br>建议: 白字深色底 · 画面居中 · 大标题 + 中号路径行 · 淡入停留至镜尾 | composite | 合成：bg-loop 底图 + 步骤编号卡文字「第 2 步 设置图层加工方式」+ 路径行「「图层」面板 → 「加工参数」」。 | C05 在「图层」面板点击图层后，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个…<br>C18 外部软件教程视频常见形式：每步开头叠一张 3–4 秒的步骤编号卡，点击位置用高亮… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 06 | 00:34.0–00:50.0 (16s) | 让观众看到点击图层后「加工参数」面板从哪里出现、有哪三个选项。 | 在右侧「图层」面板点击刚导入图片所在的图层行，下方出现「加工参数」面板，显示「雕刻」「切割」「仅显示」。 |  | EN: The Processing Parameters panel opens below it, with three options: Engrave, Cut, and Display Only.<br>中: 下方会出现「加工参数」面板，有「雕刻」「切割」「仅显示」三个选项。<br>音效: 点击图层行一声轻点击声 |  | screen_recording | 录屏：接镜 04 的工程状态，点击图层行后停留，让「加工参数」面板完整入镜；对三个选项做一次 highlight_box。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 在右侧「图层」面板点击示例图片所在的图层行；2. 停留 3 秒，让「加工参数」面板与三个选项看清<br>预期界面：「图层」面板下方出现「加工参数」面板，显示「雕刻」「切割」「仅显示」三个选项<br>速度：realtime<br>标注：highlight_box | C05 在「图层」面板点击图层后，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 07 | 00:50.0–01:05.0 (15s) | 让观众看到选「切割」后出现的三个输入框，以及填入数值的过程。 | 在「加工参数」面板点击「切割」，面板出现功率、速度、遍数三个输入框；依次填入演示数值。 |  | EN: Choose Cut. Three fields appear: Power, Speed, and Passes. Enter the values you want to use.<br>中: 选「切割」，面板里出现功率、速度、遍数三个输入框，填入你要用的数值。<br>音效: 点击「切割」一声轻点击声；加速键入段不配键盘声 | EN: Choose Cut → Power / Speed / Passes<br>中: 选「切割」→ 功率 / 速度 / 遍数<br>建议: 白字黑底 · 底部居中 · 中号字幕 · 点击「切割」后淡入停留 4 s | screen_recording | 录屏：点击「切割」实时；三个输入框的键入过程可加速。数值由 gap process_parameters 给出后再录。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 在「加工参数」面板点击「切割」；2. 停留 2 秒，让功率、速度、遍数三个输入框看清；3. 依次在功率、速度、遍数输入框填入演示数值（键入过程 speed_up）<br>预期界面：选择「切割」后面板出现功率、速度、遍数三个输入框；填入数值后输入框显示所填数值<br>速度：speed_up<br>标注：highlight_box | C06 选择「切割」后出现功率、速度、遍数三个输入框；选择「雕刻」后额外出现「线间距」。 | gap process_parameters：功率、速度、遍数要填的演示数值未定，录屏前由产品负责人 / 示例工艺组给出。<br>英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 08 | 01:05.0–01:15.0 (10s) | 让观众看清图层行右侧的剪刀图标，知道这是「已设为切割」的核对点。 | 取镜 07 结束时的画面，局部放大「图层」面板中该图层行右侧的剪刀图标；右侧叠核对文字卡「剪刀 = 切割　「仅显示」= 预览与加工时忽略」。 |  | EN: Back in the layer row, a scissors icon shows up on the right. That means this layer is set to cut. If you choose Display Only instead, Preview and processing will skip it.<br>中: 回到图层行看右侧，出现了剪刀图标，说明这一层已经是切割；如果选的是「仅显示」，预览和加工都会跳过它。 | EN: Scissors = Cut　Display Only = ignored in Preview and processing<br>中: 剪刀 = 切割　「仅显示」= 预览与加工时忽略<br>建议: 白字半透明黑底 · 右侧 · 中号字幕 · 两行逐条出现，停留至镜尾 | composite | 合成：镜 07 末帧局部放大 2.0–3.0 倍（保留图层行周边）+ 核对文字卡两行；只用 zoom 一个注意力提示。 | C07 设置加工方式后，图层行右侧出现加工方式图标（雕刻为网格、切割为剪刀）；「仅显示」… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 09 | 01:15.0–01:19.0 (4s) | 让观众知道进入第 3 步。 | 步骤编号卡：「第 3 步 预览核对」，下方一行「顶部工具栏「预览」」。 |  | EN: Finally, click Preview in the top toolbar.<br>中: 最后点顶部工具栏的「预览」。 | EN: Step 3 Check in Preview　Preview in the top toolbar<br>中: 第 3 步 预览核对　顶部工具栏「预览」<br>建议: 白字深色底 · 画面居中 · 大标题 + 中号路径行 · 淡入停留至镜尾 | composite | 合成：bg-loop 底图 + 步骤编号卡文字「第 3 步 预览核对」+ 路径行「顶部工具栏「预览」」。 | C08 点击顶部工具栏「预览」按钮会弹出预览窗口，显示加工路径和预计时长。<br>C18 外部软件教程视频常见形式：每步开头叠一张 3–4 秒的步骤编号卡，点击位置用高亮… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 10 | 01:19.0–01:35.0 (16s) | 让观众看到预览窗口弹出、加工路径与底部预计时长。 | 点击顶部工具栏「预览」按钮，弹出预览窗口，显示加工路径；窗口底部显示「预计时长 mm:ss」。 |  | EN: The Preview window shows the processing path, with the estimated time at the bottom. Once you see it, your settings are in.<br>中: 弹出的预览窗口会显示加工路径，底部给出预计时长，看到它就说明设置生效了。<br>音效: 点击「预览」一声轻点击声；「预计时长」出现时一声轻提示音 |  | screen_recording | 录屏：点击「预览」实时；若预览生成有等待时间，等待段 cut 掉；预览窗口出现后停留 4 秒。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 点击顶部工具栏「预览」按钮；2. 等待预览窗口弹出（等待过程 cut）；3. 停留 4 秒，让加工路径与底部「预计时长 mm:ss」看清<br>预期界面：弹出预览窗口，显示加工路径；窗口底部显示「预计时长 mm:ss」；顶部没有黄色提示条<br>速度：realtime<br>标注：highlight_box、zoom | C08 点击顶部工具栏「预览」按钮会弹出预览窗口，显示加工路径和预计时长。<br>C09 预览窗口底部显示「预计时长 mm:ss」；若有图层功率为 0，预览窗口顶部出现黄… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 11 | 01:35.0–01:40.0 (5s) | 让观众记住两个核对信号：预计时长 = 成功，黄色提示条 = 有图层功率为 0。 | 结果核对文字卡两行：「底部「预计时长 mm:ss」= 设置生效」「顶部黄色提示条「存在功率为 0 的图层」= 回「加工参数」改功率」。 |  | EN: If a yellow bar at the top says a layer has power set to 0, go back to Processing Parameters, change the power, and preview again.<br>中: 如果窗口顶部出现黄色提示条「存在功率为 0 的图层」，回到「加工参数」把功率改掉再预览。 | EN: Bottom: Estimated time mm:ss = settings applied　Yellow bar at top (a layer has power 0) = go back to Processing Parameters and change the power<br>中: 底部「预计时长 mm:ss」= 设置生效　顶部黄色提示条「存在功率为 0 的图层」= 回「加工参数」改功率<br>建议: 白字深色底 · 画面居中 · 中号字幕 · 两行逐条出现，停留至镜尾 | composite | 合成：bg-loop 底图 + 两行核对文字卡；不需要额外录一段功率为 0 的画面，文字卡按文档措辞写。 | C09 预览窗口底部显示「预计时长 mm:ss」；若有图层功率为 0，预览窗口顶部出现黄… | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 12 | 01:40.0–01:55.0 (15s) | 让观众看到「导入后看不到图片」的症状和 Ctrl+0 恢复后的画面。 | 画布处于缩放过大的状态，画面里看不到图片；按 Ctrl+0 后画布视图恢复，图片重新可见。 |  | EN: Two common issues. If you can't see the image after importing, the canvas is probably zoomed in too far. Press Ctrl+0 to reset the view.<br>中: 两个常见情况。导入后画布上看不到图片，多半是画布放得太大了，按 Ctrl+0 恢复视图就能看到。<br>音效: 按下 Ctrl+0 一声按键声 | EN: Can't see the image → Ctrl+0 resets the canvas view<br>中: 看不到图片 → Ctrl+0 恢复画布视图<br>建议: 白字黑底 · 底部居中 · 中号字幕 · 按键后淡入停留 3 s | screen_recording | 录屏：先把画布放大到看不到图片（放大过程 cut，不教这个动作），从看不到图片的状态开始录，按 Ctrl+0 实时，恢复后停留 3 秒。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 录制前把画布缩放到看不到图片的状态（此过程不入镜）；2. 从看不到图片的画布开始录，停顿 1 秒；3. 按 Ctrl+0；4. 停留 3 秒，让恢复后的画布视图看清<br>预期界面：按 Ctrl+0 后画布视图恢复，示例图片重新出现在可见范围内<br>速度：realtime<br>标注：keystroke_badge | C10 导入后看不到图片，通常是画布缩放过大，按 Ctrl+0 恢复画布视图。 |  |
| 13 | 01:55.0–02:10.0 (15s) | 让观众看到「加工方式变灰」的症状、锁图标的位置和解锁后的变化。 | 图层处于锁定状态，「加工参数」面板三个选项变灰；点击图层行左侧的锁图标，选项恢复可选。 |  | EN: If the options in Processing Parameters are grayed out, the layer is locked. Click the lock icon on the left of the layer row to unlock it.<br>中: 「加工参数」里的选项变灰点不动，是这个图层被锁住了，点图层行左侧的锁图标解锁。<br>音效: 点击锁图标一声轻点击声 | EN: Processing mode grayed out → click the lock icon on the left of the layer row<br>中: 加工方式变灰 → 点击图层行左侧锁图标解锁<br>建议: 白字黑底 · 底部居中 · 中号字幕 · 点击锁图标后淡入停留 3 s | screen_recording | 录屏：录制前把图层锁定（锁定过程不入镜），从选项变灰的状态开始录；锁图标用 zoom 放大 2.0–3.0 倍。<br>软件：Studio-Demo 2.3.x · Windows 10 / 11<br>步骤：1. 录制前把示例图片所在图层锁定（此过程不入镜）；2. 从「加工参数」三个选项变灰的状态开始录，停顿 1 秒；3. 点击该图层行左侧的锁图标；4. 停留 3 秒，让「加工参数」三个选项恢复可选的变化看清<br>预期界面：点击锁图标后图层解锁，「加工参数」面板中「雕刻」「切割」「仅显示」由灰色恢复为可选<br>速度：realtime<br>标注：zoom、arrow | C11 图层加工方式变灰不可选，是该图层被锁定；点击图层行左侧的锁图标解锁。 | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 14 | 02:10.0–02:27.0 (17s) | 让观众带走三步入口路径；同时作为节奏缓冲，补齐片尾前的时长。 | 要点回顾卡三行逐行出现：「1 「文件」→「导入」」「2 「图层」→「加工参数」→「切割」」「3 「预览」→ 预计时长」。 |  | EN: To recap: File → Import puts the image on the canvas. Layers panel → Processing Parameters, choose Cut. Then click Preview in the toolbar. When you see the estimated time, you're done.<br>中: 回顾一下：「文件」→「导入」把图片放进画布，「图层」面板→「加工参数」选切割，工具栏「预览」看到预计时长就对了。 | EN: 1 File → Import　2 Layers → Processing Parameters → Cut　3 Preview → Estimated time<br>中: 1 「文件」→「导入」　2 「图层」→「加工参数」→「切割」　3 「预览」→ 预计时长<br>建议: 白字深色底 · 画面居中 · 大标题 · 三行逐行出现，间隔约 4 s，停留至镜尾 | composite | 合成：bg-loop 底图 + 三行要点文字，每行间隔约 4 秒出现，最后一行出现后停留到 147 s。 | C02 Studio-Demo 2.3.x（Windows）导入图片的入口是顶部菜单「文…<br>C05 在「图层」面板点击图层后，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个…<br>C08 点击顶部工具栏「预览」按钮会弹出预览窗口，显示加工路径和预计时长。 | 英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。 |
| 15 | 02:27.0–02:30.0 (3s) | 统一收尾。 | 通用片尾。 |  |  |  | reuse | 复用通用片尾资产 outro（3 s），原样使用。<br>复用资产：outro | C14 通用片尾资产 id 为 outro，时长 3 s，用于所有对外视频结尾。 |  |

## 口播全文

| 镜号 | EN | 中文 |
|---|---|---|
| 02 | By the end of this video, your image will be on the canvas, its layer will show the cut icon, and the Preview window will give you an estimated time. | 这条视频做完，图片会出现在画布上，它所在的图层带着切割图标，预览窗口给出预计时长。 |
| 03 | In Studio-Demo 2.3 for Windows, go to File → Import, or press Ctrl+I. | 在 Windows 版 Studio-Demo 2.3 里，从顶部菜单「文件」选「导入」，或者按 Ctrl+I。 |
| 04 | Pick a PNG, JPG, SVG or DXF. The image lands in the center of the canvas, and a new row appears in the Layers panel on the right. | 选一张 PNG、JPG、SVG 或 DXF。图片会出现在画布中央，右侧「图层」面板多出一行。 |
| 05 | Next, click the layer in the Layers panel on the right. | 接下来在右侧「图层」面板点一下这个图层。 |
| 06 | The Processing Parameters panel opens below it, with three options: Engrave, Cut, and Display Only. | 下方会出现「加工参数」面板，有「雕刻」「切割」「仅显示」三个选项。 |
| 07 | Choose Cut. Three fields appear: Power, Speed, and Passes. Enter the values you want to use. | 选「切割」，面板里出现功率、速度、遍数三个输入框，填入你要用的数值。 |
| 08 | Back in the layer row, a scissors icon shows up on the right. That means this layer is set to cut. If you choose Display Only instead, Preview and processing will skip it. | 回到图层行看右侧，出现了剪刀图标，说明这一层已经是切割；如果选的是「仅显示」，预览和加工都会跳过它。 |
| 09 | Finally, click Preview in the top toolbar. | 最后点顶部工具栏的「预览」。 |
| 10 | The Preview window shows the processing path, with the estimated time at the bottom. Once you see it, your settings are in. | 弹出的预览窗口会显示加工路径，底部给出预计时长，看到它就说明设置生效了。 |
| 11 | If a yellow bar at the top says a layer has power set to 0, go back to Processing Parameters, change the power, and preview again. | 如果窗口顶部出现黄色提示条「存在功率为 0 的图层」，回到「加工参数」把功率改掉再预览。 |
| 12 | Two common issues. If you can't see the image after importing, the canvas is probably zoomed in too far. Press Ctrl+0 to reset the view. | 两个常见情况。导入后画布上看不到图片，多半是画布放得太大了，按 Ctrl+0 恢复视图就能看到。 |
| 13 | If the options in Processing Parameters are grayed out, the layer is locked. Click the lock icon on the left of the layer row to unlock it. | 「加工参数」里的选项变灰点不动，是这个图层被锁住了，点图层行左侧的锁图标解锁。 |
| 14 | To recap: File → Import puts the image on the canvas. Layers panel → Processing Parameters, choose Cut. Then click Preview in the toolbar. When you see the estimated time, you're done. | 回顾一下：「文件」→「导入」把图片放进画布，「图层」面板→「加工参数」选切割，工具栏「预览」看到预计时长就对了。 |

## 素材需求汇总

| material_mode | 镜头数 | 时长 | 占比 |
|---|---|---|---|
| shoot 实拍 | 0 | 0s | 0% |
| screen_recording 录屏 | 7 | 98s | 65% |
| reuse 复用 | 2 | 8s | 5% |
| composite 合成 | 6 | 44s | 29% |

## 待确认项（阻碍执行的未知项）

- 镜 02：gap demo_asset：示例图片文件名 / 格式 / 尺寸未定，全片录屏共用同一张，需先拿到素材。
- 镜 02：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 03：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 04：gap demo_asset：示例图片文件名 / 格式 / 尺寸未定，需先拿到素材。
- 镜 04：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 05：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 06：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 07：gap process_parameters：功率、速度、遍数要填的演示数值未定，录屏前由产品负责人 / 示例工艺组给出。
- 镜 07：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 08：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 09：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 10：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 11：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 13：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。
- 镜 14：英文界面名待核对：fixture 文档 D01 只有中文界面名，英文口播 / 屏幕文字中的 File、Import、Layers、Processing Parameters、Engrave、Cut、Display Only、Preview、Estimated time 均为直译，录屏前对照 Studio-Demo 英文界面核对。

## 资料依据索引

| claim | 结论 / 步骤 | 来源 | 权威 | 状态 | 引用镜头 |
|---|---|---|---|---|---|
| **C01** | 本教程适用软件为 Studio-Demo 2.3.x，操作系统为 Windows 10 / 11。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §适用版本 | canonical | confirmed | 04 |
| **C02** | Studio-Demo 2.3.x（Windows）导入图片的入口是顶部菜单「文件」→「导入」，快捷键 Ctrl+I。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §1 导入图片 | canonical | confirmed | 03, 04, 14 |
| **C03** | Studio-Demo 2.3.x 导入支持的图片格式为 PNG、JPG、SVG、DXF。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §1 导入图片 | canonical | confirmed | 04 |
| **C04** | 导入后图片出现在画布中央，四周有蓝色选择框和 8 个缩放手柄；右侧「图层」面板新增一行，颜色自动分配。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §1 导入图片 | canonical | confirmed | 02, 04 |
| **C05** | 在「图层」面板点击图层后，下方「加工参数」面板出现「雕刻」「切割」「仅显示」三个选项。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式 | canonical | confirmed | 05, 06, 14 |
| **C06** | 选择「切割」后出现功率、速度、遍数三个输入框；选择「雕刻」后额外出现「线间距」。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式 | canonical | confirmed | 07 |
| **C07** | 设置加工方式后，图层行右侧出现加工方式图标（雕刻为网格、切割为剪刀）；「仅显示」的图层在预览与加工时被忽略。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §3 设置图层加工方式 | canonical | confirmed | 02, 08 |
| **C08** | 点击顶部工具栏「预览」按钮会弹出预览窗口，显示加工路径和预计时长。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §4 预览 | canonical | confirmed | 09, 10, 14 |
| **C09** | 预览窗口底部显示「预计时长 mm:ss」；若有图层功率为 0，预览窗口顶部出现黄色提示条「存在功率为 0 的图层」。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §4 预览 | canonical | confirmed | 02, 10, 11 |
| **C10** | 导入后看不到图片，通常是画布缩放过大，按 Ctrl+0 恢复画布视图。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §常见误操作 | canonical | confirmed | 12 |
| **C11** | 图层加工方式变灰不可选，是该图层被锁定；点击图层行左侧的锁图标解锁。 | software/Studio-Demo_导入图片与设置图层_v2.3.md §常见误操作 | canonical | confirmed | 13 |
| **C13** | 通用片头资产 id 为 intro，时长 5 s，用于所有对外视频开头。 | sop/复用素材与拍摄通用要求.md §复用素材 | canonical | confirmed | 01 |
| **C14** | 通用片尾资产 id 为 outro，时长 3 s，用于所有对外视频结尾。 | sop/复用素材与拍摄通用要求.md §复用素材 | canonical | confirmed | 15 |
| **C18** | 外部软件教程视频常见形式：每步开头叠一张 3–4 秒的步骤编号卡，点击位置用高亮框标出，动作完成即撤掉标注；本片借用这一节奏与标注方式。 | https://example.com/software-tutorial-style-reference | inspiration_only | confirmed | 03, 05, 09 |
