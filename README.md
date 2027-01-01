# macOS Liquid Glass Agent Playbook

给 AI 编程助手的原生 Mac 界面改造手册。支持 SwiftUI、AppKit 和两者混用的工程。用一个真实窗口验证新外观，保住原有的快捷键、焦点、选区、撤销与低版本行为，再推广到整个应用。

**[已有应用改造流程](reference/retrofit.md) · [SwiftUI 画布示例](reference/swiftui-retrofit.md) · [AppKit 悬浮条示例](reference/appkit-retrofit.md) · [故障速查](reference/troubleshooting.md)**

## 在另一个项目里直接用

Codex、Google Antigravity 和 Microsoft Freehand 使用同一份技能包。[Antigravity 与 Freehand 安装](INSTALL.md#多客户端安装) · [安装、升级和回滚](INSTALL.md) · [技能入口](skills/macos-liquid-glass/SKILL.md) · [实测记录](docs/skill-verification.md)

在 Codex 中可以直接发送下面一行。

```text
$skill-installer 请安装 https://github.com/wondersus/liquid-glass-agent-playbook/tree/main/skills/macos-liquid-glass
```

在目标工程新建对话。Codex 用下面的写法，Antigravity 把开头换成 `/macos-liquid-glass`，Freehand 写「请使用 macos-liquid-glass 技能」。

```text
$macos-liquid-glass 把这个 Mac 应用改成原生液态玻璃界面。先识别现有框架、主操作和已有底材，保留最低系统版本、快捷键和业务逻辑。按角色统一同类控件，让侧栏行和状态栏次要操作保持轻量。从主窗口开始，确认相关控件在真实运行模式下出现，对照整窗与局部，再用鼠标和键盘验证。覆盖浅深色、窄窗和辅助设置，随后处理其余界面。直接实施，最后列出改动、实测结果和未覆盖项。
```

只想先看方案时，用「只读评审，给出涉及的文件、最小改动和回退条件」。其他不支持技能目录的助手可读取 [AGENTS.md](AGENTS.md) 和 [工作流](workflow.json)，保留本手册的相对路径。

## 先选一条适合项目的路

| 起点 | 做什么 | 怎样判断改对了 |
| --- | --- | --- |
| 太多玻璃，或者控件不齐 | [按角色判断和取证](reference/control-consistency.md)，先对照整窗，再查外轮廓、内容、命中范围 | 次要操作能发现，同行有共同的对齐线，点边缘、提交、取消都符合预期 |
| 已有应用 | [只读盘点](skills/macos-liquid-glass/scripts/audit_ui.py)定位窗口与宿主，对照原版、新 SDK 原样构建和局部改动 | 能解释每一层材质由谁绘制，原任务仍能完成 |
| SwiftUI | [运行缩放画布](reference/swiftui-retrofit.md)，看原生工具栏与自定义悬浮条的分工 | 放大两次，切换背景后仍为 150%，重置回 100% |
| AppKit 或混合工程 | [复用现有按钮](reference/appkit-retrofit.md)，保留响应链与布局归属 | 旧动作只执行一次，切换材质后仍能操作 |
| 分段条看起来像玻璃，却只能点 | [打开三种原生角色对照窗口](reference/segmented-controls.md)，比较同一路径上的滑块与动作次数 | 录下两格之间的一帧，核对松手与拖出取消后的真实状态 |
| 分合闪烁、拖入不知放哪里、搜索重扫后选错行 | [Blulet 实战](reference/blulet.md)，复现播放中分格、反向和松手 | 查同一时刻的进度、焦点、落点与实际动作次数 |
| 背景影响阅读 | [只关闭主窗口背景透明](reference/window-background.md)，保留控件玻璃和系统辅助设置 | 切换立即生效，重启记住选择，其他窗口沿用原样式 |
| 新建或局部排错 | 按下表选步骤，或从[症状](reference/troubleshooting.md)反查 | 有可复现的操作、结果和验收边界 |

编辑器测组字与撤销，播放器测拖动与全屏，绘图工具测缩放与命中。[按软件类型选择验收动作](reference/retrofit.md)。只改原生部分的混合工程应明确标出跨平台内容的范围。

### 同一个窗口，少三块玻璃

左下角的索引设置属于导航，刷新和范围入口属于状态栏。拿掉各自的常驻底板后，侧栏整行仍可点击，刷新按钮的可点击宽高从 22 pt 增至 24 pt。两张图来自同一套合成数据。这里的计数和权限状态由夹具提供。[查看实测条件与验收结果](docs/skill-verification.md)

| 调整前，三处操作各有一层底板 | 调整后，行尾箭头提示可进入 |
| --- | --- |
| ![索引设置、重新扫描、桌面未加入索引分别带独立玻璃轮廓](docs/footer-before.png) | ![侧栏导航行与两个无边框状态操作，标题和图标沿相邻列对齐](docs/footer-after.png) |

同一应用的高级搜索表单则需要补齐菜单底板、对齐目录按钮。[两个相反的案例与复测动作](reference/control-consistency.md)

### 同一条分段，按住与松开

[分段对照窗口](reference/segmented-controls.md)只改变控件角色。第二行从「全部」向右拖动。途中停在两个段心之间，松开后才写回「较早」。两张图来自 macOS 27.3 的同一扇窗口，其他两行未操作。

| 按住，滑块在「今天」和「本周」之间 | 松开，底部记录一次提交 |
| --- | --- |
| ![中间一行的透明滑块停在两格之间](docs/segmented-drag.png) | ![滑块落在较早，累计提交一次](docs/segmented-release.png) |

### 验证本机 SDK

在手册仓库运行 `python3 scripts/sync_skill.py --check-swift`，检查资源、包内链接和独立 Swift 示例。指定其他已安装的 SDK 时追加 `--sdk /path/to/MacOSX26.sdk`。分段角色对照窗口需要 SDK 27，SDK 26 会列出跳过的示例。类型检查通过后仍要在应用窗口核对实际交互。

## 15 个按需使用的步骤

[任务单](templates/implementation-brief.md)和[验收报告](templates/acceptance-report.json)用于需要留档的项目。临时测量在工程外完成。只跑适用步骤，把实测、模拟与未覆盖项分开记录。

| 顺序 | 执行步骤 | 完成时手里有什么 |
| --- | --- | --- |
| 00 | [界定目标和可验证范围](steps/00-brief.md) | 用户任务、阻断条件、风险和判定标准 |
| 01 | [确认工具链并采集基线](steps/01-baseline.md) | 构建号、运行环境、实窗基线和重现命令 |
| 02 | [做窗口骨架与响应式布局](steps/02-window-layout.md) | 主次区域、宽度推导、窄窗和侧栏行为 |
| 03 | [安放系统玻璃](steps/03-material.md) | 原生材质、正确的合成层次和降透明度分支 |
| 04 | [统一排版、字体与图标](steps/04-typography-icons.md) | 点数、实际字重、图标资源和授权记录 |
| 05 | [对齐搜索框、图标与字形](steps/05-search-geometry.md) | 坐标、像素量测、专用校正和阈值 |
| 06 | [接管焦点、快捷键与中文输入](steps/06-input-focus.md) | 按键路由、提交语义、候选窗口和首击验收 |
| 07 | [补全开关、菜单、表单和详情](steps/07-controls-and-panels.md) | 可完成的命令、草稿生命周期和确认动作 |
| 08 | [做可中断的动画](steps/08-motion.md) | 稳定身份、图层转向、减少动态效果即时落位 |
| 09 | [打通高频更新和大数据结果](steps/09-results-and-index.md) | 批量分页、索引事件、取消、稳定选区和有界缓存 |
| 10 | [补齐工作状态与恢复操作](steps/10-workflow-states.md) | 启动、等待、空结果、失败、切换和重试矩阵 |
| 11 | [覆盖辅助功能和系统外观](steps/11-accessibility.md) | 深浅色、系统设置、键盘和 VoiceOver 的实测记录 |
| 12 | [做可重现的原生窗口验收](steps/12-functional-verification.md) | 合成夹具、实窗截图、状态数据和功能断言 |
| 13 | [度量动画、交互与资源消耗](steps/13-performance-verification.md) | 同条件 A/B 数据、归因和精确指标名称 |
| 14 | [从最终安装包复验并交接](steps/14-release.md) | 最终产物、回滚点、发布验证与仍缺的覆盖 |

[最小演练](reference/rehearsal.md) 提供合成夹具、精确的预期结果和可直接重走的窗口操作。遇到组件故障，用 [故障索引](reference/troubleshooting.md) 定位对应步骤。用 [实战复盘](reference/case-study.md) 对照从搜索文字偏高到安装包首击修复的证据链。[官方文档和开源代码入口](reference/sources.md) 可用于重新核对 API、版本与借鉴方式。

搜索专项的案例参数来自一款中文本机搜索应用。按目标项目的字体、屏幕和任务频率重新校准。
