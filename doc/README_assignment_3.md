# Assignment 3：JSON、随机对战与难度分析

对应代码：[`assignment_3.py`](../assignment_3.py)

## 1. 作业要求

Assignment 3 把前两次作业中的手写游戏数据改为从文件读取，并用大量自动对战分析不同
Wild Pokémon 的难度。主要任务是：

1. 从 JSON 文件加载 Pokémon、Move 和 Type effectiveness；
2. 把 Type effectiveness 加入伤害计算；
3. 实现全自动的 Random Battle Mode；
4. 保存对战统计，并绘制至少两类结果图；
5. 提交本作业使用的依赖文件。

正式要求见 [`PyProDSE_6.pdf`](../Slides/PyProDSE_6.pdf) 第 4-10 页。

### 代码对应关系

| 课程要求 | 代码位置 |
| --- | --- |
| 读取三个 JSON 文件 | `read_json_lines()`、`load_game_data()` |
| 过滤不可用于伤害计算的 Move | `load_game_data()` |
| 为每只 Pokémon 分配两个合法 Move | `assign_random_moves()` |
| 叠加单类型或双类型克制关系 | `type_effect()` |
| 自动随机对战 | `simulate_battle()`、`run_random_battle_mode()` |
| 保存统计 | `save_statistics()` |
| 累计胜场图 | `plot_cumulative_victories()` |
| 敌人难度图 | `plot_enemy_difficulty()` |
| 完整实验入口 | `run_experiment()`、`main()` |

---

## 2. 数据文件

程序从 [`data`](../data) 目录读取三个文件：

| 文件 | 内容 |
| --- | --- |
| `pokemons.json` | Pokémon 的名字、类型和 BaseStats |
| `moves.json` | Move 的类型、类别、威力和命中率 |
| `type_effectiveness.json` | 攻击类型与防守类型之间的克制倍率 |

这些文件使用 JSON Lines 格式，即每一行是一个独立的 JSON 对象。
`read_json_lines()` 会跳过空行，再逐行转换成 Python 数据。

当前正式数据包含：

- 151 只 Pokémon；
- 99 个 `power` 不为空的 Move；
- 225 条 Type effectiveness 关系。

### 2.1 Pokémon

加载 Pokémon 时，程序为每只 Pokémon：

- 设置 `level = 1`；
- 新建空的 `moves` 列表；
- 以 Pokémon 名字作为字典键，方便后面按名字查找。

### 2.2 Move

`power = null` 的 Move 不参与随机对战，因为这类招式无法直接代入伤害公式。

程序只保留：

- `name`；
- `type`；
- `category`；
- `power`；
- `accuracy`。

原始文件中的 `effect`、`effects` 和 `changes` 不进入本次战斗逻辑。
如果某个 Move 的 `accuracy` 为空，程序把它设为 1.0。

### 2.3 Type effectiveness

每条克制关系整理成：

```text
(attack type, defend type) → effectiveness
```

例如 Fire 对 Grass 的倍率可以通过 `("fire", "grass")` 直接查到。

---

## 3. 随机分配 Move

`assign_random_moves()` 为所有 Pokémon 分配两个不同的 Move。合法范围按照课件要求确定：

- Move 类型与 Pokémon 自身类型相同；或者
- Move 类型为 Normal。

程序优先尝试从 Pokémon 的每个自身类型中各选一个 Move。对于双类型 Pokémon，
这通常可以得到两个不同类型的本系 Move。如果还不足两个，再从所有合法 Move 中随机补齐。

如果某只 Pokémon 找不到两个不同的合法 Move，程序会报错，不会让后续对战使用不完整数据。

Move 只在整个实验开始时分配一次。因此同一次运行中，某只 Pokémon 会一直使用这组 Move；
重新运行程序时，由于随机选择，分配结果可能不同。

---

## 4. Type effectiveness

Assignment 1 和 2 中的 `effect` 固定为 1。本次作业的 `type_effect()` 会根据攻击 Move
和防守方类型查找实际倍率。

如果防守方只有一个类型，直接使用对应倍率。如果防守方有两个类型，两个倍率相乘：

```text
Fire → Water = 0.5
Fire → Grass = 2.0

Fire → Water/Grass = 0.5 × 2.0 = 1.0
```

这意味着双类型可能加强、减弱或抵消某个攻击效果。找不到的类型组合默认使用 1，
避免因为数据表缺项而中断仿真。

`PokemonCharacter.useMove()` 把这个结果放入原来的伤害修正项：

$$
Modifier =
Stability \times Effect \times Critical \times Luck
$$

其余伤害计算仍沿用 Assignment 1。

---

## 5. Random Battle Mode

本次作业不再等待玩家输入，而是自动完成大量随机对战。

### 5.1 一场战斗

`simulate_battle()` 为玩家和敌人各创建一个新的 `PokemonCharacter`，双方都从满 HP 开始。
每一回合执行：

1. 玩家随机选择一个 Move；
2. 如果敌人仍有 HP，敌人随机选择一个 Move 反击；
3. 一方 HP 归零后结束。

课件规定 Random Battle Mode 不考虑 PP，所以本次的 Move 数据没有保存 PP，
`useMove()` 也不会减少或检查 PP。

### 5.2 整个实验

程序分别以 Bulbasaur、Charmander 和 Squirtle 作为 Starter。对每个 Starter：

- 运行 `NGAMES = 500` 局；
- 每局运行 `NBATTLES = 150` 场；
- 每场从全部 151 只 Pokémon 中随机选择敌人。

因此正式运行一共生成：

```text
3 Starters × 500 Games × 150 Battles = 225,000 Battles
```

每场战斗都会重新创建双方，效果等同于战斗结束后恢复 HP 再继续下一场。

---

## 6. 保存哪些统计

每场战斗生成一条记录：

| 字段 | 含义 |
| --- | --- |
| `starter` | 本组实验使用的 Starter |
| `game` | 第几局 |
| `battle` | 该局中的第几场战斗 |
| `enemy` | 遇到的 Wild Pokémon |
| `result` | `win` 或 `loss` |
| `turns` | 战斗回合数 |
| `residual_hp_percent` | 战斗结束时玩家剩余 HP 百分比 |

全部记录通过 Pickle 保存到 `outputs/assignment_3/battle_statistics.pickle`。

Pickle 保留了原始 Python 列表和字典结构，之后可以重新加载，不需要再次运行 225,000 场对战。

---

## 7. 结果图

程序生成四张图，覆盖课件要求的累计胜场和敌人难度分析。

### 7.1 累计胜场

输出文件：`outputs/assignment_3/cumulative_victories.png`

对每个 Starter，程序先计算每一局中随 Battle 增加的累计胜场曲线，再对 500 局取平均。
横轴是同一局内的 Battle 编号，纵轴是平均累计胜场。

这张图可以直接比较三只 Starter 在随机敌人分布下的整体获胜速度。

### 7.2 敌人难度

程序为每只 Starter 各生成一张图：

- `outputs/assignment_3/enemy_difficulty_bulbasaur.png`
- `outputs/assignment_3/enemy_difficulty_charmander.png`
- `outputs/assignment_3/enemy_difficulty_squirtle.png`

每张图按敌方 Pokémon 汇总：

- 玩家胜率；
- 战后剩余 HP 的平均值；
- 战后剩余 HP 的标准差；
- 平均战斗回合数。

图中的误差棒表示剩余 HP 的标准差。程序还按照课件给出的范围标记两类敌人：

#### Novice opponent

- 胜率在 70% 到 90% 之间；
- 平均剩余 HP 大于 50%。

这类对手通常能让新手较容易获胜，同时不会让玩家损失太多 HP。

#### Skilled opponent

- 胜率在 50% 到 70% 之间；
- 平均回合数高于该 Starter 全部战斗回合数的中位数。

这类对手的胜负更接近，同时战斗持续时间较长。

---

## 8. 输出文件

正式运行后的 `outputs/assignment_3` 包含：

```text
battle_statistics.pickle
cumulative_victories.png
enemy_difficulty_bulbasaur.png
enemy_difficulty_charmander.png
enemy_difficulty_squirtle.png
```

当前 Pickle 中已保存 225,000 条对战记录。

---

## 9. 如何运行

完整规模：

```bash
conda run -n PyPro python assignment_3.py
```

运行结束后，终端会显示记录保存位置，并列出每只 Starter 对应的 Novice 和 Skilled opponents。

依赖文件为 [`requirements_assignment_3.txt`](../requirements_assignment_3.txt)：

```text
matplotlib>=3.8
numpy>=1.26
```

---

## 10. 测试

Assignment 3 的自动化测试检查：

- Electric 对 Water/Flying 的双类型倍率为 `2 × 2 = 4`；
- 每只 Pokémon 得到两个 Move；
- Move 类型必须是 Normal 或 Pokémon 自身类型；
- 小规模实验生成正确数量的记录；
- Pickle 和四张结果图全部保存。

运行测试：

```bash
conda run -n PyPro python -m unittest \
  tests.test_assignments.Assignment3Tests -v
```

---

## 11. Assignment 3 的范围

- Pokémon Level 固定为 1；
- Random Battle Mode 不使用 PP、物品、换人或逃跑；
- 玩家和敌人只会随机攻击；
- 本次使用普通 Python 字典和列表，尚未改成 Pandas DataFrame；
- 图表分析的是随机策略下的难度，不代表玩家选择最佳 Move 时的结果。

Level、Pandas 和逐回合数据会在 Assignment 4 中加入。
