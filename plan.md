# GridForge 技术方案

## 1. 架构概览

### 1.1 分层架构

```
┌──────────────────────────────────────────────┐
│                  states/                      │  ← 状态层：菜单/准备/战斗/结束
│          (每个状态 = 一个游戏模式)              │
├──────────────────────────────────────────────┤
│      systems/              ui/               │  ← 逻辑层 + 表现层
│   (战斗/波次/科技)      (渲染器/控件/HUD)      │
├──────────────┬───────────────────────────────┤
│  entities/   │          engine/              │  ← 实体层 + 引擎层
│ (塔/敌人/弹) │  (主循环/状态机/事件总线)        │
├──────────────┴───────────────────────────────┤
│                core/                          │  ← 基础层
│         (网格/经济/存档/配置加载)              │
└──────────────────────────────────────────────┘
```

**依赖规则**：上层可依赖下层，同层可通过事件总线通信，下层绝不依赖上层。

### 1.2 技术栈

| 项 | 选择 | 说明 |
|----|------|------|
| 语言 | Python 3.10+ | dataclass + type hints |
| 框架 | Pygame 2.x | 窗口、渲染、事件 |
| 配置 | PyYAML | 塔、敌人、波次、Stage、数值 |
| 存档 | JSON | 序列化游戏状态 |
| 寻路 | 内置 A* | heapq 实现，无额外依赖 |

---

## 2. 框架设计

### 2.1 主循环 (engine/game.py)

**Game 类**持有所有顶层对象引用：窗口、时钟、事件总线、状态机、配置加载器、存档管理器。

初始化流程：
1. 加载全局配置 (`data/settings.yaml`)
2. 初始化 Pygame 窗口（标题、尺寸来自配置）
3. 初始化 EventBus
4. 初始化 StateMachine，注册所有游戏状态
5. 切换到初始状态（主菜单）

每帧循环（固定 60 FPS）：
1. 收集 Pygame 输入事件队列
2. 委托给当前状态的 `handle_input(event)` 处理每个事件
3. 委托给当前状态的 `update(dt)` 更新逻辑（dt 为秒）
4. 委托给当前状态的 `render(screen)` 绘制画面
5. 分发 EventBus 中积压的待处理事件
6. `clock.tick(60)` 控制帧率

### 2.2 状态机 (engine/state_machine.py)

**状态转换图：**

```
MenuState ──→ BuildState ──→ CombatState ──→ BuildState ──→ ... ──→ StageTransitionState
    ▲              │                │                                       │
    │              └── (esc) ───────┴──────── (esc) ────────────────────────┤
    │                                                                       │
    └────────────────────────── (返回主菜单) ───────────────────────────────┘
                                                                           │
                                                              ┌────────────┘
                                                              ▼
                                                       GameOverState
```

**StateMachine** 职责：
- 持有 `states: dict[name, GameState]` 映射
- `register(name, state)`：注册状态实例
- `transition_to(name, **kwargs)`：调用当前状态的 `on_exit()`，切换引用，调用新状态的 `on_enter(**kwargs)`
- `update(dt)` / `render(screen)`：委托给当前状态

**GameState 接口**（每个状态文件实现此接口）：

| 方法 | 签名 | 职责 |
|------|------|------|
| `on_enter` | `(**kwargs) -> None` | 状态进入时初始化，接收上一状态传递的参数 |
| `on_exit` | `() -> None` | 状态离开时清理（取消订阅等） |
| `handle_input` | `(event: pygame.Event) -> None` | 处理单个输入事件 |
| `update` | `(dt: float) -> None` | 每帧逻辑更新，dt 为秒 |
| `render` | `(screen: pygame.Surface) -> None` | 每帧渲染 |

**为什么用状态机**：准备阶段和战斗阶段的输入、更新、渲染逻辑差异很大。状态机比 `if phase == "build"` 的条件分支更干净。新增状态（暂停菜单、图鉴）只需新增一个 state 文件并注册。

### 2.3 事件总线 (engine/event_bus.py)

**EventBus** 是一个轻量发布/订阅系统，用于系统间解耦。

核心方法：
- `subscribe(event_type: str, handler: Callable)`：注册事件处理器
- `post(event_type: str, **kwargs)`：发布事件，所有订阅者按序调用

**事件清单：**

| 事件 | 携带数据 | 触发时机 | 订阅者 |
|------|---------|---------|--------|
| `ENEMY_KILLED` | enemy, gold_amount | 敌人死亡 | Economy（加金币）, UI（飘字） |
| `ENEMY_REACHED_EXIT` | enemy, damage | 敌人到达出口 | GameState（扣生命）, UI（闪烁） |
| `TOWER_PLACED` | tower, position | 塔放置成功 | Grid（更新障碍）, Pathfinding（重算） |
| `TOWER_SOLD` | tower, position | 塔出售 | Grid（移除障碍）, Economy（退款） |
| `TOWER_DESTROYED` | tower, position | 塔被敌人摧毁（堵死） | Grid（清空格子） |
| `WAVE_STARTED` | wave_num | 新波次开始 | UI（更新波次显示） |
| `WAVE_COMPLETED` | wave_num | 当前波敌人全灭 | StateMachine（切状态） |
| `STAGE_COMPLETED` | stage_num | 当前 Stage 全清 | StateMachine（切 Stage 或胜利） |
| `LIFE_LOST` | remaining_lives | 生命减少 | UI（闪烁提示） |
| `GAME_OVER` | won: bool | 游戏结束 | StateMachine（切结束画面） |

**为什么有事件总线**：经济系统不应该持有 UI 引用，战斗系统不应该知道科技面板的存在。事件总线让各系统只依赖事件结构，不互相依赖。原型阶段不是必须，但它是"可扩展"性价比最高的投资。

---

## 3. 模块划分

### 3.1 目录结构总览

```
gridforge/
├── main.py                       # 入口：创建 Game 实例，启动主循环
├── constants.py                  # 枚举、颜色常量、路径常量
│
├── engine/                       # 引擎层：与游戏逻辑无关的框架
│   ├── __init__.py
│   ├── game.py                   # Game 类，持有顶级对象
│   ├── state_machine.py          # 状态机 + GameState 基类
│   └── event_bus.py              # 事件发布/订阅
│
├── core/                         # 基础层：游戏的基础数据和服务
│   ├── __init__.py
│   ├── grid.py                   # 网格数据结构 + A* 寻路
│   ├── economy.py                # 金币管理
│   ├── config_loader.py          # YAML 配置的加载和验证
│   └── save_manager.py           # 序列化 / 反序列化游戏状态
│
├── entities/                     # 实体层：游戏中的"东西"
│   ├── __init__.py
│   ├── tower_base.py             # TowerBase 抽象类 + 注册表
│   ├── towers.py                 # 具体塔行为类
│   ├── enemy_base.py             # EnemyBase 抽象类 + 注册表
│   ├── enemies.py                # 具体敌人行为类
│   ├── projectile_base.py         # ProjectileBase 抽象类 + 注册表
│   ├── projectiles.py             # 具体弹道行为类
│   └── factory.py                # EntityFactory：从配置创建实体
│
├── systems/                      # 逻辑层：跨实体的游戏规则
│   ├── __init__.py
│   ├── combat.py                 # 寻敌、攻击判定、伤害结算
│   ├── wave_controller.py        # 波次生成、节奏控制
│   └── tech_tree.py              # 科技树逻辑（升级生效计算）
│
├── states/                       # 状态层：每个文件 = 一种游戏模式
│   ├── __init__.py
│   ├── menu_state.py             # 主菜单（新游戏 / 继续 / 退出）
│   ├── build_state.py            # 准备阶段（建塔、升级、科技）
│   ├── combat_state.py           # 战斗阶段（敌人推进、塔自动攻击）
│   ├── stage_transition_state.py # Stage 间过渡画面
│   └── game_over_state.py        # 结束画面（胜利/失败 + 数据统计）
│
├── ui/                           # 表现层：渲染和交互控件
│   ├── __init__.py
│   ├── renderer.py               # 游戏区渲染（网格、实体、弹道）
│   ├── widgets.py                # 可复用控件（Button, Panel, Label, Tooltip）
│   ├── hud.py                    # 顶部 HUD（波次、金币、生命）
│   ├── build_panel.py            # 右侧面板：建塔按钮、选中塔信息
│   └── tech_panel.py             # 科技树面板
│
├── data/                         # 配置数据（YAML 文件）
│   ├── settings.yaml             # 全局设置
│   ├── stages/                   # Stage 配置（每 Stage 一个 YAML）
│   ├── towers/                   # 每种塔一个 YAML
│   ├── enemies/                  # 每种敌人一个 YAML
│   └── tech_tree.yaml            # 科技树配置
│
└── saves/                        # 存档目录（运行时生成，可 gitignore）
```

### 3.2 模块职责详解

#### engine/game.py

**职责**：应用生命周期管理。

持有对象：`screen`（Pygame 窗口）、`clock`（帧率控制）、`event_bus`、`state_machine`、`config_loader`、`save_manager`。

主循环按序：处理输入 → 更新 → 渲染 → 分发事件。

---

#### core/grid.py

**职责**：网格状态管理和寻路。

**数据结构**：二维数组，每个格子为 `EMPTY` 或 `BLOCKED`。网格尺寸从 `settings.yaml` 读取，不硬编码。

**入口出口**：坐标由 Stage 配置决定（原型阶段默认入口 (0,4)，出口 (9,5)），位于对边偏置以增加基础路径长度。

**核心方法**：

| 方法 | 说明 |
|------|------|
| `find_path(start, end) -> list[tuple] \| None` | A* 寻路，返回网格坐标路径列表。无路可通返回 None |
| `place_tower(pos)` | 标记格子为 BLOCKED，触发寻路重算 |
| `remove_tower(pos)` | 标记格子为 EMPTY，触发寻路重算 |
| `is_path_available(start, end) -> bool` | 快速检查是否有通路（不返回完整路径） |
| `grid_distance(pos_a, pos_b) -> float` | 计算两网格坐标间距离（曼哈顿或欧几里得），用于寻敌范围判定 |
| `find_blocking_towers(start, end) -> list[tuple]` | 当路径断开时，返回哪些塔位阻断了通路（用于高亮警告） |

**寻路缓存**：塔位变化时才重算路径。路径不变时所有同路径敌人共享同一份路径列表，不每帧重算。

**堵死规则**：放置塔后若 A* 返回 None，记录堵死塔位列表，渲染时高亮警告，但允许放置。战斗阶段若路径被堵死，敌人直接穿越并摧毁阻挡塔——不引入塔的血量或攻击逻辑，堵死即摧毁。

---

#### core/config_loader.py

**职责**：加载和缓存 YAML 配置，返回类型安全的 dataclass 对象。

所有配置在首次访问时加载并缓存到内存，避免重复读磁盘。YAML 缺失必要字段时抛明确错误，附带文件名和缺失字段名。

**加载方法**：

| 方法 | 返回类型 | 配置来源 |
|------|---------|---------|
| `load_settings() -> GameSettings` | 全局设置 dataclass | `data/settings.yaml` |
| `load_tower_config(tower_id) -> TowerConfig` | 塔配置 dataclass | `data/towers/{tower_id}.yaml` |
| `load_enemy_config(enemy_id) -> EnemyConfig` | 敌人配置 dataclass | `data/enemies/{enemy_id}.yaml` |
| `load_stage_config(stage_id) -> StageConfig` | Stage 配置 dataclass | `data/stages/{stage_id}.yaml` |
| `load_tech_tree() -> list[TechNode]` | 科技节点列表 | `data/tech_tree.yaml` |
| `get_available_tower_ids() -> list[str]` | 扫描 towers/ 目录 | 文件系统 |

`TowerConfig`、`EnemyConfig`、`StageConfig`、`TechNode` 等均为 `@dataclass`，提供类型安全和 IDE 补全。

---

#### core/economy.py

**职责**：管理游戏内所有货币类型，支持后续扩展新币种。

**设计**：不硬编码单一金币字段，而是维护 `dict[str, int]`（货币id → 余额）。金币是初始的唯一币种（id="gold"），新增币种只需在配置中声明 id 和初始值，不修改核心代码。

**核心方法**：

| 方法 | 说明 |
|------|------|
| `add(currency_id, amount)` | 增加指定货币 |
| `spend(currency_id, amount) -> bool` | 消费，不足返回 False |
| `get(currency_id) -> int` | 查询余额 |
| `register_currency(currency_id, initial_amount)` | 注册新货币类型 |

**行为规则**：
- 初始币种由 settings.yaml 的 `currencies` 段定义（原型仅 `gold: 200`）
- 订阅 `ENEMY_KILLED` → 自动增加金币（金额来自 enemy.config.gold_reward）
- 不产生被动收入或利息
- 新增币种 = 在 settings 中添加 id 和初始值，后续各处通过 `currency_id` 引用

---

#### core/save_manager.py

**职责**：游戏状态序列化与反序列化。

**存档数据结构**（JSON 格式）：

| 字段 | 类型 | 说明 |
|------|------|------|
| `version` | str | 存档格式版本号 |
| `grid_state` | list[list[int]] | 每格状态 |
| `towers` | list[dict] | 塔的位置、类型id、等级 |
| `gold` | int | 当前金币 |
| `lives` | int | 剩余生命 |
| `current_stage` | int | 当前 Stage 编号 |
| `current_wave` | int | 当前 Wave 编号 |
| `tech_levels` | dict[str, int] | 科技id → 等级 |
| `phase` | str | `'build'` 或 `'combat'` |
| `active_enemies` | list[dict] | 仅在 combat 阶段，当前场上敌人的状态 |

**行为规则**：
- 准备阶段允许手动存档（菜单触发）
- 波次切换时自动 checkpoint（覆盖同一个自动存档槽）
- 加载时校验版本号，不匹配则拒绝加载并提示，不崩溃
- 读写用 try/except 包裹，文件损坏时告警而非崩溃

---

## 4. 实体系统设计（核心可扩展点）

### 4.1 设计原则

```
         ┌──────────┐      ┌──────────────┐
         │ YAML 配置  │ ──→ │ ConfigLoader  │ ──→ 配置 dataclass
         └──────────┘      └──────────────┘            │
                                                       ▼
         ┌──────────┐      ┌──────────────┐      ┌──────────┐
         │ 注册表     │      │ EntityFactory │ ──→ │ 实例化    │
         │ behavior → │ ──→ │              │      │ 对象      │
         │  class   │      │ create(config)│      └──────────┘
         └──────────┘      └──────────────┘
```

**流程**：
1. YAML 配置定义**数据**（数值、外观、行为类名）
2. `ConfigLoader` 解析为类型安全的 dataclass
3. `EntityFactory` 拿到 config，查注册表找到对应的**行为类**
4. 用 `行为类(config)` 实例化对象

**关键**：配置定义"是什么"，行为类定义"怎么做"。

### 4.2 塔系统

#### 配置数据结构

**TowerConfig** 包含字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `tower_id` | str | 唯一标识 |
| `name` | str | 显示名称 |
| `description` | str | 描述文本 |
| `base_cost` | int | 建造花费 |
| `sell_ratio` | float | 卖塔返还比例 |
| `max_hp` | int | 塔的血量（预留，后续敌袭塔使用） |
| `behavior_class` | str | 注册表 key，决定用哪个行为类 |
| `base_stats` | TowerLevelData | Lv1 属性 |
| `upgrades` | list[TowerUpgrade] | 升级列表，每项含 cost 和 stats |
| `visual` | TowerVisualConfig | 外观配置 |

**TowerLevelData** 包含字段：`damage`（伤害）、`attack_speed`（次/秒）、`range`（格子单位）、`splash_radius`（0=单体，>0=AOE半径格数）、`splash_damage_ratio`（溅射伤害比例，0.0~1.0，仅 splash_radius>0 时生效）、`projectile_behavior`（弹道行为类注册名，如 `"basic_projectile"`）、`projectile_speed`（像素/秒）、`targeting`（寻敌模式枚举）。

**TowerUpgrade** 包含字段：`cost`（升级花费）、`stats`（完整属性块，覆盖上一级的全部属性）。

**TowerVisualConfig** 包含字段：`shape`（几何形状枚举：triangle/square/circle/diamond/hexagon）、`color`（RGB）、`size`（相对格大小）、`outline_color`（RGB）、`outline_width`（像素）、`projectile`（ProjectileVisualConfig，定义弹道外观）。

**ProjectileVisualConfig** 包含字段：`shape`、`color`、`size`（像素半径）、`speed`。

#### 行为类接口 (TowerBase)

**状态字段**：`position`（网格坐标）、`level`（当前等级，1-based）、`hp`（当前血量）、`attack_cooldown`（剩余冷却秒数）。

**属性**：
- `level_data`：返回当前等级的 `TowerLevelData`。Lv1 返回 `base_stats`，Lv2+ 返回 `upgrades[level-2].stats`（完整覆盖，非增量叠加）。
- `max_level`：`1 + len(upgrades)`。
- `sell_value`：`(base_cost + 已投入升级费) * sell_ratio`。
- `upgrade_cost`：下一级升级费用，已满级返回 None。

**抽象方法**：

| 方法 | 输入 | 输出 | 行为 |
|------|------|------|------|
| `find_target` | enemies列表, grid对象 | EnemyBase 或 None | 按射程（网格距离）和 targeting 模式筛选目标 |
| `attack` | target | list[Projectile] | 产生弹道对象列表，空列表表示无弹道（如直接伤害）。返回列表为未来多重攻击预留 |

**通用方法**：
- `update(dt)`：冷却递减
- `can_attack() -> bool`：冷却归零时返回 True
- `reset_cooldown()`：设为 `1.0 / level_data.attack_speed`

**寻敌模式枚举 (TargetingMode)**：`FIRST`（路径最靠前者）、`LAST`（路径最靠后者）、`STRONGEST`（血量最高者）、`CLOSEST`（距离塔最近者）。

#### 注册表机制

全局字典 `TOWER_REGISTRY: dict[str, type[TowerBase]]`。

装饰器 `register_tower(name: str)` 将行为类注册到字典中。新增塔行为类时使用此装饰器声明其 behavior_class 名称。

#### 具体行为类

**BasicAttackTower**（对应 `behavior_class: basic_attack`）：
- `find_target`：用网格距离筛选射程内存活敌人，按 targeting 模式排序取最优
- `attack`：创建一个 Projectile，使用 `config.visual.projectile` 作为外观

**FrostTower**（继承 BasicAttackTower，`behavior_class: frost_effect`）：
- 覆写 `attack`：调用父类生成弹道后，在弹道上附加 `("slow", {factor: 0.5, duration: 2.0})` 效果

#### 实体工厂 (entities/factory.py)

`EntityFactory` 持有 `ConfigLoader` 引用。

| 方法 | 行为 |
|------|------|
| `create_tower(tower_id, level=1) -> TowerBase` | 加载配置 → 查 TOWER_REGISTRY → 实例化 |
| `create_enemy(enemy_id) -> EnemyBase` | 加载配置 → 查 ENEMY_REGISTRY → 实例化 |
| `create_projectile(behavior, config) -> ProjectileBase` | 查 PROJECTILE_REGISTRY → 用 ProjectileConfig 实例化 |

注册表中找不到 behavior_class 时抛出 ValueError。

#### 如何新增一种塔

**场景 A（纯数值差异）**：只需要一个 YAML 文件，`behavior_class` 引用已有行为类。0 行代码。

**场景 B（新行为）**：继承 TowerBase 编写新行为类 → 用 `@register_tower` 装饰器注册 → 编写 YAML 引用新 behavior_class。1 个新文件。

**场景 C（运行时扩展）**：注册表是普通 dict，运行时可动态注入。

#### YAML 配置示例

```yaml
# data/towers/cannon_tower.yaml
tower_id: cannon_tower
name: "炮塔"
description: "范围溅射伤害，攻速慢但威力大"
base_cost: 100
sell_ratio: 0.7
max_hp: 150
behavior_class: basic_attack

base_stats:
  damage: 30
  attack_speed: 0.5
  range: 2.0
  splash_radius: 1.0
  splash_damage_ratio: 0.5
  projectile_behavior: basic_projectile
  projectile_speed: 200
  targeting: first

upgrades:
  - cost: 50
    stats:
      damage: 45
      attack_speed: 0.5
      range: 2.0
      splash_radius: 1.0
      splash_damage_ratio: 0.5
      projectile_behavior: basic_projectile
      projectile_speed: 220
      targeting: first
  - cost: 100
    stats:
      damage: 65
      attack_speed: 0.6
      range: 2.5
      splash_radius: 1.5
      splash_damage_ratio: 0.6
      projectile_behavior: basic_projectile
      projectile_speed: 250
      targeting: first

visual:
  shape: square
  color: [220, 60, 60]
  size: 0.85
  outline_color: [255, 180, 180]
  outline_width: 2
  projectile:
    shape: circle
    color: [255, 120, 80]
    size: 6
    speed: 250
```

### 4.3 敌人系统

**完全对称于塔系统的设计**。

#### 配置数据结构

**EnemyConfig** 包含字段：`enemy_id`、`name`、`max_hp`、`speed`（格/秒）、`gold_reward`、`damage_to_base`（到达出口扣多少生命）、`size`（相对格大小，Boss 也是 1.0）、`armor`（预留，当前不生效，后续配合伤害类型系统使用）、`behavior_class`、`resistances`（效果抗性映射，如 `{slow: true}` 表示免疫减速）、`visual`（EnemyVisualConfig）。

**EnemyVisualConfig** 包含字段：`shape`（同 TowerVisualConfig 的几何形状枚举）、`color`（RGB）、`size`（相对格大小）、`outline_color`（RGB）、`outline_width`（像素）、`pulse_animation`（bool，是否启用呼吸式脉动动画，Boss 专用）。

#### 行为类接口 (EnemyBase)

**状态字段**：`hp`、`path`（网格坐标路径列表）、`path_index`（当前走到第几个节点）、`pixel_position`（浮点像素坐标）、`slow_factor`（减速因子，默认 1.0）、`slow_timer`（减速剩余秒数）、`active_effects`（活跃效果列表）。

**属性**：
- `path_progress -> int`：已走过的路径节点索引，值越大越靠近终点。用于 FIRST targeting。
- `grid_position -> tuple[int,int]`：当前网格坐标，取最近路径节点。
- `is_alive -> bool`：`hp > 0`。

**抽象方法**：
- `on_death() -> int`：返回掉落金币数（从 config.gold_reward 读取）。

**通用方法**：
- `take_damage(amount)`：扣除 HP。
- `apply_slow(factor, duration)`：设置减速因子和计时器。
- `update(dt)`：沿路径移动，处理减速计时和效果过期。

#### 注册表机制

全局字典 `ENEMY_REGISTRY: dict[str, type[EnemyBase]]`。

装饰器 `register_enemy(name: str)` 将行为类注册到字典中（与 `register_tower` 完全对称）。

#### 具体行为类

**BasicWalker**（对应 `behavior_class: basic_walker`）：
- `on_death`：返回 `self.config.gold_reward`
- `update`：沿路径移动，考虑 `slow_factor`。`pixel_position` 在两个路径节点间 lerp 插值。

#### YAML 配置示例

```yaml
# data/enemies/boss.yaml
enemy_id: boss
name: "Boss"
max_hp: 500
speed: 1.5
gold_reward: 100
damage_to_base: 10
size: 1.0
armor: 0
behavior_class: basic_walker
resistances:
  slow: true

visual:
  shape: diamond
  color: [180, 20, 20]
  size: 0.95
  outline_color: [255, 60, 60]
  outline_width: 4
  pulse_animation: true
```

### 4.4 Stage 与 Wave 配置

#### Stage 配置 (data/stages/{stage_id}.yaml)

每个 Stage 一个 YAML 文件，定义该关卡的完整信息：

```yaml
# data/stages/stage_1.yaml
stage_id: stage_1
name: "第一关"
grid:
  width: 10
  height: 10
  entry: [0, 4]
  exit: [9, 5]

available_towers: [arrow_tower, cannon_tower, frost_tower]

waves:
  - wave: 1
    enemies:
      - type: basic
        count: 8
        spawn_interval: 1.0
        start_delay: 0

  - wave: 2
    enemies:
      - type: basic
        count: 12
        spawn_interval: 0.9

  # ... 更多波次

  - wave: 10
    enemies:
      - type: basic
        count: 10
        spawn_interval: 0.5
      - type: boss
        count: 1
        spawn_interval: 0
        start_delay: 5.0
```

**StageConfig** dataclass 包含字段：`stage_id`、`name`、`grid`（GridConfig：width/height/entry/exit）、`available_towers`（本关可选塔种列表）、`waves`（WaveConfig 列表）。

**WaveConfig** 包含字段：`wave`（编号）、`enemies`（EnemySpawnGroup 列表）。

**EnemySpawnGroup** 包含字段：`type`（敌人id）、`count`、`spawn_interval`（生成间隔秒数）、`start_delay`（该组延迟秒数）。

#### 多 Stage 的 Game flow

```
Stage 1 加载 → [Build → Wave 1 → Build → ... → Wave N → Stage Complete]
  → Stage 2 加载 → [Build → Wave 1 → ...] → ... → Final Stage Complete → Victory
```

Stage 间切换时：
1. 网格重置为新 Stage 的配置
2. 塔全部清除（或可配置是否保留）
3. 金币、生命、科技等级跨 Stage 保留
4. 显示过渡画面 `StageTransitionState`

原型的 `settings.yaml` 中配置 Stage 列表：

```yaml
stages:
  - stage_1    # 原型只有 1 个 Stage
```

### 4.5 科技树配置 (data/tech_tree.yaml)

```yaml
techs:
  - tech_id: engineering
    name: "工程学"
    description: "所有防御塔伤害提升"
    max_level: 5
    levels:
      - cost: 100
        effect:
          type: tower_damage_multiplier
          value: 1.10
      - cost: 150
        effect:
          type: tower_damage_multiplier
          value: 1.20
      # ... 至此 Lv5

  - tech_id: marksmanship
    name: "射术"
    description: "所有防御塔攻击速度提升"
    max_level: 5
    levels:
      - cost: 100
        effect:
          type: tower_attack_speed_multiplier
          value: 1.10
      # ...

  - tech_id: farsight
    name: "远望"
    description: "所有防御塔射程提升"
    max_level: 3
    levels:
      - cost: 150
        effect:
          type: tower_range_bonus
          value: 0.5
      # ...

  - tech_id: thrift
    name: "理财"
    description: "初始金币增加"
    max_level: 3
    levels:
      - cost: 100
        effect:
          type: starting_gold_bonus
          value: 50
      # ...
```

**TechNode** dataclass 包含字段：`tech_id`、`name`、`description`、`max_level`、`levels`（TechLevel 列表，每项含 `cost` 和 `effect`（EffectConfig：type + value））。

#### 科技效果系统

`tech_tree.py` 维护一个 effect 处理器注册表：`EFFECT_HANDLERS: dict[str, Callable]`。

装饰器 `register_effect(effect_type: str)` 注册处理函数。每种 effect type 对应一个函数，接收 `(tower_or_economy, value)` 并修改对应属性。

预定义 effect type：
- `tower_damage_multiplier`：乘到塔的伤害值上
- `tower_attack_speed_multiplier`：乘到塔的攻速上
- `tower_range_bonus`：加到塔的射程上
- `starting_gold_bonus`：加到初始金币上

新增科技效果 = 在 YAML 添加条目 + 注册一个新的 handler 函数。

### 4.6 全局设置 (data/settings.yaml)

```yaml
window:
  design_width: 1024
  design_height: 768
  title: "GridForge"
  resizable: true

gameplay:
  starting_lives: 20
  default_fps: 60

currencies:
  gold:
    initial: 200
  # 后续新增币种示例：
  # gems:
  #   initial: 0

layout:
  panel_width: 240
  hud_height: 40

stages:
  - stage_1
```

> `sell_ratio` 由每个塔的 YAML 配置独立定义（`TowerConfig.sell_ratio`），不在全局设置中重复。

### 4.7 弹道系统

弹道采用与塔、敌人完全对称的抽象设计。TowerLevelData 通过 `projectile_behavior` 字段指定弹道行为类名。

#### 配置数据结构

**ProjectileConfig** 包含字段（由工厂从 TowerLevelData + TowerVisualConfig.projectile 组装）：`speed`、`damage`、`splash_radius`、`splash_damage_ratio`、`visual`（ProjectileVisualConfig）、`on_hit_effects`（从塔行为类注入的附加效果列表）。

#### 行为类接口 (ProjectileBase)

**状态字段**：`start_pos`（像素坐标）、`target`（敌人引用）、`config`（ProjectileConfig）、`_current_pos`（当前像素坐标）。

**通用方法**：
- `update(dt) -> bool`：每帧更新，返回 True 表示已命中。默认实现：向 target.pixel_position 移动（追踪目标，非预判），距离 < 命中阈值时返回 True。
- `on_hit(enemies: list[EnemyBase])`：对 target 造成伤害，若 splash_radius > 0 遍历 enemies 溅射伤害（伤害 = damage × splash_damage_ratio）。遍历 on_hit_effects 施加效果。
- `on_launch()`：发射时的初始化钩子（预留，如发射音效、初始特效）。

#### 注册表机制

全局字典 `PROJECTILE_REGISTRY: dict[str, type[ProjectileBase]]`。

装饰器 `register_projectile(name: str)` 将弹道行为类注册到字典中。

#### 具体行为类 (entities/projectiles.py)

**BasicProjectile**（对应 `behavior_class: basic_projectile`）：
- 标准追踪弹道，`update` 向目标移动，`on_hit` 造成伤害和溅射。原型阶段唯一弹道类型。

**后续扩展方向**：
- `laser_projectile`：`update` 始终返回 True（瞬间命中），不产生飞行过程
- `bouncing_projectile`：命中后寻找附近另一敌人继续弹射（在 `on_hit` 中创建新 Projectile）
- `aoe_ground_projectile`：到达目标位置后爆炸，对范围内所有敌人造成伤害，不追踪单个目标

#### 新增弹道类型

新增弹道 = 继承 ProjectileBase + `@register_projectile` 注册 → 在塔的 YAML 中设置 `projectile_behavior: 新类型`。

---

## 5. 可扩展性设计

### 5.1 扩展点清单

| 扩展需求 | 实现方式 | 改动范围 |
|---------|---------|---------|
| 新增塔种（同行为） | 新增 YAML 文件 | 0 行代码 |
| 新增塔种（新行为） | 新行为类 + 注册 + YAML | 1 个文件 |
| 新增敌人种（同行为） | 新增 YAML 文件 | 0 行代码 |
| 新增敌人种（新行为） | 新行为类 + 注册 + YAML | 1 个文件 |
| 新增弹道类型 | 新行为类 + 注册 + 塔 YAML 引用 | 1 个文件 |
| 新增货币类型 | settings.yaml 中声明 + 各处通过 currency_id 引用 | YAML + 引用点 |
| 新增科技节点 | YAML 条目 + handler 注册 | YAML + 5 行代码 |
| 新增 Wave | Stage YAML 中追加条目 | 0 行代码 |
| 新增 Stage | 新增 stage YAML + settings 中追加 | 1 YAML + 1 行 |
| 调整数值/平衡 | 改 YAML，重启游戏 | 0 行代码 |
| 新增游戏状态 | 新增 state 文件 + register | 1 文件 + 1 行 |
| 地图尺寸变化 | 改 Stage 或 settings YAML | 0 行代码 |
| 新增伤害类型 | 枚举加值 + YAML 中引用 | 枚举 1 行 + YAML |
| UI 换肤 | 颜色主题 YAML，renderer 读取 | 1 YAML + 改造 renderer |
| 音效系统 | 新增 audio/ 模块，事件驱动 | 新增模块，不侵入旧代码 |
| Mod 支持 | 额外 data 目录，config_loader 合并加载 | config_loader 加 1 参数 |

### 5.2 不提前实现但预留接口的部分

以下在原型阶段不做，但接口已预留：

- **伤害类型系统**：damage 字段在配置中可扩展为 `{physical: N, energy: N}` 字典
- **多重攻击/多弹道**：`attack()` 返回 `list[Projectile]`，单体塔返回单元素列表即可
- **新弹道类型**：ProjectileBase + PROJECTILE_REGISTRY + 塔 YAML 中 `projectile_behavior` 字段，与塔/敌人完全对称
- **新货币类型**：Economy 基于 `dict[currency_id, amount]`，新增货币只需配置声明
- **敌人 Buff 系统**：`active_effects` 列表在 `update()` 中每帧处理
- **塔的主动技能**：TowerBase 预留 `use_ability()` 方法
- **成就/统计系统**：事件总线已有全部事件，接入统计模块即可
- **多语言**：YAML 中 name/description 字段，UI 读取时通过 locale key 查表
- **Stage 间塔的传承**：Stage 切换时塔是否清除通过配置控制

### 5.3 关于过度设计的边界

有意识地 **不做**：
- 不引入 ECS——塔、敌人、弹道种类不超过 30 种，OOP 继承足够
- 不做插件热加载——原型阶段重启游戏成本极低
- 不做网络同步层——纯单机游戏
- 不做通用动画系统——极简几何风格，动画用 lerp + 着色器效果足够

---

## 6. 需要注意的问题

### 6.1 寻路与堵死规则

- **不要每帧给每个敌人重新寻路**。塔位变化时算一次，所有同路径敌人共享。A* 在 10×10 网格上 <1ms，但仍应缓存。
- 堵死（A* 返回 None）：敌人直接穿过阻挡塔，塔被摧毁。不引入塔的血量或战斗系统——堵死即摧毁。
- 准备阶段放置塔导致堵死时：高亮被堵塔作为警告，不阻止放置。

### 6.2 坐标系统

- **网格坐标**：`(col, row)`，整数，用于寻路、塔位和寻敌范围判定
- **像素坐标**：`(x, y)`，浮点数，用于渲染和弹道追踪
- 敌人沿路径移动时，在网格节点间用 lerp 插值得到像素坐标
- 弹道追踪目标时，使用目标的实时像素坐标（每帧变化），而非网格坐标

### 6.3 浮点运动与渲染

Pygame 不支持亚像素渲染。逻辑位置用 float 计算，渲染时转为 int。所有移动计算必须使用 `dt`（秒），确保帧率无关。

### 6.4 分辨率与缩放

固定设计分辨率 1024×768，窗口可缩放：
- 内部所有逻辑在 1024×768 坐标系下计算
- 渲染时用 `pygame.transform.scale(screen_buffer, actual_window_size)`
- 鼠标事件坐标需反向映射：`mouse_x * (design_width / actual_width)`

### 6.5 网格与 UI 区的布局

1024×768 的布局分配由 `settings.yaml` 中 `layout` 段控制：
- 顶部 HUD：`1024 × hud_height`，横跨整个窗口顶部
- 游戏网格区：`(1024 - panel_width) × (768 - hud_height)`，位于 HUD 下方左侧
- 右侧面板区：`panel_width × (768 - hud_height)`，位于 HUD 下方右侧
- 格子大小 = `min(grid_area_width, grid_area_height) / max(grid_width, grid_height)` - padding

### 6.6 存档的健壮性

- 存档时写入版本号
- 加载时校验版本号，不匹配则拒绝加载并提示，不崩溃
- try/except 包裹读写操作，文件损坏时告警，不崩溃
- 仅准备阶段允许手动存档，波次间自动 checkpoint

### 6.7 帧率无关逻辑

所有基于时间的计算必须使用 `dt`（秒），不允许假设固定帧率。涉及 dt 的计算包括：敌人移动、弹道飞行、攻击冷却、减速计时、动画进度。

---

## 7. 数据流示例

### 一次攻击的完整流程

```
CombatState.update(dt)
  │
  ├─→ 遍历所有塔，Tower.update(dt)  // 冷却递减
  │
  ├─→ 每个塔检查 can_attack()
  │     └─ True → Tower.find_target(enemies, grid)
  │           └─ 用 grid_distance 筛选射程内存活敌人
  │           └─ 按 targeting 模式排序取最优
  │           └─ 找到目标 → Tower.attack(target)
  │                 └─ 返回 list[ProjectileBase]，加入全局弹道列表
  │                 └─ Tower.reset_cooldown()
  │                 └─ 弹道类型由 TowerLevelData.projectile_behavior 决定，EntityFactory 创建
  │
  ├─→ 遍历所有弹道，ProjectileBase.update(dt)
  │     └─ 向 target.pixel_position 移动（BasicProjectile 实现）
  │     └─ 距离 < 阈值 → ProjectileBase.on_hit(enemies)
  │           ├─ target.take_damage(damage)
  │           ├─ splash_radius > 0 → 遍历 enemies 溅射伤害
  │           ├─ 遍历 on_hit_effects → target.apply_slow(...) 等
  │           └─ target.is_alive == False → target.on_death()
  │                 └─ 返回金币 → EventBus.post(ENEMY_KILLED, gold=...)
  │                       ├─ Economy.add("gold", gold)
  │                       └─ UI 飘字
  │
  ├─→ 检查 Wave 完成条件（enemies 全灭 且 spawn 队列空）
  │     └─ EventBus.post(WAVE_COMPLETED, wave_num=...)
  │           └─ StateMachine: 最后一个 Wave → STAGE_COMPLETED
  │           └─ StateMachine: 非最后 Wave → 切 BuildState
  │
  └─→ Renderer.render(screen)
        ├─ 绘制网格（含堵死塔高亮）
        ├─ 绘制塔（含升级标识和选中高亮）
        ├─ 绘制敌人（含血条、减速标识、Boss 脉动动画）
        └─ 绘制弹道
```
