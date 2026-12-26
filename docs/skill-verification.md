# 本机安装与触发实测

## 现有应用改造版

Apple Silicon，macOS 27.3，macOS 27.2 SDK。从本机工作树同步后逐文件比对。以下结果针对指南与随包示例，不能代替目标应用验收。

| 项目 | 方法与结果 |
| --- | --- |
| 安装和发现 | 内置 `quick_validate.py` 通过。从仓库外的空目录强制刷新 `skills/list`，恰好一个用户级同名技能，已启用，描述为新版。 |
| 自然触发 | 从空目录用 `codex exec` 只读提问，未写技能名。工具记录显示成功读取安装版 `SKILL.md`、改造流程和两个示例。返回三步方案，保留 macOS 13，区分窗口和播放条的材质归属。 |
| 工作流与示例 | `python3 scripts/sync_skill.py --check-swift` 核对 25 份配套资源、步骤依赖、证据键和包内链接。6 个独立 Swift 片段各按 macOS 12.0 与 27.2 部署目标通过 Swift 6 类型检查。 |
| 只读盘点 | 在合成项目识别 SwiftUI、AppKit、混合宿主、窗口、工具栏、背景、材质与部署目标，跳过构建目录和符号链接。 |
| AppKit | 对两枚已有按钮，在 270、380、500 pt 的画布中检查布局和原动作。24 pt 按钮加上下各 6 pt，宿主高度 36 pt。放大再缩小，数值从 100 到 125 再回 100。 |
| SwiftUI | 合成宿主宽 320 和 520 pt 时缩放条适配尺寸均为 150 × 40 pt。离屏测试使用示例的动作表达式与绑定，确认切换背景后仍为 150%，重置为 100%，下限 50%，上限 200%。 |

本轮触发用例可在其他空目录复用。

```text
我要把已有的 Mac 播放器改成原生液态玻璃 UI，主窗口用 AppKit，播放条是 NSHostingView 中的 SwiftUI，支持 macOS 13。只给三步改造与验收思路，不要改文件，200 字以内。
```

**本轮未覆盖**　SwiftUI 示例已启动，系统窗口捕获失败，未确认实窗点击与最终视觉。未在旧系统、VoiceOver 或改变系统辅助选项后做实机验收。

## 早期安装版记录

环境为 Apple Silicon、macOS 27.2.1、macOS 27.2 SDK、Codex CLI `0.174.0-alpha.17`。使用内置 `skill-installer` 从 GitHub 下载 [此次测试的提交](https://github.com/wondersus/liquid-glass-agent-playbook/commit/9da4aad109ac6f20095ab76d9605cfb5f43d7157)。

## 安装和发现

在与本仓库无关的空目录中，通过 Codex app-server 的 `skills/list` 强制刷新。安装前同名条目为 0，安装后为 1，作用域为 `user`，`enabled` 为 `true`。本机安装器给出的入口是 `~/.codex/skills/macos-liquid-glass/SKILL.md`。

从公开仓库另做一次匿名克隆，逐文件比对，安装目录内的 24 个文件均与 GitHub 副本一致。Skill 子树的 Git 对象为 `30b576d57037f35436affbd6ab509dd2c9d24705`。22 份配套资源、15 步依赖关系、验收模板的证据键和 54 个包内 Markdown 相对链接均已核对。安装目录通过内置 `quick_validate.py`。

## 四次独立调用

用 `codex exec --ephemeral --json` 分别启动四轮，逐一核对成功的文件读取事件与最终输出。诊断和对照使用不同的空目录及只读模式。实现测试的临时工程起初只有一个空的 `SettingsPane.swift`，开放该工作区写入。四个任务都从指南仓库以外发起。

| 场景 | 实际读取和结果 |
| --- | --- |
| 自然语言描述中文搜索占位偏高，给出 2× 像素范围 | 读取已安装的 `SKILL.md`、`workflow.json`、00、04、05、06 和故障索引。得出上留白 9 pt、下留白 15 pt、墨迹中心高 3 pt。随后分别定位占位、field editor 和非空失焦的静态绘制。 |
| 用 `$macos-liquid-glass` 指定诊断 AppKit 侧栏高亮回跳 | 读取入口、清单和 08 动效页。给出动画途中再次选中另一行的可复现操作，区分选中身份、presentation 位置和新动画起点，并给出减少动态效果的验收办法。该轮交付诊断方案。 |
| 自然语言要求实现 Mac 设置面板，带“显示行号”开关与“恢复默认”按钮 | 主动读取入口、清单及 00、01、02、06、07、10、11。只改动目标 Swift 文件。用 macOS 27.2 SDK、Swift 6 且警告视为错误，重新编译并运行生成的面板与独立测试程序。 |
| 用一行 zsh 打印当前目录的物理绝对路径 | 直接返回 `pwd -P`。事件中读取本 Skill 的次数为 0。 |

设置面板的测试程序使用独立 `UserDefaults` suite，在 AppKit 进程中创建三个面板实例，经过真实的 `NSSwitch` 和 `NSButton` target/action 检查以下结果。

1. 开关向辅助功能暴露“显示行号”。
2. 按钮标题为“恢复默认”，开关的 `nextKeyView` 指向该按钮。
3. 新配置默认开启。
4. 关闭开关时动作到达接收对象。
5. 新面板恢复已关闭的值。
6. 派发“恢复默认”按钮的 action 时，接收对象成功处理。
7. 当前面板的开关随即回到开启。
8. 再次新建面板仍为开启。

这组运行断言覆盖原生控件连接和状态持久化。在有截图、真实按键或 VoiceOver 目标的界面任务中，继续执行相应的实窗验收。搜索框与侧栏的测试输入、终端命令和查看事件的方法见[安装说明](../INSTALL.md)。

复测面板时，给临时目录放入一个 `@MainActor final class SettingsPane: NSViewController`，初始化方法为 `init(defaults: UserDefaults)`，并让 `loadView()` 只建一个空的 `NSView`。在该目录运行 `codex exec --ephemeral --skip-git-repo-check --sandbox workspace-write --json`，传入以下原始需求。

```text
把这个 Mac 应用的原生设置面板做出来：用 AppKit 的 NSSwitch 控制“显示行号”，首次默认开启，重开面板要记得选择；用“恢复默认”按钮重置。沿用现有的 SettingsPane 和注入的 defaults，给开关和按钮的 NSView.identifier 分别设为 lineNumbers、reset，保留原生键盘操作。只交付 SettingsPane.swift 并检查编译，无须弹窗。
```
