# GridForge 项目配置

## 项目概述

GridForge 是一款极简几何风格的开放网格塔防游戏。核心机制：玩家在 10×10 网格上放置防御塔，用塔的位置引导敌人行进路径（mazing）。

- 平台：桌面客户端（Python + Pygame）
- 阶段：迷你原型（v0.1.0）
- 设计文档：[design.md](design.md)
- 技术方案：[plan.md](plan.md)
- 实现任务：[tasks.md](tasks.md)
- 版本记录：[version.md](version.md)

## 技术栈

- Python 3.10+，Pygame 2.x，PyYAML
- 包管理：Poetry（虚拟环境由 Poetry 自动管理）
- 测试框架：pytest
- 代码格式化：black（行宽 100）
- 代码检查：flake8
- 工具配置：`pyproject.toml`（Poetry、black、pytest）、`.flake8`（flake8）
- 配置格式：YAML，存档格式：JSON

## 开发命令

所有操作通过 `make` 执行，自动使用 Poetry 管理的虚拟环境：

| 命令 | 作用 |
|------|------|
| `make install` | 安装全部依赖（含 dev 依赖） |
| `make test` | 运行 pytest |
| `make format` | black 格式化 `src/` 和 `tests/` |
| `make format-check` | 仅检查格式，不修改 |
| `make lint` | flake8 代码规范检查 |
| `make check` | format-check + lint + test 一键全检 |
| `make clean` | 清理 `__pycache__`、`.pytest_cache` 等 |

直接使用 Poetry：
| 命令 | 作用 |
|------|------|
| `poetry run pytest` | 运行测试 |
| `poetry run black src tests` | 格式化 |
| `poetry run flake8 src tests` | Lint 检查 |
| `poetry run gridforge` | 启动游戏 |
| `poetry run python -c "from engine.game import Game; Game('src/data').run()"` | 直接启动 |

## 架构要点

- 分层架构：engine → core → entities → systems → ui → states
- 塔/敌人/弹道均采用 抽象基类 + 注册表 + YAML 配置 的可扩展设计
- 事件总线解耦跨系统通信
- 状态机管理游戏模式切换

## 开发流程

- TDD：奇数任务写测试，偶数任务写实现
- 每个任务只修改一个文件
- 依赖顺序见 tasks.md 中的依赖关系图
- 实现完成后运行 `make check` 确保格式、lint、测试全部通过
- 源码目录：`src/`，测试目录：`tests/`
