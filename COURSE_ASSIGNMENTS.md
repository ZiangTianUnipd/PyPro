# Python Programming for Data Science and Engineering - 课程作业总览

课程：Ph.D. School in Information Engineering, A.Y. 2025/2026  
教师：Stefano Tortora  
评核结构：5 次递进式 Assignment + 最终短报告

## 一、提交顺序与来源

| 项目 | 主题 | 幻灯片位置 | 核心交付物 |
|---|---|---|---|
| Assignment 1 | Pokemon 基础类与战斗 | `PyProDSE_2.pdf`, pp. 3-10 | 类、`useMove()`、可运行的 `main()` |
| Assignment 2 | Game Engine | `PyProDSE_4.pdf`, pp. 3-10 | Story、完整 Battle、测试入口 |
| Assignment 3 | JSON、随机仿真与难度分析 | `PyProDSE_6.pdf`, pp. 4-10 | 数据加载、属性克制、批量仿真、至少两幅结果图、依赖文件 |
| Assignment 4 | Pandas 化与分级仿真 | `PyProDSE_8.pdf`, pp. 2-5 | DataFrame、磁盘数据、等级系统、至少两幅结果图 |
| Assignment 5 | ML Pokemon Recommender | `PyProDSE_10.pdf`, pp. 2-6 | 训练数据、离线模型与验证、游戏内推荐器 |
| Final exam | 课程总结报告 | `PyProDSE_10.pdf`, p. 7 | 10 分钟报告 + 5 分钟问答 |

这些 Assignment 是同一个 Pokemon 项目的连续迭代，后一次应建立在前一次之上。

## 二、Assignment 1 - Pokemon 基础类与战斗

### 必做功能

- `PokemonTrainer`：
  - `name`
  - Pokemon 列表，最多 6 只
  - `items`，初始为空
- `PokemonCharacter`：
  - `name`
  - `level = 1`
  - `types`
  - `baseStats`：`hp`, `attack`, `defense`, `speed`, `special`
  - `moves`：最多 4 个且不重复
  - 当前 HP
- Move 数据：`name`, `type`, `category`, `power`, `accuracy`, `pp`。
- 实现 `useMove(move, opponent)`：
  - 先按 `accuracy` 做命中概率检查。
  - 无论命中与否，使用一次 Move 都减少 1 PP；PP 为 0 时不可再用。
  - 物理攻击使用攻击方 `attack` 和防守方 `defense`；特殊攻击双方均使用 `special`。
  - 伤害为：

    ```text
    damage = floor((((2 * level + 10) / 250) * (atk / def) * power + 2) * modifier)
    modifier = stability * effect * critical * luck
    ```

  - `stability = 1.5`（Move 类型属于 Pokemon 类型），否则为 1。
  - Assignment 1 中 `effect = 1`。
  - 当随机概率 `< speed / 512` 时 `critical = 2`，否则为 1。
  - `luck` 为 `[0.85, 1)` 的随机值。
- `main()`：询问 Trainer 名字；让用户从 Bulbasaur、Charmander、Squirtle 中选 Starter；实例化 Pokemon；用敌方 Pokemon 测试战斗。
- 幻灯片给出了三个 Starter 及 `tackle`, `razor leaf`, `ember`, `water gun` 的完整初始数据。

### 当前项目状态

工作区已有 `All-content-of-Homework-1/1111.py`，内容覆盖 Assignment 1 的主要要求；它只使用标准库 `random` 和 `math`。

## 三、Assignment 2 - Game Engine

### 角色初始化

- 询问 Trainer 名字并选择 Starter。
- 初始物品：10 个 Potion 和 10 个 Pokeball。
- Potion 只能在战斗中使用，每次恢复 20 HP。
- Pokeball 只能在战斗中使用。
- 创建角色后立即进入 Story。

### Story

每轮提供 4 个动作：

- Explore：例如以 80% 概率遭遇野生 Pokemon 并开始 Battle。
- Pokemon Center：恢复队伍中所有 Pokemon 的 HP 与 PP 到最大值。
- Pokemon Store：把 Potion 与 Pokeball 补到各 10 个。
- Exit：退出游戏。

### Battle

- 回合制；玩家行动后，敌方随机选择可用 Move 反击。
- 玩家动作：Attack、Change Pokemon、Use Item、Run away（成功率 60%）。
- 战斗结束条件：敌方 HP 为 0、捕获成功、逃跑成功、或玩家全部 Pokemon 被击败。
- 前三种情况回到 Story；全队被击败则先回 Pokemon Center，再继续 Story。
- 捕获概率：

  ```text
  catchProbability = 1 - currentOpponentHP / maximumOpponentHP
  ```

- 捕获成功后保留敌方当前 HP 和 PP，并加入 Trainer 的 Pokemon 列表。
- 幻灯片提供 Caterpie、Pidgey、Rattata，以及 `peck`, `tackle`, `twineedle` 数据。
- 提供 `main()` 测试完整流程。

## 四、Assignment 3 - JSON、随机仿真与难度分析

### 数据加载与战斗逻辑

- 从 Moodle 的 Additional Materials & Links 获取并加载：
  - `pokemons.json`
  - `moves.json`
  - `type_effectiveness.json`
- Pokemon 加载时统一设 `Level = 1`。
- 排除 `power = null` 的 Move，并忽略 `effect`, `effects`, `changes` 字段。
- 每只 Pokemon 随机分配至少 2 个 Move：
  - Pokemon 类型必须包含该 Move 类型；或
  - Move 类型为 `normal`。
- 在 `useMove()` 的 `modifier` 中加入 Type effectiveness。
- 防守方有多个类型时，效果相乘。例如 Fire 对 Water/Grass：`0.5 * 2 = 1`。

### Random Battle Mode

- Story 只保留自动 Explore，遭遇率 100%，完成 `Nbattles` 后自动退出。
- 战斗双方只随机攻击；不使用物品、不换 Pokemon、不逃跑。
- 每场结束后进入 Pokemon Center 恢复。
- 该模式不考虑 Move 的 PP。
- 对每只 Starter 分别运行建议规模：`Ngames >= 500`，每局 `Nbattles >= 150`。
- 保存：遭遇的野生 Pokemon、胜负、每场回合数、战斗结束时玩家剩余 HP 百分比。

### 图表要求

幻灯片要求展示至少两幅图，并给出以下候选/分析内容：

- 折线图：各 Starter 的累计胜场数，按 `Ngames` 平均，横轴为 `Nbattles`。
- 箱线图：回合数分布与战后剩余 HP 分布；给出均值、中位数、25% 和 75% 分位数。
- 每个 Starter 的柱状图：
  - 对每种敌方 Pokemon 展示胜率。
  - 展示战后剩余 HP 的均值和标准差。
  - 标记适合 Novice 的敌人：胜率 `80% +/- 10%` 且平均剩余 HP 大于 50%。
  - 标记适合 Skilled 的敌人：胜率 `60% +/- 10%` 且平均回合数大于总体回合数中位数。
- 若没有满足条件的 Pokemon，可调整上述阈值，但应说明修改。

### 提交约束

从 Assignment 3 开始，每次作业必须使用自己的虚拟环境，并上传一个包含运行依赖的文本文件。

## 五、Assignment 4 - Pandas 化与分级仿真

### 数据与等级系统

- 将 Pokemon、Move、Type effectiveness 全部组织成 Pandas DataFrame。
- 用 Pandas 在磁盘存储和读取游戏/仿真数据。
- 每局自动随机选择 Starter，Starter Level 随机取 1-20。
- 每场野生 Pokemon Level 随机取 1-20。
- 建议规模：`Ngames >= 1000`，每局 `Nbattles >= 150`。
- 除 Assignment 3 的统计量外，每一回合还要保存：
  - 玩家 Pokemon 当前 HP
  - 选择的攻击
  - 造成的伤害
- 增加 `ActStats`，游戏和战斗只能使用 `ActStats`，不能再直接使用 `BaseStats`：

  ```text
  ActHP   = floor(baseHP * 2 * level / 100) + level + 10
  ActStat = floor(baseStat * 2 * level / 100) + 5
  ```

### 图表要求

展示至少两幅图，候选内容为：

- 折线图：玩家 HP 百分比随战斗回合的平均下降曲线，并显示 `+/-` 标准差。
- 饼图：
  - 每个 Starter 各 Move 的使用比例与总伤害比例。
  - `pokemons.json` 中类型分布与仿真实际遭遇类型分布的对比。
- 柱状图：每个 Starter 按 Pokemon Level 分组的平均伤害。
- 图像/热力图：每个 Starter 的胜率随敌方 Level 和敌方 Type 的二维变化。

## 六、Assignment 5 - ML Pokemon Recommender

### 数据集

- 在 Assignment 4 的 New Random Battle Mode 上继续修改。
- Starter 从 `pokemons.json` 中所有 Pokemon 随机选择，不再限于三只 Starter。
- 建议规模：`Ngames >= 1000`，每局 `Nbattles >= 500`。
- 每场 Battle 保存：
  - 玩家 Pokemon 的 `ActStats` 和 types。
  - 敌方 Pokemon 的 `ActStats` 和 types。
  - 胜负标签：win = 1，lose = 0。

### 离线模型与游戏集成

- 选择合适的分类模型，训练并验证其预测胜率的能力，并绘制验证结果。
- 类别 Type 需要转为数值特征；课程 ML 幻灯片示范了 One-Hot Encoding。
- 把训练好的模型集成到游戏。
- 每场战斗开始时，对 Trainer 列表中每只 Pokemon 预测胜率：
  - 所有候选胜率都不超过 50%：建议逃跑。
  - 否则推荐预测胜率最高的 Pokemon 作为 active Pokemon。

### 可选扩展

- 战胜野生 Pokemon 后 Level +1。
- 保存/加载 Trainer 与 Pokemon 进度。
- 增加与其他 Trainer 的战斗。
- 让 5-10 位用户分别体验有/无推荐系统的版本，用 1-7 Likert Scale 评价 Enemy Difficulty、Battle Engagement、Fun，并绘图比较。

## 七、Final exam

- 前置条件：先把 5 次 Assignment 全部提交到 Moodle，再给教师发邮件约报告时间。
- 幻灯片写的是“不晚于 31 October”，但没有注明年份；应以 Moodle/教师确认为准。
- 形式：conference-like presentation，10 分钟报告 + 5 分钟问答。
- 内容：
  - Assignment 的完成方式、主要设计选择和结果。
  - Python 将如何用于自己的 PhD 研究。
- 至少包含：姓名、导师、PhD cycle；每个 Assignment 最多 1-2 页；约 10 行研究介绍和 1 张图；Python 对研究的帮助。

## 八、理论课练习 - 不属于 5 次正式 Assignment

### `PyProDSE_1.pdf`, pp. 46-47

1. 写 `fact.py`：`fact(n)` 计算 `n!`，并用 `main()` 测试。
2. 利用 `fact(n)` 近似计算 `e = sum(1/n!)`。
3. Casino 字符串报警：若 thief `T` 与 money `$` 之间没有 guard `G`，返回 `ALARM!`，否则返回 `SAFE!`。
4. 实现 Atbash cipher。
5. 把列表中相同值分组到子列表。
6. 实现 `Testpaper` 与 `Student` 类，以及按答案和通过线更新 `tests_taken` 的 `take_test()`。

### `PyProDSE_7.pdf`, pp. 45-46

1. 将姓名/出生数保存到 CSV、重新读取、绘制柱状图、找最大值及对应姓名，并用 `annotate` 标注。
2. 下载个人 Scopus Citation overview CSV；读入 DataFrame；实现按年份计算 H-index；在同一 Figure 中绘制 H-index 年度变化、年度 citations 柱状图和累计 citations 曲线。

## 九、环境与外部材料

已创建 Conda 环境 `PyPro`。安装的课程组件包括：

- 核心数值与数据：NumPy、SciPy、Pandas。
- 绘图：Matplotlib、Seaborn。
- 数据结构：NetworkX、bigtree。
- 机器学习：scikit-learn。
- 树可视化：Graphviz 可执行程序与 Python `graphviz` 包。
- 交互环境：JupyterLab、IPython kernel。

激活与启动：

```bash
conda activate PyPro
jupyter lab
```

Assignment 3-5 必需的三个 Moodle JSON 数据文件已放入项目的 `data/` 目录。加载器已验证能够读取 151 个 Pokemon、99 个有效 Move 和 225 条 Type effectiveness，并使用相对路径访问。

## 十、推荐实施顺序

1. 以现有 Assignment 1 为基线，先拆分为清晰模块并补测试。
2. 完成 Assignment 2 的 Story/Battle 状态机。
3. 获取三个 JSON，完成 Assignment 3 的数据驱动仿真和结果图。
4. 将数据层重构为 DataFrame，完成 Assignment 4。
5. 冻结仿真规则后再大规模生成 Assignment 5 数据，训练并集成推荐器。
6. 每个 Assignment 单独保存代码、结果图、README 和依赖文件，便于 Moodle 提交与最终答辩复用。
