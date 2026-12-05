---
name: macos-liquid-glass
description: Design, implement, diagnose, and verify native macOS UI in SwiftUI or AppKit using the Liquid Glass workflow. 用于新建或改进 Mac 应用的原生窗口、侧栏、工具栏、设置界面、搜索输入、动效和辅助功能，包括用户只描述外观或交互症状的情况。适用范围是原生 macOS 图形界面。
---

# macOS 液态玻璃界面

在用户的目标工程中工作。以下链接以本 `SKILL.md` 所在目录为根。构建命令、部署目标和现有 UI 约定取自目标工程。第一次使用先读 [工作流清单](references/workflow.json)，按 `id` 找到步骤页、`depends_on`、`applies_when` 与 `evidence`。一次只展开当前任务所需的页。

1. **界定范围。** 从 [00 任务](references/steps/00-brief.md) 确定用户入口、可观察结果和这次交付的形式。实现或回归任务再按 [01 基线](references/steps/01-baseline.md) 记录构建、可运行的窗口和重现条件。仅做诊断时，用已有证据给出判断，并说明哪一次测量能区分剩下的原因。
2. **选步骤。** 新界面从 02 开始，沿依赖顺序执行适用项。修局部问题时，从下表选入口，沿清单向前核对直接相关的前置条件。可复用同一构建、同一状态下的已有证据，随后重测受影响的用户路径。

   | 用户正在做什么 | 优先打开 |
   | --- | --- |
   | 建窗口、分栏、自适应导航，或改变玻璃底色、分组与层次 | [02 布局](references/steps/02-window-layout.md) · [03 材质](references/steps/03-material.md) |
   | 定字重、符号与间距，修搜索文字偏移、首击或中文候选 | [04 排版](references/steps/04-typography-icons.md) · [05 墨迹与几何](references/steps/05-search-geometry.md) · [06 输入与焦点](references/steps/06-input-focus.md) |
   | 做设置、菜单、侧栏动效、加载或恢复 | [07 控件](references/steps/07-controls-and-panels.md) · [08 动效](references/steps/08-motion.md) · [10 状态](references/steps/10-workflow-states.md) |
   | 处理异步列表、滚动、选择或交互延迟 | [09 结果与身份](references/steps/09-results-and-index.md) · [13 性能](references/steps/13-performance-verification.md) |
   | 验证系统外观、可访问性、最终窗口或交付包 | [11 辅助功能](references/steps/11-accessibility.md) · [12 实窗](references/steps/12-functional-verification.md) · [14 交付](references/steps/14-release.md) |

3. **执行和取证。** 遵循步骤页中的「输入 → 操作 → 验收 → 失败后」。让系统材质承载导航和交互，保留原生控件的语义、编辑器身份及系统偏好分支。把观察落到对应层，例如从合成窗口量文字墨迹，在当前 field editor 验证组字，动画重定向从 presentation layer 取当前位置。案例参数只作为初值，在当前字体、窗口、缩放和构建上复验。
4. **收束。** 按用户实际会走的入口复测。需要书面交接时，用 [任务单](references/templates/implementation-brief.md) 和 [验收记录](references/templates/acceptance-report.json) 关联步骤与证据。`pass` 对应已经执行且达到门槛的验收，`fail` 保留未达标的观测，`blocked` 说明缺少的环境或材料，`not_applicable` 说明范围。纯咨询可在回复里直接给出结论、依据和待测项。打包或对外发布只随用户的交付范围执行。

定位到症状再查 [故障索引](references/reference/troubleshooting.md)。需要合成夹具时读 [最小演练](references/reference/rehearsal.md)，对照测量条件时读 [实战记录](references/reference/case-study.md)，核对原生 API 和源码时读 [来源](references/reference/sources.md)。
