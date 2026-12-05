# 在 Codex 安装 macOS 液态玻璃 Skill

安装一次后，本机不同工程都能使用 `macos-liquid-glass`。安装单元包含入口、15 个步骤、工作流清单、资料索引、案例、演练、故障索引和两份模板。安装后的指南可以从本地读取。[Skill 目录](skills/macos-liquid-glass)

## 从 Codex 安装

将下面这行发给本机 Codex。安装器会从公开仓库取出指定目录。

```text
$skill-installer 请安装 https://github.com/wondersus/liquid-glass-agent-playbook/tree/main/skills/macos-liquid-glass
```

安装完成后，在目标工程的下一轮对话中描述原生 macOS 界面任务即可。指定使用时，输入 `$macos-liquid-glass` 再写需求。如果当前客户端尚未刷新列表，重新打开 Codex。[Codex 的 Skill 发现与调用](https://learn.chatgpt.com/docs/build-skills)

## 从终端安装

带有内置 `skill-installer` 的本地 Codex 可直接使用同一安装器。下面的命令安装 `main`，需要 Python 3 和网络。固定版本时，在参数末尾加 `--ref` 和目标提交的完整 SHA。

```sh
codex_dir="${CODEX_HOME:-$HOME/.codex}"
python3 "$codex_dir/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo wondersus/liquid-glass-agent-playbook \
  --path skills/macos-liquid-glass
```

安装器会打印目标位置。默认是 `${CODEX_HOME:-$HOME/.codex}/skills/macos-liquid-glass`。遇到同名目录时安装器会停下，保护该目录中的编辑。更新时可先用相同命令附加 `--dest "$(mktemp -d)"` 下载候选副本，对比内容，再把原目录移到技能搜索路径以外保存、将候选副本移到原位置。回滚时换回保存的目录。

## 验证自然触发和指定调用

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

本机已用四个独立 Codex 会话检查隐式触发、指定调用、原生设置面板实现和普通终端问题。设置面板另经 Swift 6 编译及 8 项 AppKit 运行断言。[实测环境和结果](docs/skill-verification.md)
