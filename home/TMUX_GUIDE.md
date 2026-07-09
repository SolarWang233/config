# tmux 使用说明

这份文档按你当前机器上的配置来写，适合直接上手。

你的 `tmux` 配置文件在：

- [~/.tmux.conf](/home/vs-qr/.tmux.conf:1)

## 1. tmux 是什么

`tmux` 是一个终端复用器。

你可以把它理解成：

- 一个终端里开多个窗口
- 一个窗口里再分成多个面板
- 断开后进程还能继续跑
- 下次回来还能接着用

这对下面这些场景很有用：

- 一边写代码，一边跑服务
- SSH 断开后任务不丢
- 同时看日志、编辑器、命令行

## 2. 最快上手

### 启动 tmux

```bash
tmux
```

启动后你就进入了一个 `tmux session`。

### 退出但不关闭任务

按：

```text
Ctrl+b 然后按 d
```

这叫“分离”会话。里面运行的程序不会停。

### 回到刚才的会话

```bash
tmux attach
```

如果有多个会话，先看列表：

```bash
tmux ls
```

再进入指定会话：

```bash
tmux attach -t 名字
```

## 3. 你需要记住的核心概念

`tmux` 里常见三层结构：

- `session`：一个工作空间
- `window`：类似标签页
- `pane`：窗口里的分屏

可以理解成：

- `session` = 一个项目
- `window` = 一个任务页
- `pane` = 同页里的多个终端区域

## 4. Prefix 键

在 `tmux` 里，大部分快捷键都要先按一个前导键。

默认前导键是：

```text
Ctrl+b
```

文档里如果写：

```text
prefix + d
```

意思就是：

1. 先按 `Ctrl+b`
2. 松开
3. 再按 `d`

## 5. 会话管理

### 新建一个带名字的会话

```bash
tmux new -s work
```

### 查看所有会话

```bash
tmux ls
```

### 进入指定会话

```bash
tmux attach -t work
```

### 杀掉一个会话

```bash
tmux kill-session -t work
```

### 在 tmux 里查看并切换会话

按：

```text
prefix + s
```

## 6. 窗口管理

### 新建窗口

按：

```text
prefix + c
```

### 切到下一个窗口

```text
prefix + n
```

### 切到上一个窗口

```text
prefix + p
```

### 按编号切窗口

```text
prefix + 1
prefix + 2
prefix + 3
```

### 重命名当前窗口

```text
prefix + ,
```

### 关闭当前窗口

直接在该窗口里输入：

```bash
exit
```

如果窗口里还有程序在跑，结束程序后窗口才会关闭。

## 7. 分屏管理

你这台机器上已经配了更顺手的分屏键。

### 左右分屏

```text
prefix + |
```

### 上下分屏

```text
prefix + -
```

### 在 pane 之间移动

你已经配置成 `vim` 风格：

```text
prefix + h  向左
prefix + j  向下
prefix + k  向上
prefix + l  向右
```

### 关闭当前 pane

在当前 pane 里输入：

```bash
exit
```

## 8. 鼠标支持

你的配置已经开启鼠标：

- 可以用鼠标点选 pane
- 可以拖动调整 pane 大小
- 可以滚轮查看输出

如果鼠标滚动看起来不顺手，先进入复制模式会更稳定，见下面第 9 节。

## 9. 复制模式

你的配置已经启用 `vi` 风格复制模式。

### 进入复制模式

```text
prefix + [
```

进入后常用按键：

- `j` `k` 上下移动
- `h` `l` 左右移动
- `PageUp` `PageDown` 翻页
- `/` 搜索
- `q` 退出复制模式

### 用鼠标滚动

开启鼠标后，也可以直接滚动历史输出。

## 10. 重新加载配置

你已经配置了快捷键：

```text
prefix + r
```

它会重新加载 `~/.tmux.conf`。

也可以手动执行：

```bash
tmux source-file ~/.tmux.conf
```

## 11. 常用工作流

### 工作流 1：开发一个项目

1. 开一个会话：

```bash
tmux new -s project
```

2. 左右分屏：

```text
prefix + |
```

3. 左边跑编辑器，例如：

```bash
vim
```

4. 右边跑服务：

```bash
npm run dev
```

5. 再开一个窗口看日志：

```text
prefix + c
```

### 工作流 2：远程机器长期任务

1. SSH 到机器
2. 开一个会话：

```bash
tmux new -s train
```

3. 跑你的任务
4. 按 `prefix + d` 分离
5. 断开 SSH
6. 下次回来执行：

```bash
tmux attach -t train
```

## 12. 最常用命令速查

```bash
tmux                  # 新建会话
tmux new -s work      # 新建命名会话
tmux ls               # 查看会话
tmux attach           # 回到最近会话
tmux attach -t work   # 回到指定会话
tmux kill-session -t work  # 删除会话
tmux source-file ~/.tmux.conf  # 重新加载配置
```

## 13. 最常用快捷键速查

前导键：

```text
Ctrl+b
```

常用快捷键：

```text
prefix + d   分离会话
prefix + c   新建窗口
prefix + n   下一个窗口
prefix + p   上一个窗口
prefix + s   查看会话
prefix + |   左右分屏
prefix + -   上下分屏
prefix + h   到左边 pane
prefix + j   到下边 pane
prefix + k   到上边 pane
prefix + l   到右边 pane
prefix + [   进入复制模式
prefix + r   重载配置
```

## 14. 你现在最值得先记住的 5 个操作

先只记这 5 个就够用了：

1. `tmux`
2. `prefix + d`
3. `tmux attach`
4. `prefix + |`
5. `prefix + h/j/k/l`

## 15. 常见问题

### 我关掉终端了，程序还在吗？

如果你只是：

- 还在 `tmux` 里运行程序
- 然后用了 `prefix + d` 分离

那程序通常还在。

### 我怎么退出 tmux？

如果你想彻底结束当前 pane 或窗口，直接输入：

```bash
exit
```

如果所有窗口都退出了，这个会话也会结束。

### 我忘了有哪些会话

```bash
tmux ls
```

### 我按了快捷键没反应

确认你是：

1. 先按 `Ctrl+b`
2. 松开
3. 再按后面的键

不是同时按住所有键。

## 16. 推荐你下一步这样用

第一次实际使用，建议你就做这组动作：

1. 运行：

```bash
tmux new -s demo
```

2. 按：

```text
Ctrl+b 然后 |
```

3. 左边执行：

```bash
pwd
```

4. 右边执行：

```bash
htop
```

5. 按：

```text
Ctrl+b 然后 d
```

6. 再执行：

```bash
tmux attach -t demo
```

你就能立刻理解 `tmux` 的核心价值。
