# 12 运行可重现的真实窗口验收

## 输入

项目的真实构建和启动入口、合成夹具、步骤 05 与 11 的门槛、终端或交互式测试宿主。

## 操作

1. 生成多个确定性数据集。小集用来逐行对照，包含空目录、正常条目、中文与组合字符、相同文件名不同路径、长路径、缺值、无权限目标和离线清单。大集用固定种子生成页边界、排序和快滚需要的数据。记录预期集合与夹具版本。用独立配置运行。
2. 先跑权限无关的单元、构建和查询等价性检查。然后用 Release bundle 走 LaunchServices 正常入口，确认看到该 PID 的目标窗口。等待条件采用状态断言和单调时钟超时。以异步任务实际完成为准。
3. 从 UI 命令进入测试。操作边栏、拖动分栏、点击输入留白、通过原生应答链键入、调整匹配开关，核对真实表的控件内容。关键点击应能证明命中矩形和实际焦点变化。结果必须检查已知代表条目和预期数量，覆盖筛选后的行、排序、快速查看、复制和保留选择。
4. 将项目的测试窗口以 ScreenCaptureKit 的本进程窗口过滤方式采原图。选实际的 window ID，使用 capture filter 的像素比例，保留配置和时间戳。窗口处于图形会话且合成已完成后捕获。校验窗口标题、尺寸、scale、阴影范围和颜色空间。
5. 按 [搜索几何](05-search-geometry.md) 量像素墨迹与净距。用与截图对应的 AX 快照核对搜索提示、按钮角色和选中项。对真实 IME、VoiceOver、外置屏和系统设置另记人工或自动动作证据。
6. 记录输入规范化发生的时刻。第一次点击、焦点切回、长文本、失活、不同屏幕规模和目录重载都实际验证。对失败状态跑第二遍重复动作，找出稳定复现条件，分离目标应用和测试输入的权限错误。
7. 让自动检查在失败时返回非零退出或明确错误报告。凡报告缺失、字段不足、图像未生成、时间超限或响应来自错误 PID，按失败或阻断处理。保存成功与失败样本，优先留可缩小的合成复现。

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

用干净资料夹、真实 bundle 和交互会话，从启动走到退出。至少留下窗口覆盖矩阵、真实字体、编辑器与清除区域的坐标、每个可适用输入状态的墨迹样本，以及代表性查询的真实结果对照。

## 失败后

超时先判定 App 是否已激活、窗口 ID 是否正确、数据是否加载完与当前交互是否进入第一响应者。几何图但无图像时检查图形会话和截图过滤条件。录屏展示的像素有缩放时重采原图，重跑隔离项目。
