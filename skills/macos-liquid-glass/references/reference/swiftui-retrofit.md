# SwiftUI 实例 · 让画布保留自己的颜色

**目标**　画布、缩放状态和系统工具栏各有一个所有者。工具栏交给系统分组，只有画布上的缩放条需要自定义底板。旧系统保留相同的按钮、动作和读数。

## 1　先对照目标工程

找到原来的缩放来源、重置命令、可用范围及撤销策略。已有模型时，直接传进原有绑定与动作。不要再建一份镜像状态。已有工具栏时，先去掉单个按钮外层的背景看系统效果，再决定是否分组。若只改工具栏，做到这里即可。

## 2　独立试跑

下面是可以单独编译的演示。需要包含 macOS 26 API 的 SDK，运行目标可低至 macOS 12。接入真实工程时取所需视图片段，保留工程的原 `@main`。示例里的窗口尺寸、颜色与档位只服务这块合成画布。

```swift
import SwiftUI

@main
struct CanvasDemo: App {
    var body: some Scene {
        WindowGroup("缩放演练") { CanvasScene() }
    }
}

@MainActor
private final class CanvasModel: ObservableObject {
    @Published var zoom = 100
    @Published var night = false
}

private struct CanvasScene: View {
    @StateObject private var model = CanvasModel()

    var body: some View {
        ZStack {
            LinearGradient(
                colors: model.night ? [.indigo, .black] : [.mint, .white],
                startPoint: .topLeading, endPoint: .bottomTrailing
            )
            Image(systemName: "leaf.fill")
                .resizable()
                .aspectRatio(contentMode: .fit)
                .frame(width: CGFloat(model.zoom) * 0.8)
                .foregroundStyle(model.night ? Color.mint : Color.indigo)
                .accessibilityLabel("画布示例")
                .padding(.bottom, 64)
        }
        .overlay(alignment: .bottom) {
            ZoomStrip(zoom: $model.zoom).padding(.bottom, 16)
        }
        .frame(minWidth: 320, idealWidth: 520, minHeight: 280, idealHeight: 380)
        .toolbar {
            ToolbarItem(placement: .primaryAction) {
                Button { model.night.toggle() } label: {
                    Label("切换画布背景", systemImage: model.night ? "sun.max" : "moon")
                }
                .help("切换画布背景")
            }
        }
    }
}

private struct ZoomStrip: View {
    @Binding var zoom: Int
    @Environment(\.accessibilityReduceTransparency) private var reduce
    @Environment(\.colorSchemeContrast) private var contrast

    var body: some View {
        HStack(spacing: 8) {
            Button { zoom -= 25 } label: {
                Label("缩小", systemImage: "minus").labelStyle(.iconOnly)
                    .frame(width: 28, height: 28).contentShape(Rectangle())
            }
            .disabled(zoom <= 50)
            .help("缩小")

            Button { zoom = 100 } label: {
                Text("\(zoom)%").monospacedDigit().frame(minWidth: 58, minHeight: 28)
            }
            .accessibilityLabel("重置缩放")
            .accessibilityValue("\(zoom)%")
            .help("恢复到 100%")

            Button { zoom += 25 } label: {
                Label("放大", systemImage: "plus").labelStyle(.iconOnly)
                    .frame(width: 28, height: 28).contentShape(Rectangle())
            }
            .disabled(zoom >= 200)
            .help("放大")
        }
        .buttonStyle(.borderless)
        .padding(.horizontal, 10)
        .padding(.vertical, 6)
        .modifier(ZoomSurface(opaque: reduce || contrast == .increased))
    }
}

private struct ZoomSurface: ViewModifier {
    let opaque: Bool

    @ViewBuilder func body(content: Content) -> some View {
        if #available(macOS 26.0, *) {
            content
                .background { if opaque { solid } }
                .glassEffect(opaque ? .identity : .regular, in: Capsule())
        } else {
            content.background { solid }
        }
    }

    private var solid: some View {
        Capsule()
            .fill(Color(nsColor: .windowBackgroundColor))
            .overlay(Capsule().strokeBorder(.secondary, lineWidth: 1))
    }
}
```

把代码块临时保存为 `CanvasDemo.swift` 后，在同一临时目录运行以下命令。示例不依赖项目资源、网络或用户文档。

```sh
xcrun swiftc -swift-version 6 -parse-as-library \
  -target "$(uname -m)-apple-macosx12.0" \
  -sdk "$(xcrun --sdk macosx --show-sdk-path)" \
  CanvasDemo.swift -o CanvasDemo
./CanvasDemo
```

## 3　看这四个细节

1. **原生工具栏先行。** 标准按钮沿用工具栏默认底板。若同一位置既有分享又有编辑，先看系统分组。需要分开相邻任务时，可在 macOS 26 起的 `toolbar` 内容里插入 `ToolbarSpacer(.fixed, placement: .primaryAction)`。静态状态信息像按钮时，再考虑对相应 `ToolbarItem` 使用 `.sharedBackgroundVisibility(.hidden)`。保留可点击项的命中区和按压反馈。
2. **只画一次。** 缩放条由一层胶囊承载。按钮保留自己的动作、禁用状态和辅助名称。先定内容和留白，再加材质。只有需要相互融合的多块玻璃才考虑局部 `GlassEffectContainer`。
3. **把偏好作用在底板。** 在 26 以上切换对比度或降低透明度时，按钮仍处于相同视图路径。旧系统走独立编译可用分支。若最低构建 SDK 看不到符号，单靠运行时判断无法编译，按工程实际工具链隔离相关源码。
4. **避让画布。** 这个例子只展示居中的图形。若实际是可滚动文档，让布局给浮条预留可滚达的底部空间，例如使用原容器的内容边距或 `safeAreaInset`。避免背景扩展层吞掉手势。特别测最后一行、缩放到极值和触控板惯性滚动。

## 4　验证

- 从 100% 点两次放大，读数应为 150%。点工具栏切换画布背景，读数仍为 150%。点读数重置，回到 100%。
- 到 50% 和 200% 时，对应方向禁用。把窗口缩到最小再放大，三个动作仍可触达。用键盘进入控件时，校验焦点环、辅助名称和值。
- 改变系统外观与合成画布背景是两组不同动作。分别核对浅深主题、窗口失焦、降低透明度和增强对比度。真实文档额外测双窗命令路由及撤销。
- 记录实际运行的系统。低部署目标编译成功只能证明通过编译器可用性检查。没有低版本设备时，把相应实窗检查列为未覆盖。

[Apple 的 SwiftUI 工具栏与分组演示](https://developer.apple.com/videos/play/wwdc2025/323/) · [自定义玻璃](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views) · [返回改造流程](retrofit.md)
