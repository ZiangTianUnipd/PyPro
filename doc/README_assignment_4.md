# Assignment 4：Pandas、Level 与逐回合统计

对应代码：[`assignment_4.py`](../assignment_4.py)

## 1. 作业要求

Assignment 4 在 Random Battle Mode 上加入 Pandas 和 Pokémon Level。主要任务是：

1. 把 Pokémon、Move 和 Type effectiveness 整理成 DataFrame；
2. 为玩家和敌人随机分配 1 到 20 级；
3. 根据 Level 计算实际战斗属性 `ActStats`；
4. 除每场战斗的结果外，保存每一回合的 HP、Move 和 Damage；
5. 用 Pandas 把数据保存到磁盘；
6. 绘制至少两类结果图。

正式要求见 [`PyProDSE_8.pdf`](../Slides/PyProDSE_8.pdf) 第 2-5 页。

### 代码对应关系

| 课程要求 | 代码位置 |
| --- | --- |
| 从 JSON 建立三个 DataFrame | `load_dataframes()` |
| 为 Pokémon 分配合法 Move | `assign_random_moves()` |
| 计算 Level 对应的 ActStats | `active_stats()` |
| 战斗中使用 ActStats | `PokemonCharacter`、`useMove()` |
| New Random Battle Mode | `run_new_random_battle_mode()` |
| 保存 Battle 和 Turn 数据 | `save_dataframes()` |
| HP 随回合变化图 | `plot_hp_over_turns()` |
| Level/Type 胜率热力图 | `plot_win_rate_heatmap()` |
| 完整实验入口 | `run_experiment()`、`main()` |

---

## 2. 三个基础 DataFrame

`load_dataframes()` 读取与 Assignment 3 相同的三个 JSON Lines 文件，但不再保存成嵌套字典，
而是整理成三张二维表。

### 2.1 Pokémon DataFrame

每行代表一只 Pokémon：

| 列 | 内容 |
| --- | --- |
| `name` | Pokémon 名字 |
| `types` | 一个或两个类型 |
| `base_hp` | Base HP |
| `base_attack` | Base Attack |
| `base_defense` | Base Defense |
| `base_speed` | Base Speed |
| `base_special` | Base Special |

嵌套的 `baseStats` 被展开成单独列，后面可以直接按列筛选、分组或保存。

### 2.2 Move DataFrame

每行代表一个可造成伤害的 Move：

- `name`
- `type`
- `category`
- `power`
- `accuracy`

`power` 为空的 Move 被排除，`accuracy` 为空时使用 1.0。

### 2.3 Type effectiveness DataFrame

每行保存：

- 攻击类型 `attack`；
- 防守类型 `defend`；
- 克制倍率 `effectiveness`。

战斗开始前，`effectiveness_lookup()` 把这张表转换成适合频繁查询的字典，
避免每次攻击都重新筛选 DataFrame。

---

## 3. 随机 Move

`assign_random_moves()` 在 Pokémon DataFrame 上增加 `moves` 列，并为每只 Pokémon
分配两个不同的 Move。

合法 Move 必须满足以下条件之一：

- 与 Pokémon 自身类型相同；
- 类型为 Normal。

程序会先尝试覆盖 Pokémon 的自身类型，再从剩余合法 Move 中补齐。函数先复制 DataFrame，
所以原始输入不会被直接改写。

---

## 4. Level 和 ActStats

Assignment 3 的 Level 固定为 1，而且战斗直接使用 BaseStats。Assignment 4 新增
`ActStats`，将 Level 对属性的影响明确计算出来。

### 4.1 HP

$$
ActHP =
\left\lfloor
\frac{BaseHP \times 2 \times Level}{100}
\right\rfloor
+ Level + 10
$$

### 4.2 其他属性

Attack、Defense、Speed 和 Special 使用：

$$
ActStat =
\left\lfloor
\frac{BaseStat \times 2 \times Level}{100}
\right\rfloor
+ 5
$$

`PokemonCharacter` 同时保留 `BaseStats` 和 `ActStats`，但当前 HP 以及伤害计算全部使用
`ActStats`：

- 初始 HP 为 `ActStats["hp"]`；
- Physical Move 使用 Act Attack 和 Act Defense；
- Special Move 使用双方的 Act Special；
- 暴击概率使用 Act Speed；
- 伤害公式中的 Level 使用当前 Pokémon Level。

BaseStats 只作为计算 ActStats 的原始数据，不直接参与战斗。

---

## 5. New Random Battle Mode

正式规模为：

```text
NGAMES = 1000
NBATTLES = 150
```

### 5.1 每局怎样创建玩家

每局开始时，程序从 Bulbasaur、Charmander 和 Squirtle 中随机选择一只作为 Starter，
再随机分配 1 到 20 级。

同一局的 150 场战斗都使用同一个 Starter 和同一个玩家 Level。

### 5.2 每场怎样创建敌人

每场战斗开始时：

- 从全部 Pokémon 中随机选择敌人；
- 为敌人随机分配 1 到 20 级；
- 玩家和敌人都从满 HP 开始。

因此正式运行生成：

```text
1000 Games × 150 Battles = 150,000 Battles
```

### 5.3 一场战斗

双方仍然只使用随机 Move。每一回合先由玩家攻击；敌人如果没有倒下，再随机攻击玩家。
命中率、STAB、Type effectiveness、暴击和 Luck 都会进入伤害计算。

Random Battle Mode 仍不考虑 PP。

---

## 6. 两层统计数据

Assignment 4 把数据分成 Battle 和 Turn 两个层级。这样既能统计一场战斗的最终结果，
也能查看战斗内部每一回合发生了什么。

### 6.1 Battle DataFrame

每场战斗一行：

| 列 | 含义 |
| --- | --- |
| `starter` | 玩家 Pokémon |
| `player_level` | 玩家 Level |
| `enemy` | 敌方 Pokémon |
| `enemy_level` | 敌方 Level |
| `enemy_types` | 敌方类型 |
| `won` | 获胜为 1，失败为 0 |
| `turns` | 总回合数 |
| `residual_hp_percent` | 战斗结束时玩家剩余 HP 百分比 |
| `game`、`battle` | 这条记录在实验中的编号 |

### 6.2 Turn DataFrame

每回合一行：

| 列 | 含义 |
| --- | --- |
| `turn` | 当前回合 |
| `player_hp` | 本回合结束后的玩家 HP |
| `player_hp_percent` | 玩家剩余 HP 百分比 |
| `player_move` | 玩家选择的 Move |
| `player_damage` | 玩家本回合造成的伤害 |
| `enemy_move` | 敌人选择的 Move；未能反击时为 `none` |
| `enemy_damage` | 敌人本回合造成的伤害 |
| `game`、`battle` | 所属战斗 |
| `starter`、`player_level` | 玩家信息 |
| `enemy`、`enemy_level` | 敌人信息 |

当前正式输出包含 150,000 条 Battle 记录和 290,338 条 Turn 记录。
Turn 数量不是固定值，因为每场战斗持续的回合数不同。

---

## 7. 数据保存

`save_dataframes()` 使用 Pandas 的 `to_csv()` 保存五张表：

| 文件 | 内容 |
| --- | --- |
| `pokemons_dataframe.csv` | Pokémon 和随机分配的 Move |
| `moves_dataframe.csv` | 有效 Move |
| `type_effectiveness_dataframe.csv` | 类型克制关系 |
| `battle_statistics.csv` | 每场战斗的结果 |
| `turn_statistics.csv` | 每一回合的过程 |

全部文件位于 `outputs/assignment_4`。

CSV 可以直接用 Pandas、Excel 或其他分析工具读取，也比只保存 Python 对象更方便检查。

---

## 8. 结果图

课件给出了折线图、饼图、柱状图和热力图等候选方案，并要求至少完成两类。
本程序实现了 HP 曲线和胜率热力图。

### 8.1 HP 随回合变化

输出文件：`outputs/assignment_4/hp_over_turns.png`

程序按 `turn` 对所有记录分组，计算玩家剩余 HP 百分比的：

- 平均值；
- 标准差。

实线表示平均 HP，阴影表示平均值上下一个标准差，并限制在 0% 到 100% 之间。
图中后面的回合只包含持续时间足够长的战斗，因此每个回合参与统计的样本数并不相同。

### 8.2 Level/Type 胜率热力图

输出文件：`outputs/assignment_4/win_rate_level_type_heatmap.png`

程序先把双类型敌人的 `enemy_types` 拆成多行，再按以下维度计算平均胜率：

- Starter；
- Enemy Type；
- Enemy Level。

图中分别显示 Bulbasaur、Charmander 和 Squirtle。横轴是敌方 Level，纵轴是敌方 Type，
颜色从 0 到 1 表示玩家胜率。

双类型 Pokémon 会同时计入它的两个类型，这样可以观察每种类型在不同 Level 下的大致难度。

---

## 9. 输出文件

正式运行后的 `outputs/assignment_4` 包含：

```text
pokemons_dataframe.csv
moves_dataframe.csv
type_effectiveness_dataframe.csv
battle_statistics.csv
turn_statistics.csv
hp_over_turns.png
win_rate_level_type_heatmap.png
```

---

## 10. 如何运行

完整规模：

```bash
conda run -n PyPro python assignment_4.py
```

正式规模会生成 150,000 场战斗及更多逐回合记录，运行时间和输出文件大小都高于 Assignment 3。

依赖文件为 [`requirements_assignment_4.txt`](../requirements_assignment_4.txt)：

```text
matplotlib>=3.8
numpy>=1.26
pandas>=2.1
```

---

## 11. 测试

Assignment 4 的自动化测试检查：

- `active_stats()` 的 HP 和 Attack 公式；
- 玩家和敌人的 Level 都在 1 到 20；
- 小规模实验生成正确数量的 Battle 数据；
- Turn DataFrame 不为空；
- 五个 CSV 和两张图全部保存。

运行测试：

```bash
conda run -n PyPro python -m unittest \
  tests.test_assignments.Assignment4Tests -v
```

---

## 12. Assignment 4 的范围

- 玩家仍然只从三只 Starter 中随机选择；
- 双方仍然只使用随机 Move；
- Random Battle Mode 不考虑 PP、物品、换人或逃跑；
- 程序完成了课件要求的两类图，没有实现所有候选图；
- 数据只用于统计分析，还没有训练预测模型。

从所有 Pokémon 中选择玩家并训练胜率模型属于 Assignment 5。
