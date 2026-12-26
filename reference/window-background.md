# 只关闭主窗口背景透明，保留控件玻璃

适用于「桌面颜色干扰阅读，但我还想保留搜索框和工具栏的玻璃」。目标是让主窗口的底色稳定，其他控件继续按原逻辑取材。玻璃下方的颜色变了，反射和取色可能随之变化。

## 1　圈定开关的作用范围

1. 在同一份合成内容后面切换纯亮、纯暗或高纹理背景，确定干扰来自窗后、窗口内部还是列表自身。只有窗后透色才从窗口底板入手。
2. 沿主场景查找 `.containerBackground(…, for: .window)`、`NSVisualEffectView` 的 `.behindWindow`、额外的半透明遮罩和滚动区底色。若主窗口与设置窗口共用修饰器，只从主窗口传入这个偏好。多个文档窗口共用设置还是各自保存，按原产品约定决定。
3. 在「外观」附近放原生开关。标签用「关闭透明效果」时，附一句「仅将主窗口背景改为实色，保留控件的玻璃效果」。已固定为实底的旧系统无需展示无效开关。

## 2　分开保存与绘制

| 应用开关 | 系统或原有规则要求实底 | 主窗口底色 |
| --- | --- | --- |
| 关闭 | 否 | 原来使用的材质与衬色 |
| 开启 | 否 | 随深浅色变化的系统实色 |
| 任意 | 是 | 实色，保留用户在应用里选择的值 |

只保存用户的意图。首次启动、旧配置缺键和恢复默认值都回到原外观。系统「减弱透明度」仍然优先。若原应用在「增强对比度」时也改用实底，保留这条规则。系统偏好恢复后按应用保存的值重新绘制。

## 3　只更新原窗口的底板

以下 SwiftUI 片段假设项目从 macOS 26 起才给主窗口加材质，原先在增强对比度时使用实底。`26` 是这个项目的启用条件。其他项目沿用其实际的版本分支与背景样式。把 `MainWindowBackground` 放到主窗口内容根部，设置行放进原有表单。

```swift
import SwiftUI

struct MainWindowBackground: ViewModifier {
    let userPrefersSolid: Bool
    @Environment(\.accessibilityReduceTransparency) private var reduce
    @Environment(\.colorSchemeContrast) private var contrast

    func body(content: Content) -> some View {
        if #available(macOS 26, *) {
            let solid = userPrefersSolid || reduce || contrast == .increased
            let style = solid
                ? AnyShapeStyle(Color(nsColor: .windowBackgroundColor))
                : AnyShapeStyle(Material.regular)
            content.containerBackground(style, for: .window)
        } else {
            content
        }
    }
}

struct BackgroundSetting: View {
    @Binding var userPrefersSolid: Bool

    var body: some View {
        if #available(macOS 26, *) {
            let detail = "仅将主窗口背景改为实色，保留控件的玻璃效果。"
            Toggle(isOn: $userPrefersSolid) {
                Text("关闭透明效果")
                Text(detail)
            }
            .toggleStyle(.switch)
            .accessibilityLabel("关闭透明效果")
            .accessibilityHint(Text(detail))
        }
    }
}
```

- **接入设置。** 沿用项目的设置模型。使用 UserDefaults 的小型应用可以在共同的场景所有者声明 `@AppStorage("opaqueMainWindow") private var opaque = false`。主窗口内容接 `.modifier(MainWindowBackground(userPrefersSolid: opaque))`，设置表单内放 `BackgroundSetting(userPrefersSolid: $opaque)`。已有 JSON 配置的应用将同一个布尔值接入原有读写、失败回滚和重置流程，避免再保存一份。
- **保留身份。** 开关只改变 `style`。若原来还叠有衬色，仅在材质模式下绘制这层衬色。不要用 `.id(opaque)` 重建根视图、调整整窗 `alphaValue`，或把偏好传给搜索框、按钮、菜单、设置窗和全局辅助功能环境。
- **AppKit 与混合工程。** 找到实际承载窗口背景的视图。若它是独立的装饰层，切换该层的显隐和其下的语义实底。若它还承载输入框和内容，先把底板与内容分开，避免连内容一起隐藏。保持窗口和第一响应者的原有归属。

## 4　用同一条操作复验

- 在辅助功能树里分别检查名称、提示和开关值。带两行文字的开关可能只读出说明，需要显式设置标签。核对实际系统朗读时另外记录 VoiceOver 结果。
- 当测试依赖窗口宽度时，先独立核对正常启动和键盘焦点，再在测试中设置宽窗与窄窗尺寸。上一轮恢复的窄窗可能把检查器变成弹出面板，令等待内嵌侧栏的测试超时。保留用户正常启动的窗口恢复行为。

- 先用旧配置启动，滚动到中部并选中一项，打开设置切换开关，再回到主窗口。检查选区、滚动位置、编辑内容和快捷键，确认无需重启。切换设置窗口时允许正常的焦点交接。
- 分别在浅色、深色和失焦时换窗后背景。实底模式下观察正文空白区，避开标题栏、阴影和控件。检查搜索框、工具栏、菜单和设置窗仍走原材质分支。关闭开关应恢复原先效果。
- 重新启动核对保存值。在隔离配置里模拟写入失败，检查开关和实际显示是否一起回退。结合系统「减弱透明度」验证上表，未获准改变系统设置时用已有测试环境注入，并标记为模拟。没有实机的旧版本只记录编译覆盖。

[Apple · 窗口背景作用域](https://developer.apple.com/documentation/swiftui/containerbackgroundplacement/window)说明 `Window` 与 `WindowGroup` 的底板位置。[Apple · 减弱透明度](https://developer.apple.com/documentation/swiftui/environmentvalues/accessibilityreducetransparency)说明系统偏好对应的背景要求。[返回材质步骤](../steps/03-material.md)
