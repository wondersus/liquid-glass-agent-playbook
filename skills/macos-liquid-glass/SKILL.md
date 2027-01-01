---
name: macos-liquid-glass
description: Retrofit, design, diagnose and verify native macOS Liquid Glass UI in SwiftUI, AppKit or mixed hosts. 给 Mac 软件改液态玻璃、新建原生窗口、检查控件一致性或实窗验收时使用。适用于玻璃过重、行内按钮突兀、尺寸不齐、菜单与分段、设置闪烁、中文输入、焦点、动效和辅助功能问题。只涉及网页 CSS 或命令行逻辑时跳过。
---

# macOS 液态玻璃界面

在用户的目标工程中工作。文档链接和脚本路径相对于本 `SKILL.md`。先看目标项目的约定、改动与构建入口。只读评审只交付依据、建议和验证方案。要求实现时，按下面的路径直接做到可验证的改动。

**先看整窗，再看控件。** 按所在区域、动作层级和状态判断是否需要独立轮廓。即使用户要求全面统一，也要逐类检查已有宿主。侧栏导航与状态栏次要操作优先保留原生行或无边框按钮。表单内的同级控件核对外沿和命中。遇到过度装饰、同类控件不齐或截图漏测，先读[控件一致性与实窗取证](references/reference/control-consistency.md)。

## 给已有应用改造

1. 先读[改造流程](references/reference/retrofit.md)。从一个真实操作追到窗口、状态所有者、动作与快捷键。可在目标工程中用 `python3 "<本技能目录>/scripts/audit_ui.py" .` [只读盘点](scripts/audit_ui.py)。结果是候选位置，继续核对实际编译目标与父视图。跨平台应用先划清原生窗口和内容的边界。
2. 对照原版、允许的新 SDK 原样构建与最小改动。选一个代表窗口，保留最低系统、框架、文档模型、编辑器身份和原命令。先看系统工具栏的默认分组，优先移除局部重复背景。正文保持可读，悬浮操作才按需加一层玻璃。
3. 按宿主选[SwiftUI 画布](references/reference/swiftui-retrofit.md)或[AppKit 控制条](references/reference/appkit-retrofit.md)。混合工程明确哪一侧管理布局、焦点与材质。示例仅取所需部分，勿复制入口或创建第二套状态。
4. 在原入口重走主任务，检查窄窗、浅深背景、键盘和辅助设置。发现行为改变先隔离原因。若要求整应用改造，首个窗口通过后继续覆盖同类窗口和其余指定界面，局部修复只验相关路径。

## 按任务找步骤

[工作流清单](references/workflow.json) 给出各步骤的依赖、适用条件和证据键。只展开本次需要的页。

1. **界定范围。** 从 [00 任务](references/steps/00-brief.md) 确定用户入口、可观察结果和这次交付的形式。实现或回归任务再按 [01 基线](references/steps/01-baseline.md) 记录构建、可运行的窗口和重现条件。仅做诊断时，用已有证据给出判断，并说明哪一次测量能区分剩下的原因。
2. **选步骤。** 新界面从 02 开始，沿依赖顺序执行适用项。修局部问题时，从下表选入口，沿清单向前核对直接相关的前置条件。可复用同一构建、同一状态下的已有证据，随后重测受影响的用户路径。

   | 用户正在做什么 | 优先打开 |
   | --- | --- |
   | 玻璃过重、高亮与外框圆角不贴合、尺寸不齐、只在用户机器复现 | [按角色决定保留或移除](references/reference/control-consistency.md) · [03 圆角与材质](references/steps/03-material.md) · [12 实窗](references/steps/12-functional-verification.md) |
   | 建窗口、分栏、自适应导航，或改变玻璃底色、分组与层次 | [02 布局](references/steps/02-window-layout.md) · [03 材质](references/steps/03-material.md) |
   | 只让主窗口背景不透明，保留控件玻璃 | [窗口背景与偏好](references/reference/window-background.md) · [11 辅助功能](references/steps/11-accessibility.md) |
   | 定字重、符号与间距，修搜索文字偏移、首击或中文候选 | [04 排版](references/steps/04-typography-icons.md) · [05 墨迹与几何](references/steps/05-search-geometry.md) · [06 输入与焦点](references/steps/06-input-focus.md) |
   | 分段条只能点、拖出松手跳回、越界后应就近选值 | [分段角色对照与实窗拖选](references/reference/segmented-controls.md) · [07 控件](references/steps/07-controls-and-panels.md) |
   | 网格分合时闪白、进度断开、右半格焦点丢失 | [Blulet 分合与光标](references/reference/blulet.md) · [08 动效](references/steps/08-motion.md) |
   | 文件进窗需引导、仅局部可放，或重扫后选错对象 | [落点与提交](references/reference/blulet.md) · [07 控件](references/steps/07-controls-and-panels.md) · [09 身份](references/steps/09-results-and-index.md) |
   | 做设置、菜单、侧栏动效、加载或恢复 | [07 控件](references/steps/07-controls-and-panels.md) · [08 动效](references/steps/08-motion.md) · [10 状态](references/steps/10-workflow-states.md) |
   | 按钮卡顿、播放反馈延迟、后台按键与实际结果不一致 | [12 实窗与焦点](references/steps/12-functional-verification.md) · [13 响应与输出](references/steps/13-performance-verification.md) |
   | 处理异步列表、滚动、选择或交互延迟 | [09 结果与身份](references/steps/09-results-and-index.md) · [13 性能](references/steps/13-performance-verification.md) |
   | 验证系统外观、可访问性、最终窗口或交付包 | [11 辅助功能](references/steps/11-accessibility.md) · [12 实窗](references/steps/12-functional-verification.md) · [14 交付](references/steps/14-release.md) |

3. **执行和取证。** 先确认目标控件在本次窗口和模式下真实存在。用合成窗原图看层次、外沿与墨迹，用辅助功能树查角色和值，再从真实控件边缘和键盘验证动作、取消及恢复。组字看当前 field editor，动画中断看 presentation layer。工具没显示目标时，修正夹具或标明未测。保留原生语义、编辑器身份及系统偏好分支。案例参数只作初值。
4. **收束。** 按用户实际会走的入口复测。需要书面交接时，用 [任务单](references/templates/implementation-brief.md) 和 [验收记录](references/templates/acceptance-report.json) 关联步骤与证据。`pass` 对应已经执行且达到门槛的验收，`fail` 保留未达标的观测，`blocked` 说明缺少的环境或材料，`not_applicable` 说明范围。纯咨询可在回复里直接给出结论、依据和待测项。打包或对外发布只随用户的交付范围执行。

定位到症状再查 [故障索引](references/reference/troubleshooting.md)。需要合成夹具时读 [最小演练](references/reference/rehearsal.md)，对照测量条件时读 [实战记录](references/reference/case-study.md)，核对原生 API 和源码时读 [来源](references/reference/sources.md)。
