# 一条分段控件，三种系统角色

<!-- min-macos-sdk: 27 -->

遇到「能点但拖不动」「按下只有一片灰」「滑块在追鼠标」，先固定数据、控件大小和窗口状态。按住当前项，慢慢拖过一格，在格子之间停住，再反向拖出。记录滑块、选中值和实际动作次数。静态玻璃背景只能证明使用了材质。

## 先按任务选择

| 用户在做什么 | 先试什么 | 核对什么 |
| --- | --- | --- |
| 切换资料库页面、同一内容的不同视图 | macOS 27 起 SwiftUI 的 `.pickerStyle(.tabs)` 或 AppKit 的 `role = .tabs` | 标签语义是否合适，切换后选区、滚动位置、焦点是否保留 |
| 给参数选一个值，例如导出质量 | 原有 `.segmented` 或 `NSSegmentedControl`。SDK 和系统允许时比较 `.valueSelection` | 选中值、键盘操作和写入时机。仅为了轨迹改变控件角色可能误导使用者 |
| 一排独立操作、开关或多选 | 保留各命令、开关或多选语义 | 避免合成互斥单选。确认、撤销和禁用条件仍由原命令决定 |
| 调整音量或播放进度 | 连续滑块或原编辑器 | 核对范围、步进、键盘、取消以及实时预听。别套用标签切换的提交时序 |

苹果说明了[标签式选择器](https://developer.apple.com/documentation/swiftui/tabspickerstyle)的语义和 VoiceOver 对标签的宣告，以及 [AppKit 的标签角色](https://developer.apple.com/documentation/appkit/nssegmentedcontrol/role-swift.enum/tabs)。下文的轨迹、尺寸和取消范围是一次实测。不同宿主、系统版本和辅助选项下需要重测。

## SwiftUI 先试原生样式

这个片段与后面的对照窗口独立，均使用 macOS 27 SDK 声明。传入原模型的绑定，沿用原值的身份。示例使用固定的三个整数。可变集合请用稳定 ID。

```swift
import SwiftUI

struct SectionPicker: View {
    let selection: Binding<Int>

    var body: some View {
        let picker = Picker("资料库页面", selection: selection) {
            Text("全部").tag(0)
            Text("收藏").tag(1)
            Text("最近").tag(2)
        }
        if #available(macOS 27, *) {
            picker.pickerStyle(.tabs).controlSize(.large)
        } else {
            picker.pickerStyle(.segmented)
        }
    }
}
```

旧系统分支保留标准分段选择。产品原先有连续拖动时，在旧分支保留那条路径并单独验证。切换样式后检查 VoiceOver 实际宣告、键盘焦点和快捷键，避免在选中项前再插一个占位图标造成文字跳动。

## AppKit 对照窗口

把下面的代码单独保存为临时目录里的 `Tabs.swift`，在该目录运行 `xcrun --sdk macosx swiftc -swift-version 6 -parse-as-library Tabs.swift -o Tabs && ./Tabs`。使用 SDK 27 或更新版本，实窗需要 macOS 27。已有工程只需迁移适合其语义的设置，保留应用原入口。

三排的标题、宽度和单选模式相同，各自有独立选区。按住「全部」，拖到「较早」，在第二格和第三格之间停一下。观察底部累计提交数何时改变。接着从新位置反向拖出上边缘松开，核对原选项和计数。

```swift
import AppKit

@main @MainActor
final class Comparison: NSObject, NSWindowDelegate {
    private let result = NSTextField(labelWithString: "松开后查看选择和提交次数")
    private var commits = 0

    @objc private func choose(_ sender: NSSegmentedControl) {
        let index = sender.selectedSegment
        guard (0..<sender.segmentCount).contains(index), let title = sender.label(forSegment: index) else { return }
        commits += 1
        result.stringValue = "\(sender.identifier?.rawValue ?? "") → \(title)　累计提交 \(commits) 次"
    }

    @available(macOS 27, *)
    private func row(_ name: String, _ role: NSSegmentedControl.Role) -> NSStackView {
        let bar = NSSegmentedControl(labels: ["全部", "今天", "本周", "较早"],
                                     trackingMode: .selectOne, target: self, action: #selector(choose(_:)))
        bar.role = role
        bar.controlSize = .large
        bar.selectedSegment = 0
        bar.identifier = NSUserInterfaceItemIdentifier(name)
        bar.setAccessibilityLabel(name)
        bar.segmentDistribution = .fillEqually
        bar.widthAnchor.constraint(equalToConstant: 320).isActive = true
        let label = NSTextField(labelWithString: name)
        label.widthAnchor.constraint(equalToConstant: 110).isActive = true
        return NSStackView(views: [label, bar])
    }

    func windowWillClose(_ notification: Notification) { NSApp.stop(nil) }

    static func main() {
        guard #available(macOS 27, *) else {
            print("此对照窗口需要 macOS 27 或更高版本。")
            return
        }
        let app = NSApplication.shared
        app.setActivationPolicy(.regular)
        let demo = Comparison()
        let stack = NSStackView(views: [demo.row("automatic", .automatic), demo.row("tabs", .tabs),
                                        demo.row("valueSelection", .valueSelection), demo.result])
        stack.orientation = .vertical
        stack.alignment = .leading
        stack.spacing = 18
        stack.edgeInsets = NSEdgeInsets(top: 24, left: 24, bottom: 24, right: 24)
        let window = NSWindow(contentRect: NSRect(origin: .zero, size: stack.fittingSize),
                              styleMask: [.titled, .closable], backing: .buffered, defer: false)
        window.isReleasedWhenClosed = false
        window.title = "分段角色对照"
        window.delegate = demo
        window.contentView = stack
        window.center()
        window.makeKeyAndOrderFront(nil)
        app.activate()
        withExtendedLifetime(demo) { app.run() }
    }
}
```

## 迁回真实窗口

1. **核对可用性。** 分开记录编译 SDK、最低部署目标和实际系统。`#available` 只处理运行时可用性。SDK 26 缺少上述新声明时，用项目已有的编译条件隔离新代码并走已验证的旧实现。不要从手机演示推断 Mac 行为，也不要依赖私有类或系统内部图层名称。
2. **逐层排查。** 先比较三排系统控件，再将同一控件放回原宿主。逐个恢复外层布局和手势。原生跟踪正常时，移除抢走事件的覆盖层、第二个滑块和额外玻璃。只给背景加 `glassEffect` 或开启交互高光，无法自动替应用处理拖选。
3. **查最终尺寸。** 在 `NSViewRepresentable` 中记录布局后的 `controlSize`、`bounds`、首尾标题和命中区域。本机仅在 `makeNSView` 指定大号时，SwiftUI 宿主最终给出常规尺寸。外层同步设置 `.controlSize(.large)` 后高度从 24 变为 28 点。此数值只用于复现。理想宽度放不下时换成带有当前值的菜单，保留键盘入口。
4. **只保留一个选择来源。** 协调器更新到最新绑定和选项。改变计数或顺序后先校验索引，再按稳定 ID 写回。为重复值去重。风格、主题、标题计数变化时避免无条件重建原生控件。危险操作的选项只改变草稿，文件变更仍由原确认动作发起。
5. **兼容路径。** 需要自绘时从实际布局取得每格边界。按下记住起点，移动仅更新局部预览，按约定松手提交或取消。保留真实按钮和键盘、辅助标签。统一坐标系，覆盖反向、窄窗、禁用及窗口失活。macOS 26 可在移动处复用一个 `NSGlassEffectView`。降低透明度时按项目约定使用清晰底色，减少动态效果时仍能到达每项。

## 先区分拖出取消和松手就近选值

可取消的页面切换沿用下表。若产品要求滑轨越界也能选值，先在控件内按下，后续移动与松开都由这次跟踪接收。指针离开时保持捕获。把松开点转到控件坐标，沿轨道轴投影，越过两端时取最近端点。回到轨道内松手按最终位置计算。首格较宽时按实际分段边界判断，镜像布局按视觉顺序映射回选项 ID。[AppKit 鼠标事件](https://developer.apple.com/library/archive/documentation/Cocoa/Conceptual/EventOverview/HandlingMouseEvents/HandlingMouseEvents.html)

以从左到右排列的 Auto、4、8、12、16 为例。从 8 拖过左端松手选 Auto，拖过右端松手选 16。再试越过右端、反向回到 4 才松手，最终只选 4。对 A/B 两段复用这组动作。只在最终值变化时提交一次，核对原生动作和补充处理没有分别写入。按下起点在控件外、途中窗口失活或目标禁用时单独验证取消，避免把上次拖动的终点留给下一次操作。

## 验收一条可取消的标签切换

| 动作 | 观察画面 | 观察应用状态 |
| --- | --- | --- |
| 按下，跨过两格再反向 | 留一张格子之间的合成帧，确认滑块能在段心之间移动 | 标题位置稳定。记录写绑定、刷新数据和实际命令分别执行了几次 |
| 在另一项松开 | 终点只有一个选中轮廓 | 一次有效变化。再点当前项时没有重复查询 |
| 从选中项出发，分别越过四边松手 | 清除临时高亮，记录各方向的实际边界 | 采用拖出取消约定时，应保持原值与原结果。禁用、切窗也要核对 |
| 用键盘、辅助动作和窄窗菜单操作 | 焦点清楚，长标题未被遮挡 | 与鼠标共用原命令。辅助树读到选中值与真实 VoiceOver 播报分别记录 |

**复现实例**　在 macOS 27.3、Apple 芯片、活跃主窗口的大号单选对照中，`.automatic` 和 `.valueSelection` 呈离散高亮，`.tabs` 在两格之间持续移动。另一次七项安装包筛选中，8 项内容、3 项已勾选。拖至 PKG 之前列表不变，松手后剩 2 项。拖出取消后仍是 2 项，回到全部时原来的 3 项仍勾选。该观察只约束这个筛选场景。

自动化检查见[实窗事件与测试宿主](../steps/12-functional-verification.md)。手势反向出现停顿时，先区分事件没有到达、目标布局变动和每帧重复开启动画，再查[动效](../steps/08-motion.md)。
