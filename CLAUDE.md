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
- 测试框架：pytest
- 配置格式：YAML，存档格式：JSON

## 架构要点

- 分层架构：engine → core → entities → systems → ui → states
- 塔/敌人/弹道均采用 抽象基类 + 注册表 + YAML 配置 的可扩展设计
- 事件总线解耦跨系统通信
- 状态机管理游戏模式切换

## 开发流程

- TDD：奇数任务写测试，偶数任务写实现
- 每个任务只修改一个文件
- 依赖顺序见 tasks.md 中的依赖关系图
- 实现完成后运行 `pytest` 确保对应测试通过
