# focus-tui

> 终端番茄钟 & 专注追踪器 —— 在终端中专注工作，用数据看见自己的进步。

[![CI](https://github.com/dcz6360/focus-tui/actions/workflows/ci.yml/badge.svg)](https://github.com/dcz6360/focus-tui/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Version](https://img.shields.io/badge/version-0.1.0-orange)

[English](./README.en.md)

`focus-tui` 是一个纯命令行的番茄钟应用。启动后进入全屏 TUI，居中显示醒目的倒计时，
支持开始 / 暂停 / 跳过 / 退出；每完成一个番茄钟，会话会自动记录到本地 SQLite 数据库，
并提供周维度统计：专注小时数、连续天数（streak）、最佳专注时段与按日分布。

---

## 特性

- **全屏交互式 TUI**：基于 [rich](https://github.com/Textualize/rich) 的 `Live` 渲染，居中大字倒计时，状态一目了然。
- **完整番茄钟循环**：25 分钟工作 / 5 分钟休息自动切换，可自定义时长。
- **非阻塞键盘控制**：跨平台按键检测（Windows 用 `msvcrt`，类 Unix 用 `select`）。
- **本地持久化**：所有会话记录存于 `~/.focus-tui/sessions.db`，无需联网，数据归你所有。
- **丰富统计**：专注时长、番茄钟数、连续天数 streak、最佳时段、按日分布，全部用 rich 表格渲染。
- **优雅退出**：`Ctrl+C` 或 `Q` 均可安全退出并恢复终端。
- **零外部服务**：仅依赖 `rich`，数据库用 Python 标准库 `sqlite3`。

---

## 界面说明

> 项目不含二进制截图，以下为 TUI 界面的文字描述（运行 `focus-tui` 即可看到实际效果）。

```
┌ focus-tui 番茄钟 ─────────────────────────────────────────────┐
│                                                                │
│                       [ WORK ]                                 │
│                                                                │
│                       24:37                                    │
│                                                                │
│         已完成番茄钟: 3   工作 25 分钟 / 休息 5 分钟            │
│                                                                │
│          [Space] 开始/暂停   [N] 跳过   [Q] 退出                │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

- 顶部标题 `focus-tui 番茄钟`。
- 状态指示随阶段变色：`WORK`（红色）/ `BREAK`（绿色）/ `PAUSED`（黄色）。
- 居中倒计时：不足 1 小时显示 `MM:SS`，超过 1 小时显示 `HH:MM:SS`。
- 底部按键提示始终可见。

统计视图（`focus-tui stats`）则输出两张 rich 表格：一张汇总指标，一张按日分布。

---

## 安装

### 方式一：pipx（推荐）

```bash
pipx install focus-tui
```

### 方式二：pip

```bash
pip install focus-tui
```

### 从源码安装（开发用）

```bash
git clone https://github.com/dcz6360/focus-tui.git
cd focus-tui
pip install -e .
```

> 最低要求 Python 3.9+。运行时唯一第三方依赖为 `rich`。

---

## 用法

### 启动番茄钟（默认）

```bash
focus-tui
```

默认 25 分钟工作、5 分钟休息。自定义时长：

```bash
focus-tui --work 30 --break 5
```

### 查看统计

```bash
focus-tui stats          # 本周统计摘要
focus-tui stats --all    # 全部历史统计
```

### 清空数据

```bash
focus-tui reset          # 带二次确认提示
```

### 帮助

```bash
focus-tui --help
focus-tui --version
```

---

## 快捷键（TUI 模式）

| 按键 | 功能 |
| --- | --- |
| `Space` | 开始 / 暂停倒计时 |
| `N` | 跳过当前阶段，直接进入下一阶段（不计入完成） |
| `Q` | 退出程序 |
| `Ctrl+C` | 安全退出并恢复终端 |

---

## 数据存储位置

- 数据库：`~/.focus-tui/sessions.db`（跨平台，使用 `pathlib.Path.home()`）。
- 目录与表会在首次运行时自动创建，无需手动初始化。
- 可通过环境变量 `FOCUS_TUI_DB=/path/to/sessions.db` 覆盖数据库位置（便于测试或多配置隔离）。

### 数据库结构

```sql
CREATE TABLE sessions (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    start_ts     REAL    NOT NULL,   -- 会话开始时间戳
    duration_min INTEGER NOT NULL,   -- 时长（分钟）
    type         TEXT    NOT NULL,   -- 'WORK' 或 'BREAK'
    day          TEXT    NOT NULL    -- 'YYYY-MM-DD'，便于按日聚合
);
```

---

## 自定义配置

通过命令行参数自定义工作 / 休息时长（单位：分钟）：

```bash
focus-tui --work 50 --break 10
```

- `--work`：单个番茄钟工作时长，默认 `25`。
- `--break`：休息时长，默认 `5`。

> 统计子命令同样接受这些参数（虽然统计本身不使用），以便统一调用习惯。

---

## 项目结构

```
focus-tui/
├── .github/
│   └── workflows/
│       └── ci.yml
├── README.md
├── README.en.md
├── CONTRIBUTING.md
├── LICENSE
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── src/
│   └── focus_tui/
│       ├── __init__.py     # 版本号
│       ├── __main__.py     # 支持 python -m focus_tui
│       ├── cli.py          # argparse 入口与子命令分发
│       ├── storage.py      # SQLite 封装
│       ├── tui.py          # rich Live 倒计时主循环
│       └── stats.py        # rich 表格统计渲染
└── tests/
    └── test_storage.py
```

---

## 开发

```bash
pip install -e .
pip install pytest
python -m pytest tests/ -q
```

提交 Issue 或 Pull Request 前，请先阅读 [CONTRIBUTING.md](./CONTRIBUTING.md)。

---

## 仓库

- GitHub: https://github.com/dcz6360/focus-tui
- Issues: https://github.com/dcz6360/focus-tui/issues

---

## License

[MIT](./LICENSE) © 2026 focus-tui contributors
