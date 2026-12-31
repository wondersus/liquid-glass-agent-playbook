# 12 运行可重现的真实窗口验收

## 输入

真实构建与启动入口、合成内容、主操作的明确预期、步骤 11 和其他适用步骤的门槛、交互式测试环境。

## 操作

1. 按[软件类型](../reference/retrofit.md)选一条成功路径和一条中断或恢复路径。用隔离配置，标记夹具版本。文件搜索才需要[搜索演练](../reference/rehearsal.md)中的集合与数量。
2. 先跑受影响的构建和单元检查。用正常入口打开目标构建，核对应用路径、PID 和窗口。通过可观察状态和有上限的等待确认就绪。
3. 从真实控件和原快捷键分别执行操作。记录命中对象、焦点、动作次数、实际输出和撤销状态。切到另一个窗口或窄窗再操作，核对状态作用范围。对筛选列表另核对代表条目、排序和选择。
4. 验证材质、遮挡、对齐时用获准的窗口截图或项目已有的捕获方法。采用下方 ScreenCaptureKit 示例时选实际的 window ID。合成完成后核对窗口、尺寸、像素比例、阴影范围和颜色空间。测不到原图时明确记录视觉缺项。
5. 用同一状态的辅助功能树核对控件名称、角色、值和禁用态。涉及输入时按[搜索几何](05-search-geometry.md)量墨迹与净距。真实输入法、VoiceOver、外置屏和系统设置单列，注明实测或模拟。
6. 只重测发生异常的路径和相邻状态。区分应用错误、测试工具权限不足和缺少真实设备。静态检查、模拟数据与实窗结果分别记录。
7. 让自动检查在失败时返回非零退出或明确错误报告。凡报告缺失、字段不足、图像未生成、时间超限或响应来自错误 PID，按失败或阻断处理。保存成功与失败样本，优先留可缩小的合成复现。

### 先确认测试入口没有藏起目标

按[控件一致性与实窗取证](../reference/control-consistency.md)先列可见条件，再选择数据源和运行模式。只读快照可能移除刷新与权限按钮，预览可能省略真实面板的最终约束。按目标角色与名称确认元素可见，记录同时刻的整窗、局部、AX 矩形和实际动作。若界面应当隐藏入口，用另一组条件证明它可以出现。把视觉证据写到 `native_window`，把实际后果写到 `functional_checks`，不要用一个通过项覆盖另一个缺项。

### 让事件经过真正的控件

- 用本进程窗口里的实际控件把局部点转换到窗口坐标，区分按下、拖动和松开。在按住时另采一帧。直接赋值只能验证模型更新。自动测试需核对窗口仍激活、命中正确且最终任务数符合约定。
- 独立 AppKit 演示在 `NSApplication.run()` 内运行。需要定时送事件时，先确认跟踪期间定时器所处的 RunLoop 模式。在异步 Swift Testing 宿主先用 `window.sendEvent` 向指定测试窗逐个发事件。若按下会阻塞等待松手，在独立有超时保护的应用宿主验证，别在同一阻塞栈之后才安排松手。
- 本机曾遇到 `NSApp.postEvent` 停止测试宿主的主循环，进程返回 0，XML 只有起始标签。报告须能完整解析，包含目标用例及完成状态。逐项区分通过、失败、跳过和缺失，再决定能否交付。[分段实测](../reference/segmented-controls.md)

### 把焦点来源记进按键结果

发送按键前记录进程是否激活、[关键窗口](https://developer.apple.com/documentation/appkit/nsapplication/keywindow)和[第一响应者](https://developer.apple.com/documentation/appkit/nswindow/firstresponder)。若后台夹具指定关键窗口或直接调用按键处理函数，注明“模拟焦点”，结论仅覆盖该入口之后的行为。后台按键无效时先查事件到达了哪一层。需要证明快捷键归属时，在前台窗口用相同按键对照主控件、搜索框、弹层和外部编辑器，逐项记录谁处理了它、主窗口的值是否改变。没有前台证据时单列未测。

### 核实采到的是哪一帧

抓取前台交互时，除了 PID 和窗口 ID，再核对 `NSApp.isActive`、`window.isKeyWindow`、`window.frame` 和捕获过滤器的 `contentRect`。统一阴影和标题栏范围后，按 `pointPixelScale` 换算预期像素。曾经在目标窗口 ID 正确时拿到倾斜的小缩略图。此时重新激活测试窗，等到几何稳定再取图，避免把缩略图放大用于测量。验证非活动窗时保留所需失焦状态，另核对无遮挡和真实尺寸。

### ScreenCaptureKit 原生窗口捕获骨架

在同一个运行目标应用的进程中执行。`windowID` 取自真实 `NSWindow.windowNumber`，用活跃窗口验证截图预期内容和原始尺寸。

```swift
import CoreGraphics
import Foundation
import ScreenCaptureKit

enum CaptureFailure: Error {
    case missingWindow(UInt32)
    case invalidSize
}

@available(macOS 14.4, *)
@MainActor
func captureOwnWindow(windowID: CGWindowID) async throws -> CGImage {
    let shareable = try await SCShareableContent.currentProcess
    guard let window = shareable.windows.first(where: { $0.windowID == windowID }) else {
        throw CaptureFailure.missingWindow(windowID)
    }
    let filter = SCContentFilter(desktopIndependentWindow: window)
    let scale = CGFloat(filter.pointPixelScale)
    let width = Int((filter.contentRect.width * scale).rounded())
    let height = Int((filter.contentRect.height * scale).rounded())
    guard width > 0, height > 0 else { throw CaptureFailure.invalidSize }

    let configuration = SCStreamConfiguration()
    configuration.width = width
    configuration.height = height
    configuration.ignoreShadowsSingleWindow = true
    return try await SCScreenshotManager.captureImage(
        contentFilter: filter,
        configuration: configuration
    )
}
```

将原图和展示用缩略图各自命名。裁剪与数值测量读原图，公开图片仅使用合成文件、合成查询和经允许的桌面背景。使用系统不同权限或截图框架时读取其当前文档。[ScreenCaptureKit](https://developer.apple.com/documentation/screencapturekit)

## 验收

同一构建从启动走到退出，完成主任务并验证中断恢复。留下操作、预期、实际结果、环境与缺项。只给涉及文字校正、查询等专项的任务附上对应的坐标、墨迹或结果集。

## 失败后

超时先判定 App 是否已激活、窗口 ID 是否正确、数据是否加载完与当前交互是否进入第一响应者。几何图但无图像时检查图形会话和截图过滤条件。录屏展示的像素有缩放时重采原图，重跑隔离项目。
