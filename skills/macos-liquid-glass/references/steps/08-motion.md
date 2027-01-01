# 08 让动画响应快、可中断

## 输入

每个可动元素的起点和终点、状态的唯一来源、系统减少动态效果设置、基线和操作节奏。

## 操作

1. 为一次动作写时间顺序。点击先确认选择、焦点或已接受的状态，然后动画显示变化。查询、磁盘读取、图标解码、整表刷新作为异步工作。状态存量与选择变化更新各自的小范围。
2. 给高频过渡建立稳定的可动实体。例如侧栏按钮自己改变选区，一个非交互高亮图层跟随选中行的 anchor。把 anchor 从滚动内容转换成目标容器并对齐 backing 像素。缩放或跨显示器后按当前比例重新求目标。
3. 在高亮层上用短、可打断的位移动作。侧栏可从 135 ms ease-out 起步。聚焦描边只改不透明度，切换选中项时行高、字号和图标占位稳定。Popup 和整窗过渡优先用系统已有的动效。
4. 动画重定向时先读 presentation layer 的实际位置，再更新模型层到目标。更换同一个动画键，尽量维持当前位置连续。避免让查询、结果表和边栏整棵树同时被宽泛的 `withAnimation` 捕获。
5. 在首次布局、宽度变化、目标隐去或减少动态效果生效时直接完成布局。系统设置在动画中途改变时移除运行中的动画，落到强一致的模型位置。失焦时用可辨别的静态反馈。
6. 连点、反向导航、快速滚动并改变选择、切换 Reduce Motion、拖慢布局、移到不同缩放屏幕和后台回填同组执行。指标分别记录输入到选择、分栏开始与结束、主线程显示回调和实际画面掉帧。
7. 控制图层生命周期。复用同一图层，在去掉选区时隐藏或更新状态，停止不在屏幕内的计时器和动效。颜色或位置相同且系统偏好未改变时跳过多余事务。

### 跟手与吸附分开观察

先看系统控件自身的跟踪。按住后缓慢移动，用相邻两格之间的画面和绑定值区分连续跟手、离散切换和松手后的动画。原生控件能完成目标时保留它的时序。自绘确有必要时，按下记住抓取点，拖动期间使用当前坐标，放手后才做可中断的吸附。给每个输入事件都开一次缓动会让滑块追在指针后面。[分段对照与验收](../reference/segmented-controls.md)

### 一个控件变成两个时

先画过渡层起始帧，再接管外观。保留真实控件的身份和可访问名称。合并时先转移焦点，再移出消失的一半。反向时让旧完成回调失效，检查静态落位后是否还有遮罩。用[一排四格切八格的演练](../reference/blulet.md)核对奇数像素余量、间距、光标和动画中的命中。

### AppKit 位置动画骨架

该示例适合没有旋转和缩放的选区底板。调用方在图层父坐标下给出已像素对齐的 `target`；第一次使用或改变宽度时以 `animate: false` 调用。

```swift
import AppKit
import QuartzCore

@MainActor
func moveSelectionLayer(
    _ layer: CALayer,
    to target: CGRect,
    animate: Bool,
    reduceMotion: Bool
) {
    let animationKey = "selection-position"
    let start = layer.presentation()?.position ?? layer.position
    let keepsSize = layer.bounds.size == target.size

    layer.removeAnimation(forKey: animationKey)

    CATransaction.begin()
    CATransaction.setDisableActions(true)
    layer.frame = target
    CATransaction.commit()

    guard animate, !reduceMotion, keepsSize, start != layer.position else { return }

    let shift = CABasicAnimation(keyPath: "position")
    shift.fromValue = NSValue(point: start)
    shift.toValue = NSValue(point: layer.position)
    shift.duration = 0.135
    shift.timingFunction = CAMediaTimingFunction(name: .easeOut)
    layer.add(shift, forKey: animationKey)
}
```

调用端若在动作中收到相同目的地的事件，应当用其状态合并策略保留正在运行的交互。实际边框像素检查读真实窗口；图层位置采样用于确定动效出的哪一步。

## 验收

记录快速交替点击、动画途中换目标、宽度改变、跨屏、减少动态效果中途开启和最后一次实际焦点。动画结束的选区与数据范围一致，静态分支在当前帧落位。报告中写明时长、回调采样定义、p95、最大值和样本数。

## 失败后

出现抖动时核对滚动坐标、主布局是否随状态抖动，以及动画从 presentation 的实坐标还是旧目标起步。点击快而分栏慢，就分别采样 SwiftUI 更新频率、AppKit 布局和渲染服务器，针对挡路的一层缩小更新范围。
