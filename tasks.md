# GridForge 实现任务清单

## 规则

- 奇数任务 = 测试文件（或占位符），偶数任务 = 实现文件
- 每个任务只编辑或创建一个文件
- 测试框架：pytest
- 不需要测试的任务用 **（占位）** 标记，保留编号
- 依赖顺序：同层模块无依赖可并行，跨层必须按序

---

## Phase 1: 骨架

### T1（占位）
脚手架不需要测试。

### T2 — 创建项目目录和 `__init__.py`

创建所有目录（`engine/`, `core/`, `entities/`, `systems/`, `states/`, `ui/`, `data/towers/`, `data/enemies/`, `data/stages/`, `saves/`, `tests/`）及对应的 `__init__.py`（空文件）。

### T3（占位）
conftest.py 是测试基础设施，不需要单独的测试。

### T4 — 创建 `tests/conftest.py`

共享 pytest fixtures：tmp_path 下的模拟 YAML 配置、mock EventBus、空白 Grid 实例、示例 TowerConfig/EnemyConfig 等。

---

## Phase 2: 常量与引擎

### T5 — 测试 `constants.py`
**文件**: `tests/test_constants.py`

- `TargetingMode` 枚举值不重复
- 格子状态 `EMPTY` / `BLOCKED` 为不同整数
- 所有事件类型字符串常量已定义

### T6 — 实现 `constants.py`

定义 `TargetingMode` 枚举、格子状态常量、事件类型字符串常量。

### T7 — 测试 `engine/event_bus.py`
**文件**: `tests/test_event_bus.py`

- 订阅→发布：handler 收到正确事件类型和 kwargs
- 多订阅者按序全部收到
- 未订阅事件发布不报错
- unsubscribe 后不再收到
- 同一 handler 重复订阅不触发两次

### T8 — 实现 `engine/event_bus.py`

`EventBus`：`subscribe` / `unsubscribe` / `post`，内部 `dict[str, list[Callable]]`。

### T9 — 测试 `engine/state_machine.py`
**文件**: `tests/test_state_machine.py`

- 注册→切换→`on_exit` 和 `on_enter` 按序调用，携带 kwargs
- `update(dt)` / `render(screen)` 委托给当前状态
- 切换未注册状态抛 KeyError
- 当前状态 None 时 update/render 不崩溃

### T10 — 实现 `engine/state_machine.py`

`StateMachine` + `GameState` 抽象基类（`on_enter`、`on_exit`、`handle_input`、`update`、`render`）。

---

## Phase 3: 核心服务

### T11 — 测试 `core/grid.py`
**文件**: `tests/test_grid.py`

- 从 width/height/entry/exit 参数创建，尺寸和出入口正确
- `place_tower` 标记 BLOCKED，重复放置抛错
- `remove_tower` 恢复 EMPTY
- `find_path`：空网格最短、有障碍绕行、堵死返回 None
- `is_path_available`、`grid_distance`、`find_blocking_towers` 正确
- 路径缓存：塔位不变不重算，变化后失效

### T12 — 实现 `core/grid.py`

A* 寻路（heapq）、格子状态管理、路径缓存。尺寸和出入口由构造参数传入。

### T13 — 测试 `core/config_loader.py`
**文件**: `tests/test_config_loader.py`

- 从 tmp_path 下的临时 YAML 正确加载 GameSettings / TowerConfig / EnemyConfig / StageConfig / TechNode 列表
- 所有 dataclass 嵌套字段正确解析（visual、upgrades、resistances、waves、projectile_behavior、currencies 等）
- 缓存：同一文件只读一次磁盘
- 缺失必要字段抛错含文件名和字段名
- 文件不存在抛 FileNotFoundError

### T14 — 实现 `core/config_loader.py`

`ConfigLoader` + 全部配置 dataclass：`GameSettings`、`CurrencyConfig`、`TowerConfig`、`TowerLevelData`、`TowerUpgrade`、`TowerVisualConfig`、`ProjectileVisualConfig`、`EnemyConfig`、`EnemyVisualConfig`、`StageConfig`、`GridConfig`、`WaveConfig`、`EnemySpawnGroup`、`TechNode`、`TechLevel`、`EffectConfig`。

### T15 — 测试 `core/economy.py`
**文件**: `tests/test_economy.py`

- `register_currency(id, initial)` 注册新币种
- `add(currency_id, amount)` / `spend(currency_id, amount)` / `get(currency_id)` 正确
- `spend` 余额不足返回 False
- 订阅 `ENEMY_KILLED` 后自动调用 `add("gold", gold_amount)`
- 多币种共存不互相干扰

### T16 — 实现 `core/economy.py`

`Economy`：内部 `dict[str, int]`（货币id → 余额），`register_currency`、`add`、`spend`、`get`。构造时从 settings 的 `currencies` 段初始化各币种，订阅 EventBus 的 `ENEMY_KILLED`。

### T17 — 测试 `core/save_manager.py`
**文件**: `tests/test_save_manager.py`

- save/load 往返一致，不存在的存档返回 None
- list_saves 返回已有存档槽
- 版本不匹配抛错，损坏 JSON 不崩溃
- 存档中 currencies 字段正确序列化/反序列化

### T18 — 实现 `core/save_manager.py`

`SaveManager` + `GameSnapshot` dataclass（gold 字段替换为 `currencies: dict[str, int]`）。JSON 读写 `saves/` 目录，try/except 保护，版本号校验。

---

## Phase 4: 实体层

### T19 — 测试 `entities/tower_base.py`
**文件**: `tests/test_tower_base.py`

- TowerConfig/TowerLevelData/TowerUpgrade/TowerVisualConfig dataclass 正确构造
- TowerLevelData 含 `projectile_behavior` 字段
- `register_tower` 装饰器注册到 TOWER_REGISTRY
- `level_data`：Lv1 返回 base_stats，LvN 返回 upgrades[N-2].stats（完整覆盖）
- `max_level`、`sell_value`、`upgrade_cost` 计算正确
- `can_attack`、`reset_cooldown`、`update(dt)` 冷却逻辑正确

### T20 — 实现 `entities/tower_base.py`

`TowerBase` 抽象类、`TOWER_REGISTRY`、`register_tower` 装饰器、全部塔相关 dataclass。

### T21 — 测试 `entities/enemy_base.py`
**文件**: `tests/test_enemy_base.py`

- EnemyConfig/EnemyVisualConfig dataclass 正确构造（含 resistances）
- `register_enemy` 装饰器注册到 ENEMY_REGISTRY
- `path_progress` 返回 path_index，`grid_position` 返回当前节点
- `is_alive`、`take_damage`、`apply_slow`、`update(dt)` 逻辑正确

### T22 — 实现 `entities/enemy_base.py`

`EnemyBase` 抽象类、`ENEMY_REGISTRY`、`register_enemy` 装饰器、全部敌人相关 dataclass。

### T23 — 测试 `entities/projectile_base.py`
**文件**: `tests/test_projectile_base.py`

- ProjectileConfig dataclass 正确构造
- `register_projectile` 装饰器注册到 PROJECTILE_REGISTRY
- ProjectileBase 子类实例化后 config 正确传入
- `_current_pos` 初始化为 `start_pos`
- `on_launch` 钩子可被子类覆写

### T24 — 实现 `entities/projectile_base.py`

`ProjectileBase` 抽象类、`PROJECTILE_REGISTRY`、`register_projectile` 装饰器、`ProjectileConfig` dataclass。基类定义 `update(dt) -> bool`、`on_hit(enemies)`、`on_launch()` 三个方法签名，默认 `update` 实现追踪移动。

### T25 — 测试 `entities/projectiles.py`
**文件**: `tests/test_projectiles.py`

- `BasicProjectile` 已注册在 `PROJECTILE_REGISTRY["basic_projectile"]`
- `update(dt)` 向 target 移动，距离递减，命中阈值内返回 True
- `on_hit`：对 target 造成 damage、splash_radius>0 时溅射伤害（= damage × splash_damage_ratio）、遍历 on_hit_effects 施加效果

### T26 — 实现 `entities/projectiles.py`

`BasicProjectile`，用 `@register_projectile` 注册。继承 ProjectileBase，实现追踪弹道逻辑。

### T27 — 测试 `entities/towers.py`
**文件**: `tests/test_towers.py`

- `BasicAttackTower` 已注册、find_target 四种模式正确、attack 返回 ProjectileBase 列表（由 projectile_behavior 配置决定类型）
- `FrostTower` 已注册、attack 返回的 ProjectileBase 携带 slow 效果

### T28 — 实现 `entities/towers.py`

`BasicAttackTower` + `FrostTower`，均用 `@register_tower` 注册。attack 方法通过 EntityFactory 创建弹道（根据 projectile_behavior 查 PROJECTILE_REGISTRY）。

### T29 — 测试 `entities/enemies.py`
**文件**: `tests/test_enemies.py`

- `BasicWalker` 已注册
- `on_death` 返回 gold_reward
- `update(dt)` 沿路径移动、path_index 递增、slow_factor 影响速度
- 到达最后节点发布 `ENEMY_REACHED_EXIT`

### T30 — 实现 `entities/enemies.py`

`BasicWalker`，用 `@register_enemy` 注册。

### T31 — 测试 `entities/factory.py`
**文件**: `tests/test_factory.py`

- 用临时 YAML 配置测试 `create_tower` / `create_enemy`，返回正确类型和配置
- `create_projectile(behavior, config)` 返回正确 ProjectileBase 子类实例
- 不存在的 behavior_class 抛 ValueError

### T32 — 实现 `entities/factory.py`

`EntityFactory`：持有 ConfigLoader，`create_tower` / `create_enemy` / `create_projectile`。三个创建方法分别查 TOWER_REGISTRY / ENEMY_REGISTRY / PROJECTILE_REGISTRY。

---

## Phase 5: YAML 配置文件

以下为数据文件，不需要测试。每个偶数任务前用奇数占位任务保持交替。

### T33（占位）
### T34 — 创建 `data/settings.yaml`

全局设置：窗口、gameplay（lives、FPS）、currencies（`gold: {initial: 200}`）、layout、stages 列表。

### T35（占位）
### T36 — 创建 `data/towers/arrow_tower.yaml`

含 base_stats（含 projectile_behavior: basic_projectile）、upgrades、visual、projectile 外观。

### T37（占位）
### T38 — 创建 `data/towers/cannon_tower.yaml`
### T39（占位）
### T40 — 创建 `data/towers/frost_tower.yaml`
### T41（占位）
### T42 — 创建 `data/enemies/basic.yaml`
### T43（占位）
### T44 — 创建 `data/enemies/fast.yaml`
### T45（占位）
### T46 — 创建 `data/enemies/tank.yaml`
### T47（占位）
### T48 — 创建 `data/enemies/boss.yaml`
### T49（占位）
### T50 — 创建 `data/tech_tree.yaml`
### T51（占位）
### T52 — 创建 `data/stages/stage_1.yaml`

---

## Phase 6: 系统层

### T53 — 测试 `systems/combat.py`
**文件**: `tests/test_combat.py`

- 遍历塔调用 find_target 和 attack，冷却中跳过
- attack 返回的 ProjectileBase 通过工厂创建（类型由 TowerLevelData.projectile_behavior 决定）
- 弹道命中结算伤害和溅射，敌人死亡发布 ENEMY_KILLED
- 减速等效果正确应用

### T54 — 实现 `systems/combat.py`

战斗系统：塔攻击循环（冷却→寻敌→攻击→弹道→命中），通过 EventBus 发布击杀。

### T55 — 测试 `systems/wave_controller.py`
**文件**: `tests/test_wave_controller.py`

- 加载 StageConfig，按 spawn_interval 和 start_delay 生成敌人
- `is_wave_complete` / `is_stage_complete` 判定正确
- 切换 Wave 后生成队列重置

### T56 — 实现 `systems/wave_controller.py`

`WaveController`：持有 StageConfig、EntityFactory，管理 Wave 索引、生成队列、计时器。

### T57 — 测试 `systems/tech_tree.py`
**文件**: `tests/test_tech_tree.py`

- 加载临时 YAML 返回 TechNode 列表
- `register_effect` 注册 handler，四种 effect 计算结果正确
- `starting_gold_bonus` 改为通过 Economy 的 currency API 生效
- 满级后 can_upgrade 返回 False

### T58 — 实现 `systems/tech_tree.py`

`TechTree`：加载配置、管理等级、升级/查询。`EFFECT_HANDLERS` + `register_effect`。

---

## Phase 7: UI 层

### T59 — 测试 `ui/widgets.py`
**文件**: `tests/test_widgets.py`

- Button：点击检测、hover 切换、回调触发
- Panel：子 widget 添加和布局
- Label：文本渲染位置
- Tooltip：悬停显示/移开隐藏

### T60 — 实现 `ui/widgets.py`

`Button`、`Panel`、`Label`、`Tooltip`。测试用 mock Surface。

### T61 — 测试 `ui/hud.py`
**文件**: `tests/test_hud.py`

- 显示 Stage/Wave/各项货币余额/生命
- 订阅 WAVE_STARTED 后 Wave 更新，LIFE_LOST 后生命更新
- 科技按钮入口可点击

### T62 — 实现 `ui/hud.py`

顶部 HUD 栏：订阅 EventBus 更新数据显示，科技按钮入口。货币显示从 Economy.get() 读取。

### T63 — 测试 `ui/build_panel.py`
**文件**: `tests/test_build_panel.py`

- 塔种按钮显示和选中切换
- 选中塔后显示详情（名称/等级/属性）
- 升级按钮满级灰显，出售按钮显示金额
- 开始波次按钮，战斗阶段灰显建造/升级

### T64 — 实现 `ui/build_panel.py`

右侧建造面板：塔选择、塔信息、升级/出售/开始波次。

### T65 — 测试 `ui/tech_panel.py`
**文件**: `tests/test_tech_panel.py`

- 四条科技线显示（名称/等级/效果）
- 升级按钮正确花费，满级灰显
- 货币不足拒绝升级

### T66 — 实现 `ui/tech_panel.py`

科技面板：读取 TechTree 数据，显示升级按钮，调用升级接口。

### T67 — 测试 `ui/renderer.py`
**文件**: `tests/test_renderer.py`

- draw_grid：格子线数量、入口/出口标记正确
- draw_tower：按 TowerVisualConfig 形状/颜色绘制，升级后绘制星级标识
- draw_enemy：按 EnemyVisualConfig 绘制，血条长度与 HP 比例一致，Boss 脉动动画
- draw_projectile：按 ProjectileVisualConfig 绘制

### T68 — 实现 `ui/renderer.py`

游戏区渲染器：网格/塔/敌人(含血条/减速/Boss脉动)/弹道/堵死高亮。

---

## Phase 8: 游戏状态

### T69 — 测试 `states/menu_state.py`
**文件**: `tests/test_menu_state.py`

- 标题及按钮显示，无可读存档时继续灰显
- 新游戏/继续/退出按钮触发正确的 transition_to

### T70 — 实现 `states/menu_state.py`

主菜单：按钮布局、存档检测、状态切换。

### T71 — 测试 `states/build_state.py`
**文件**: `tests/test_build_state.py`

- 网格点击空地选塔/放塔，金币扣除
- 点击已有塔显示信息，升级/出售逻辑正确
- 开始波次 → transition_to("combat_state")
- 货币不足拒绝操作，堵死时高亮警告

### T72 — 实现 `states/build_state.py`

准备阶段：建塔、卖塔、升级、开科技面板、开始波次、路径预览。

### T73 — 测试 `states/combat_state.py`
**文件**: `tests/test_combat_state.py`

- on_enter 初始化 WaveController 和 CombatSystem
- update 驱动战斗和波次
- Wave 完成→checkpoint→build_state，生命归零→game_over(won=False)
- 所有 Wave 完成→stage_transition_state

### T74 — 实现 `states/combat_state.py`

战斗阶段：驱动 WaveController + CombatSystem，检测 Wave/Stage 完成和失败条件。

### T75 — 测试 `states/stage_transition_state.py`
**文件**: `tests/test_stage_transition_state.py`

- 显示完成信息和下一 Stage 名称
- 任意键/超时后 → 下一 Stage build_state 或 game_over(won=True)

### T76 — 实现 `states/stage_transition_state.py`

Stage 过渡：显示信息，加载下一 Stage，切换状态。

### T77 — 测试 `states/game_over_state.py`
**文件**: `tests/test_game_over_state.py`

- 胜利/失败画面正确显示，含统计数据
- 返回主菜单/再来一局按钮触发正确 transition

### T78 — 实现 `states/game_over_state.py`

结束画面：胜利/失败展示、统计、返回菜单、再来一局。

---

## Phase 9: 集成

### T79 — 测试 `engine/game.py`
**文件**: `tests/test_game.py`

- 初始化后窗口创建、所有状态已注册
- QUIT 事件正常退出
- 主循环不崩溃，FPS 约 60

### T80 — 实现 `engine/game.py`

`Game` 类：持有 screen/clock/event_bus/state_machine/config_loader/save_manager。初始化流程 + 主循环。

### T81 — 测试 `main.py`
**文件**: `tests/test_main.py`

- 模块导入不抛异常
- `main()` 函数创建 Game 实例

### T82 — 实现 `main.py`

入口：`if __name__ == "__main__":` 创建 Game，启动主循环，异常捕获。

### T83（占位）
端到端验证不写文件。

### T84 — 端到端验证

运行完整游戏流程：启动→菜单→新游戏→建塔→战斗→波次循环→Boss→胜利。所有系统协同无崩溃。

---

## 变更记录

| 版本 | 变更内容 |
|------|---------|
| 2026-05-20 | 初版（82 任务） |
| 2026-05-20 | 跟进 plan.md：Economy 多货币化、Projectile 拆分为 base+concrete、Factory 新增 create_projectile、settings 新增 currencies、存档 gold→currencies。总任务 82→84 |

## 任务统计

| Phase | 任务 | 测试任务 | 实现任务 | 文件数 |
|-------|------|---------|---------|--------|
| 1: 骨架 | T1-T4 | 2 占位 | T2, T4 | 目录+conftest |
| 2: 常量引擎 | T5-T10 | T5, T7, T9 | T6, T8, T10 | 3 .py |
| 3: 核心 | T11-T18 | T11, T13, T15, T17 | T12, T14, T16, T18 | 4 .py |
| 4: 实体 | T19-T32 | T19, T21, T23, T25, T27, T29, T31 | T20, T22, T24, T26, T28, T30, T32 | 7 .py |
| 5: YAML | T33-T52 | 10 占位 | T34-T52(偶数) | 10 .yaml |
| 6: 系统 | T53-T58 | T53, T55, T57 | T54, T56, T58 | 3 .py |
| 7: UI | T59-T68 | T59, T61, T63, T65, T67 | T60, T62, T64, T66, T68 | 5 .py |
| 8: 状态 | T69-T78 | T69, T71, T73, T75, T77 | T70, T72, T74, T76, T78 | 5 .py |
| 9: 集成 | T79-T84 | T79, T81, T83 占位 | T80, T82, T84(E2E) | 2 .py |
| **合计** | **84** | **42**(30 测试+12 占位) | **42**(30 实现+E2E) | **39 源码+30 测试** |

> 30 个 .py 模块（+1 projectile_base, +1 projectiles, 原 projectile 拆分）  
> 12 个占位任务不变  
> gold 字段全局替换为 currencies dict
