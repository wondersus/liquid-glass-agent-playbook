# macOS Liquid Glass Agent Playbook

给 AI Agent 的简体中文执行手册。把一个原生 macOS 窗口从需求、结构和交互做到实窗验收。覆盖 SwiftUI、AppKit、中文输入、大结果表、窗口动效、辅助功能和打包复验。

**在 Codex 中使用**　把下面这行发给 Codex。安装后，直接描述要做的 macOS 界面，也可以用 `$macos-liquid-glass` 指定调用。[安装与更新](INSTALL.md) · [Skill 入口](skills/macos-liquid-glass/SKILL.md) · [本机实测记录](docs/skill-verification.md)

```text
$skill-installer 请安装 https://github.com/wondersus/liquid-glass-agent-playbook/tree/main/skills/macos-liquid-glass
```

先读 [AGENTS.md](AGENTS.md)，把 [实施任务单](templates/implementation-brief.md) 与 [验收记录](templates/acceptance-report.json) 复制到你的目标工程。读取 [工作流清单](workflow.json) 获取步骤依赖和各自需要保存的证据。手册、模板和案例可以独立检出。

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

示例参数源自一款中文本机搜索应用。把它们写入项目任务单作为初值，再依据你的字体、屏幕、结果规模和任务频率重新校准。
