# 查证资料和源码入口

实施时以目标工程构建使用的 SDK 和实际系统验证 API。外部链接提供学习与校对来源。本文的例子可以用 Apple SDK 单独检查。

## Apple 系统实现

- 先对照原样构建，观察系统工具栏、分组与内容边缘。[SwiftUI · WWDC25](https://developer.apple.com/videos/play/wwdc2025/323/) · [AppKit · WWDC25](https://developer.apple.com/videos/play/wwdc2025/310/)

- 查系统控件如何适配新外观、导航和背景，确认自定义工作区的层次。[Adopting Liquid Glass](https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass) · [Human Interface Guidelines · Materials](https://developer.apple.com/design/human-interface-guidelines/materials)
- 查 SwiftUI 的 group、形状、tint、交互、union、id 和转场。[Applying Liquid Glass to custom views](https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views) · [Landmarks sample](https://developer.apple.com/documentation/swiftui/landmarks-building-an-app-with-liquid-glass)
- 查 AppKit 的原生玻璃内容宿主、圆角、样式与容器。每个属性的实际可用性查 SDK 的 `NSGlassEffectView.h`。[NSGlassEffectView](https://developer.apple.com/documentation/appkit/nsglasseffectview) · [NSGlassEffectContainerView](https://developer.apple.com/documentation/appkit/nsglasseffectcontainerview)
- 查分段的任务语义、样式与 API 可用性。SwiftUI 的标签式选项会影响 VoiceOver 的宣告。跟手轨迹和取消范围需在具体系统复验。[设计指南](https://developer.apple.com/design/human-interface-guidelines/segmented-controls) · [TabsPickerStyle](https://developer.apple.com/documentation/swiftui/tabspickerstyle) · [NSSegmentedControl.Role.tabs](https://developer.apple.com/documentation/appkit/nssegmentedcontrol/role-swift.enum/tabs)
- 查系统布局、安全区、工具栏和面板的原生职责。[Human Interface Guidelines · Layout](https://developer.apple.com/design/human-interface-guidelines/layout) · [Human Interface Guidelines · Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility)
- 查文本编辑的 composition、候选坐标和当前编辑器。根据项目的布局、输入动作与控件角色实际核对。[NSTextInputClient](https://developer.apple.com/documentation/appkit/nstextinputclient) · [NSControl.currentEditor()](https://developer.apple.com/documentation/appkit/nscontrol/currenteditor%28%29)
- 查视图依赖与更新耗时、主线程与渲染过程差异。[Understanding and improving SwiftUI performance](https://developer.apple.com/documentation/Xcode/understanding-and-improving-swiftui-performance) · [Explore UI animation hitches and the render loop](https://developer.apple.com/videos/play/tech-talks/10855/) · [Demystify and eliminate hitches in the render phase](https://developer.apple.com/videos/play/tech-talks/10857/)
- 查供验证使用的窗口采集与分发验证流程。[ScreenCaptureKit](https://developer.apple.com/documentation/screencapturekit) · [Notarizing macOS software before distribution](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution)

## 可迁移的开源实现

- IINA 的 `TranslucentView` 用独立 wrapper 管内容与 padding，原生宿主把 wrapper 放入 `contentView`。学习容器所有权和尺寸边界。[IINA 固定提交的 TranslucentView](https://github.com/iina/iina/blob/faaf6750de24d195dae54a32c6da97e2bfad4474/iina/TranslucentView.swift)
- CotEditor 的 Command Bar 给候选独立焦点与辅助焦点，支持方向键与可访问动作。学习同一行的身份如何对应焦点。[CotEditor 固定提交的 Command Bar](https://github.com/coteditor/CotEditor/blob/457f069b03856b1a0cc5c9ee73c0517d85c290d7/CotEditor/Sources/Panels/Command%20Bar/CommandBarView.swift)
- Leader Key 的主窗口适合检查快捷入口、可见性和窗口生命周期。打开主窗口实现，再追踪命令接收方和可视状态。[Leader Key 固定提交的 MainWindow](https://github.com/mikker/LeaderKey/blob/16bcb307dcc5309fbc3a00fe398d913e1f7ddc51/Leader%20Key/MainWindow.swift)

沿用架构经验时先读各项目许可和具体实现，记录所查看的版本。必要时重写对应的实现，保持本项目适用的代码与许可。

## 测量及案例

- 相对亮度与对比度比值公式用于本手册的墨迹诊断，玻璃实际可读性还需结合背景、几何和辅助功能验收。[W3C WCAG 2.2 对比度解释](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)
- 历史数据记录了同一文件索引上的对照轮次，并用实际安装盘重复首击、字段、侧栏和结果验证。[Everything v0.21.1 验收记录](https://github.com/wondersus/Everything/blob/v0.21.1/docs/VALIDATION.md) · [逐轮性能样本](https://github.com/wondersus/Everything/blob/v0.21.1/docs/search-ui-iterations.json)

## Blulet

[实战案例](blulet.md)采用 [Blulet 1.5.2](https://github.com/wondersus/Blulet/tree/5b5341318d30eb0aaef92129547e57236c66c7bf) 解释实现。历史观察对应案例表中注明的各版本。

- [NSGlassEffectView](https://developer.apple.com/documentation/appkit/nsglasseffectview) 与 [Surface 的材质切换](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/Surface_mac.mm#L154-L190) 展示如何接入同一个内容视图。自有容器要保住控件身份和备用底色。
- [CALayer 展示层](https://developer.apple.com/documentation/quartzcore/calayer/presentation%28%29)提供当前画面的近似状态。[过渡层](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/PadMotion_mac.mm#L141-L264)管理首帧、反向和完成代次，[按钮布局](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/Pads_mac.mm#L664-L696)管理焦点、顺序和命中。
- [NSDraggingDestination](https://developer.apple.com/documentation/appkit/nsdraggingdestination)、[接收与清理](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/Surface_mac.mm#L481-L535) 和 [按文件类型选目标](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/App_mac.mm#L249-L280) 说明窗口内引导、有效落点和最终提交各在何时发生。
- [短名单和搜索全集](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/PluginRefresh_mac.mm#L251-L276)、[选中项与输入法](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/EffectPicker_mac.mm#L326-L401) 和 [提交前校验原槽](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/App_mac.mm#L654-L675) 可对照检查不同身份。
- [播放命令](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/App_mac.mm#L440-L515) 和 [设备队列及输出回调](https://github.com/wondersus/Blulet/blob/5b5341318d30eb0aaef92129547e57236c66c7bf/src/native/blulet.fx/Output_mac.mm#L118-L217) 将按键响应、设备就绪及暂停时的位置推进分开。
- [FX 1.4.0 分合与焦点测试](https://github.com/wondersus/Blulet/blob/5b1cefa17cca8c6148dc56f0a8a8a46f6bd3287d/tests/Blulet/FXPads_mac.mm#L92-L129) 和 [间距、滑轨落点测试](https://github.com/wondersus/Blulet/blob/5b1cefa17cca8c6148dc56f0a8a8a46f6bd3287d/tests/Blulet/FXRails_mac.mm#L16-L65) 提供合成操作与断言。实窗逐帧检查另行记录。
