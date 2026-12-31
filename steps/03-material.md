# 03 安放系统 Liquid Glass

## 输入

窗口骨架、每个控件的交互语义、系统版本范围、系统外观与辅助功能要求。

## 操作

1. 给每个玻璃面写一句职责。先检查系统控件随 SDK 自动采用的样式和父容器的底材。侧栏导航、状态栏次要动作、结果表和正文优先沿用所在区域的表面。试着只移除局部轮廓，比较整窗的主次和入口辨识度。把决定及原因记入 `material_inventory`。见[控件一致性与实窗取证](../reference/control-consistency.md)。
2. 按动作等级选择原生样式。系统工具栏与标准控件先用默认样式。只有单独放在内容上方且需要突出轮廓的按钮才考虑 `.buttonStyle(.glass)`，一组操作至多给当前主命令使用 `.glassProminent`。开关保留系统 `Toggle` 与 switch 样式。仅当专属布局需要时，把 `glassEffect(_:in:)` 加到已完成几何布局的自定义控制容器。
3. 从 `regular` 起步。清透表面需要有稳定或可控的背景与充分的辨识度。在亮底、暗底、高纹理和非活动窗口实际观察。少量 tint 承担主次语义，同时用文字或形状保留信息。
4. 让关联的自定义玻璃项位于同一个局部 `GlassEffectContainer`，量测实际尺寸与间隔。紧邻的形状按预期融合后再启用动效。需独立命令轮廓时给足实际间隙。要给可点击的自定义材质增加系统触压反馈时使用 `.regular.interactive()`。只有同一个语义组使用 `glassEffectUnion(id:namespace:)`。配对的进入和退出效果用同一命名空间与稳定的 `glassEffectID(_:in:)`。
5. 按合成顺序落位。`NSViewRepresentable` 内的原生编辑器和文字属于材料宿主的内容。SwiftUI 从内容尺寸推导材质，AppKit 给 `NSGlassEffectView.contentView` 赋真实内容。装饰线和非交互符号关闭命中测试并从辅助树隐藏。用最终窗口截图检验文字是否被后加的透明兄弟视图覆盖。
6. 在减少透明度时用稳定的系统实色加语义边界。保持原生宿主的身份与布局，在材质位置切换 `.identity`。增加对比度适度增强边界和焦点。让系统样式按钮接受系统对材料和外观的调节。
7. 同一组验证 hover、press、focus、disabled、selected、inactive 及 VoiceOver。合成成本在性能步骤中按区域统计。滚动、每行更新、开关和弹层高频切换都需要检查大面积重绘。

优先对照目标宿主。可独立运行[SwiftUI 画布](../reference/swiftui-retrofit.md)，或按[AppKit 示例](../reference/appkit-retrofit.md)复用已有按钮。下列片段展示局部细节。

### 行高亮与容器的圆角不贴合

先看首行和末行靠近外框的两个角，再看中间行与分隔线。圆弧平行内缩时，内半径等于外半径减去净距。若内缩量不等，先分别量横向和纵向间距。原生连续曲线的可见轮廓还受形状和描边影响，用这个关系设初值，再看合成帧。[Apple 的同心圆角示例](https://developer.apple.com/videos/play/meet-with-apple/201/?time=3587)

Blulet 的三行效果器槽每行高 42 pt，上下左右各留 3 pt，高亮高 36 pt。玻璃容器的角半径取半个行高 21 pt，行内高亮取半个自身高度 18 pt，同一组尺寸也用于选中和拖放反馈。2× 原窗截图为 752 × 1122 px，三行模拟悬停的高亮起点相对容器顶边分别为 6、90、174 px。检查左右各 6 px、首尾各 6 px，相邻高亮间留 12 px 给分隔线。此例验证轮廓与净距，真实鼠标命中另测。改变行高后用新尺寸重算。

### 窗口背景影响阅读

先分清窗后透色与控件内部对比度。用户希望保留按钮和工具栏的玻璃时，把实底开关限制在主窗口底板。按[窗口背景与偏好](../reference/window-background.md)接入设置并验证旧配置、辅助功能优先级和恢复原样。

### SwiftUI 原生控制层

```swift
import SwiftUI

@available(macOS 26.0, *)
struct SearchCommandStrip: View {
    @Binding var query: String
    var showFilters: () -> Void
    @Environment(\.accessibilityReduceTransparency) private var reduceTransparency

    var body: some View {
        GlassEffectContainer(spacing: 6) {
            HStack(spacing: 10) {
                TextField("搜索", text: $query)
                    .textFieldStyle(.plain)
                    .padding(.horizontal, 12)
                    .frame(height: 40)
                    .frame(maxWidth: .infinity)
                    .background {
                        if reduceTransparency {
                            Capsule().fill(Color(nsColor: .textBackgroundColor))
                        }
                    }
                    .glassEffect(reduceTransparency ? .identity : .regular, in: Capsule())

                Button(action: showFilters) {
                    Label("匹配选项", systemImage: "line.3.horizontal.decrease")
                }
                .labelStyle(.iconOnly)
                .buttonStyle(.glass)
                .buttonBorderShape(.capsule)
                .help("匹配选项")
            }
        }
    }
}
```

把示例中的输入主体换为项目原生编辑器后，保留它的状态身份。字形对齐、辅助角色和候选窗口按 [步骤 05](05-search-geometry.md) 和 [步骤 06](06-input-focus.md) 验证。

### AppKit 原生玻璃宿主

```swift
import AppKit

@available(macOS 26.0, *)
@MainActor
func makeControlSurface(content: NSView, cornerRadius: CGFloat) -> NSGlassEffectView {
    let surface = NSGlassEffectView(frame: .zero)
    surface.style = .regular
    surface.cornerRadius = cornerRadius
    surface.contentView = content
    return surface
}
```

同一 macOS 27.2 SDK 中，`NSGlassEffectView` 与 `NSGlassEffectContainerView` 从 26.0 可用，`effectIsInteractive` 从 27.0 可用。只有需要交互反馈且编译 SDK 声明了该属性时，才在相应的 `#available` 分支使用它。AppKit 的玻璃宿主由 `contentView` 决定内容位置，同组宿主通过容器批处理。用目标窗口的真实 Auto Layout 约束决定宿主和内容尺寸。[Apple 自定义玻璃](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views) · [AppKit 玻璃宿主](https://developer.apple.com/documentation/appkit/nsglasseffectview)

## 验收

每个系统玻璃控件都能在真实窗口被点击并读出目的。控制层与文本的前后顺序正确。在深浅、非活动、减少透明度和增加对比度样本中可识别所有可操作区域。

## 失败后

文字几何正确但看起来发灰，先采样材质前后的同一字形并检查合成层次。轮廓意外粘连时查看容器范围、spacing、真实 shape 和转场锚点。透明度变化时键入中断，排查分支是否替换了文本宿主。
