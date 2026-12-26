# 给现有 AppKit 画布加一组浮动命令

“导出”等窗口命令留在 `NSToolbar`。用新 SDK 构建后先看系统分组、溢出和禁用态，必要时用 `NSToolbarItemGroup` 调整分组。工具栏项上不再套玻璃。[Apple 的工具栏分组示例](https://developer.apple.com/videos/play/wwdc2025/310/?time=136)

只有“缩小、放大”需要贴着画布时，才采用下例。假设现有 `zoomRow` 是只含两个普通命令按钮的 `NSStackView`，按钮已有名称、`target` 和 `action`，各自没有玻璃背景。在窗口搭建时，用 `_ = ZoomStrip(row: zoomRow, in: canvas)` 替换原先添加、定位这行按钮的代码。若画布可滚动，传入承载滚动视图的固定父视图，先装滚动视图。

```swift
import AppKit

@MainActor
final class ZoomStrip: NSView {
    private let padded = NSView()
    private let glass: NSView?
    private var surface: NSView?
    private let radius: CGFloat = 12

    init(row: NSStackView, in canvas: NSView) {
        if #available(macOS 26, *) {
            let effect = NSGlassEffectView(frame: .zero)
            effect.style = .regular
            effect.cornerRadius = radius
            glass = effect
        } else {
            glass = nil
        }
        super.init(frame: .zero)
        row.orientation = .horizontal
        row.alignment = .centerY
        row.spacing = 8
        row.edgeInsets = NSEdgeInsetsZero
        padded.translatesAutoresizingMaskIntoConstraints = false
        padded.addSubview(row)
        row.translatesAutoresizingMaskIntoConstraints = false
        translatesAutoresizingMaskIntoConstraints = false
        canvas.addSubview(self)
        let safe = canvas.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            row.leadingAnchor.constraint(equalTo: padded.leadingAnchor, constant: 10),
            row.trailingAnchor.constraint(equalTo: padded.trailingAnchor, constant: -10),
            row.topAnchor.constraint(equalTo: padded.topAnchor, constant: 6),
            row.bottomAnchor.constraint(equalTo: padded.bottomAnchor, constant: -6),
            centerXAnchor.constraint(equalTo: safe.centerXAnchor),
            bottomAnchor.constraint(equalTo: safe.bottomAnchor, constant: -16),
            leadingAnchor.constraint(greaterThanOrEqualTo: safe.leadingAnchor, constant: 8)
        ])
        NSWorkspace.shared.notificationCenter.addObserver(
            self, selector: #selector(displayChanged(_:)),
            name: NSWorkspace.accessibilityDisplayOptionsDidChangeNotification,
            object: nil)
        refresh()
    }

    required init?(coder: NSCoder) { nil }

    @objc nonisolated private func displayChanged(_ note: Notification) {
        Task { @MainActor [weak self] in self?.refresh() }
    }

    private func refresh() {
        needsDisplay = true
        let solid = NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency
        let next = solid ? padded : (glass ?? padded)
        guard next !== surface else { return }
        let focused = window?.firstResponder as? NSButton
        let restore = focused?.isDescendant(of: padded) == true
        surface?.removeFromSuperview()
        if #available(macOS 26, *), let effect = glass as? NSGlassEffectView {
            effect.contentView = next === padded ? nil : padded
        }
        surface = next
        next.translatesAutoresizingMaskIntoConstraints = false
        addSubview(next)
        NSLayoutConstraint.activate([
            next.leadingAnchor.constraint(equalTo: leadingAnchor),
            next.trailingAnchor.constraint(equalTo: trailingAnchor),
            next.topAnchor.constraint(equalTo: topAnchor),
            next.bottomAnchor.constraint(equalTo: bottomAnchor)
        ])
        if restore, let focused { window?.makeFirstResponder(focused) }
    }

    override func draw(_ dirtyRect: NSRect) {
        guard surface === padded else { return }
        let shape = NSBezierPath(roundedRect: bounds.insetBy(dx: 0.5, dy: 0.5),
                                 xRadius: radius, yRadius: radius)
        NSColor.windowBackgroundColor.withAlphaComponent(1).setFill()
        shape.fill()
        let strong = NSWorkspace.shared.accessibilityDisplayShouldIncreaseContrast
        (strong ? NSColor.labelColor : NSColor.separatorColor).setStroke()
        shape.stroke()
    }
}
```

- 两个短命令先用横向 10、纵向 6 pt 内边距，给边缘和焦点环留空间。按目标字号及最长译名复测，最窄画布须容纳整组和左右各 8 pt。内边距用外层 `padded` 的四条约束给出。横向 `NSStackView` 配合居中对齐时，不能只凭设置了 `edgeInsets` 就断定纵向留白已经生效。AppKit 自动对齐玻璃与 `contentView`，外层只固定当前表面的四边。[Apple 的内容布局示例](https://developer.apple.com/videos/play/wwdc2025/310/?time=1122)
- macOS 26 起，关闭“减弱透明度”时带留白的整行进入 `contentView`。旧系统或开启该选项时直接显示同一容器并绘制实底。用工作区通知中心监听已打开的窗口。[Apple 的显示选项通知](https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayoptionsdidchangenotification)
- 切换宿主会短暂移出视图树。实例相同也可能丢失第一响应者，示例仅尝试恢复组内原来聚焦的按钮。文本框和输入法组字需要保持编辑器挂载，另按[输入与焦点](../steps/06-input-focus.md)处理。

## 在原窗口复测

开启键盘导航，Tab 到“放大”，切换减弱透明度再返回，检查焦点环、空格触发一次、缩放值和禁用态。焦点在搜索框时再切一次，确认未抢焦点。换深色及增加对比度，缩到最窄，确认没有裁切、双重轮廓或约束冲突。旧系统单独验证实底和两条原命令。
