# 安装 macOS 液态玻璃技能

安装一次后，本机不同工程都能使用 `macos-liquid-glass`。安装单元包含改造流程、SwiftUI 和 AppKit 实例、只读盘点脚本、分步指南和验收模板。安装后的指南可以从本地读取。[Skill 目录](skills/macos-liquid-glass)

## 多客户端安装

Codex、Google Antigravity 和 Microsoft Freehand 使用同一份 [macos-liquid-glass](skills/macos-liquid-glass)。复制整个目录，保留 `SKILL.md`、`references/`、`scripts/` 和随包元数据。只复制入口会丢失案例和检查工具。

| 客户端 | 个人安装根目录 | 如何确认 |
| --- | --- | --- |
| Antigravity App、IDE、CLI | `~/.gemini/config/skills/` | 在本地新对话输入 `/macos-liquid-glass`，查看技能候选。CLI 也可以用 `/skills reload` 刷新 |
| Freehand | `~/.freehand/skills/` 或自定义的 `$FREEHAND_HOME/skills/` | 在目标目录执行 `freehand skills`，或在客户端输入 `/skills`，核对名称和入口路径 |
| Codex | `$CODEX_HOME/skills/`，默认 `~/.codex/skills/` | 新对话输入 `$macos-liquid-glass` |

在已检查的本仓库根目录执行下面的命令。默认安装到 Antigravity 和 Freehand 的个人目录。只装一个客户端时，从 `for` 行删除另一个路径即可。已有同名技能时跳过，避免覆盖本地编辑。

```sh
(
  set -eu
  src=skills/macos-liquid-glass
  python3 scripts/sync_skill.py
  for root in "$HOME/.gemini/config/skills" "${FREEHAND_HOME:-$HOME/.freehand}/skills"; do
    dest="$root/macos-liquid-glass"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      printf '已存在，跳过 %s\n' "$dest"
      continue
    fi
    mkdir -p "$root"
    cp -R "$src" "$dest"
    diff -qr "$src" "$dest"
    printf '已安装 %s\n' "$dest"
  done
)
```

两个客户端还支持默认个人配置下的 `~/.agents/skills/`。只希望在某一项目使用时，选择受信任项目的 `.agents/skills/`。在同一客户端选一种方式即可，遇到旧版本时先查同名覆盖。更新前先对照目录，把需要保留的旧副本放到所有技能搜索路径以外，再安装新副本。回滚时换回旧副本。Antigravity 的本地安装仅供本机使用，远程会话按其远程技能说明配置。

从空目录启动新会话，试着问「请使用 macos-liquid-glass 技能，只读诊断一个 AppKit 问题。右半格持有焦点时合并，动画还没结束又分开，画面闪白。如何定位？」应能定位 `references/reference/blulet.md`，核对焦点交接、首帧绘制与过期完成回调。列表能发现技能和模型实际读到对应步骤需分开验证。

[Google Antigravity 官方技能目录与调用说明](https://antigravity.google/docs/skills/) · [Microsoft Freehand 的技能查找顺序与命令](https://github.com/microsoft/FreeHand/blob/main/docs/usage.md#skills)

## 从 Codex 安装

将下面这行发给本机 Codex。安装器会从公开仓库取出指定目录。

```text
$skill-installer 请安装 https://github.com/wondersus/liquid-glass-agent-playbook/tree/main/skills/macos-liquid-glass
```

安装完成后，在目标工程的下一轮对话中描述原生 macOS 界面任务即可。指定使用时，输入 `$macos-liquid-glass` 再写需求。如果当前客户端尚未刷新列表，重新打开 Codex。[Codex 的 Skill 发现与调用](https://learn.chatgpt.com/docs/build-skills)

## 从终端安装到 Codex

带有内置 `skill-installer` 的本地 Codex 可直接使用同一安装器。下面的命令安装 `main`，需要 Python 3 和网络。固定版本时，在参数末尾加 `--ref` 和目标提交的完整 SHA。

```sh
codex_dir="${CODEX_HOME:-$HOME/.codex}"
python3 "$codex_dir/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo wondersus/liquid-glass-agent-playbook \
  --path skills/macos-liquid-glass
```

安装器会打印目标位置。默认是 `${CODEX_HOME:-$HOME/.codex}/skills/macos-liquid-glass`。遇到同名目录时安装器会停下，保护该目录中的编辑。更新时可先用相同命令附加 `--dest "$(mktemp -d)"` 下载候选副本，对比内容，再把原目录移到技能搜索路径以外保存、将候选副本移到原位置。回滚时换回保存的目录。

## 在 Codex 接手另一个工程

在新项目的对话里使用 `$macos-liquid-glass`，可直接复制[改造提示词](README.md)。不需要把手册或模板放入目标仓库。可选的本地盘点只使用 Python 3.9+ 标准库，在目标工程的根目录执行。

```sh
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/macos-liquid-glass"
python3 "$skill_dir/scripts/audit_ui.py" .
```

输出为候选位置、版本线索和跳过统计。用 `--json` 供程序读取。只检查指定目录，不联网、不执行项目脚本。命中并不代表需要改动。详见[改造流程](reference/retrofit.md)。

## 在 Codex 验证自然触发和指定调用

从指南仓库以外的工程发起任务，排除仓库内 `AGENTS.md` 的影响。以下需求可以直接发送。

| 调用方式 | 输入 |
| --- | --- |
| 自然语言 | 我在做原生 macOS 窗口，搜索框的中文占位看起来偏高。2× 截图中，胶囊的纵向像素范围是 [120,200)，占位文字墨迹是 [138,170)。请换算成点，告诉我接下来怎样验证该改哪一层。只做诊断。 |
| 指定 Skill | `$macos-liquid-glass` 我的 AppKit 侧栏在连续切换时高亮会跳回旧位置。请给出一次可复现的诊断和验收步骤。 |

第一例的上、下留白分别为 9 pt、15 pt，墨迹中心偏高 3 pt。再分别测空占位、正在编辑和非空失焦，才能定位具体绘制路径。第二例可检查高亮层中途换目标与系统减少动态效果。观察 Codex 实际读取的本机 `SKILL.md` 和相应步骤页，能区分真正调用和仅凭题面得到相同答案。

命令行可在空目录中复测，并在本机查看工具事件。把日志放在测试工作目录以外，便于确认无工程上下文参与。`codex exec` 需要已登录的 Codex CLI。[Codex 非交互运行说明](https://learn.chatgpt.com/docs/non-interactive-mode)

```sh
work=$(mktemp -d)
trace=$(mktemp)
codex exec --ephemeral --skip-git-repo-check --sandbox read-only \
  -C "$work" --json \
  '我在做原生 macOS 窗口，搜索框的中文占位看起来偏高。2× 截图里胶囊的纵向像素范围是 [120,200)，占位墨迹是 [138,170)。请换算成点，告诉我接下来怎样验证该改哪一层。只做诊断。' \
  > "$trace"
less "$trace"
```

本机已从空目录验证控件一致性问题能自然触发新版技能。此前还分别检查了指定调用、原生设置面板实现和普通终端问题。设置面板另经 Swift 6 编译及 8 项 AppKit 运行断言。[实测环境、提示词和结果](docs/skill-verification.md)
