# Assignment 1：Pokémon 类与基础战斗

对应代码：[`assignment_1.py`](../assignment_1.py)

## 1. 作业要求

Assignment 1 先搭建 Pokémon 游戏的三个基础部分：

1. 用两个类表示 Trainer 和 Pokémon；
2. 实现 Pokémon 使用 Move 攻击对手的规则；
3. 写一个可直接运行的主程序，让用户创建 Trainer、选择 Starter，并实际测试战斗。

正式要求来自
[`PyProDSE_2.pdf`](../Slides/PyProDSE_2.pdf) 第 3-10 页。
[`PyProDSE_1.pdf`](../Slides/PyProDSE_1.pdf) 第 37-43 页提供了本作业会用到的
`main()`、类、实例、方法和对象可变性等基础概念。

### 代码对应关系

| 课程要求 | 代码位置 |
| --- | --- |
| 创建 `PokemonTrainer` 类 | `PokemonTrainer` |
| 创建 `PokemonCharacter` 类 | `PokemonCharacter` |
| 每位 Trainer 最多携带 6 只 Pokémon | `add_pokemon()` |
| 每只 Pokémon 最多拥有 4 个且不重复的 Move | `PokemonCharacter.__init__()` |
| 实现 `useMove(move, opponent)` | `PokemonCharacter.useMove()` |
| 命中、PP、物理/特殊伤害、STAB、暴击和 Luck | `useMove()` 内的攻击流程 |
| 询问 Trainer 名字并选择 Starter | `main()` 前半部分 |
| 实例化敌方 Pokémon 并测试战斗 | `main()` 后半部分的战斗循环 |

---

## 2. 两个主要类

### 2.1 `PokemonTrainer`：表示玩家

课件规定 Trainer 需要保存：

- 名字；
- Pokémon 队伍，最多 6 只；
- 物品列表，初始为空。

在 `PokemonTrainer` 中，创建 Trainer 时会保存用户的名字，同时建立两个空容器：

- `pokemon_list` 用来保存已经加入队伍的 Pokémon；
- `items` 用来保存物品，本次作业暂时不使用，所以从空列表开始。

加入 Pokémon 时不会直接随意追加。程序会先检查队伍中是否已经有 6 只：

- 少于 6 只：允许加入；
- 已经有 6 只：拒绝加入，并给出错误。

`PokemonTrainer` 可以看成玩家的“档案卡”。档案卡上既有玩家名字，也有两个背包：
一个背包放 Pokémon，另一个背包放物品。Pokémon 背包只有 6 个位置，因此程序在每次加入新 Pokémon
之前都要先检查是否还有空位。

本次作业只要求物品背包存在，不要求使用 Potion 或 Poké Ball；这些功能属于后面的作业。

---

### 2.2 `PokemonCharacter`：表示参与战斗的 Pokémon

每只 Pokémon 需要保存：

- 名字；
- 等级，初始固定为 1；
- 一个或多个类型；
- 五项基础属性：HP、Attack、Defense、Speed、Special；
- 最多 4 个且不能重复的 Move；
- 当前剩余 HP。

创建一只 Pokémon 时，程序接收它的名字、类型、基础属性和 Move，然后完成三件事：

1. 检查 Move 数量不能超过 4；
2. 比较 Move 名字，确保没有重复；
3. 把当前 HP 初始化为基础属性中的最大 HP。

如果 Move 超过 4 个或出现重名，程序会立即拒绝创建这个不合法的对象。

`PokemonCharacter` 就像一张战斗角色卡。`baseStats["hp"]` 是这只 Pokémon 的最大生命值，
而 `current_hp` 是战斗中不断变化的剩余生命值。把两者分开很重要：受到攻击时只改变剩余 HP，
不会把 Pokémon 原本的最大 HP 改掉。

`types` 使用列表，是因为像 Bulbasaur 一样的 Pokémon 可以同时具有 Grass 和 Poison 两种类型。
Move 也使用列表，因为一只 Pokémon 可以按顺序保存多个招式，但课程规定最多只能有 4 个。

---

## 3. 基础属性和 Move 数据

### 3.1 五项基础属性的含义

| 属性 | 在本次作业中的作用 |
| --- | --- |
| `hp` | 最大生命值 |
| `attack` | 使用 Physical Move 时的攻击能力 |
| `defense` | 承受 Physical Move 时的防御能力 |
| `speed` | 决定发生暴击的概率 |
| `special` | 同时用于 Special Move 的攻击和防御 |

需要注意，Assignment 1 的课程公式没有单独的 Special Attack 和 Special Defense，
两者都使用同一个 `special` 数值。

### 3.2 每个 Move 保存什么

Move 没有单独定义成类，而是用一组带名称的资料来表示：

| 字段 | 含义 |
| --- | --- |
| `name` | 招式名称 |
| `type` | 招式类型，例如 Fire 或 Water |
| `category` | Physical 或 Special |
| `power` | 基础威力 |
| `accuracy` | 命中概率 |
| `pp` | 还可以使用多少次 |

程序按照课件给出的数据定义了四个基础 Move：
`tackle`、`razor leaf`、`ember` 和 `water gun`。

### 3.3 三只 Starter

程序也按照课件数据准备了：

- Bulbasaur：Grass/Poison，拥有 `tackle` 和 `razor leaf`；
- Charmander：Fire，拥有 `tackle` 和 `ember`；
- Squirtle：Water，拥有 `tackle` 和 `water gun`。

课件部分文字写作 “Charmender”，但课件的数据字段和本程序使用正确名称 “Charmander”；
这不会改变作业逻辑。

### 3.4 为什么创建 Pokémon 时要复制 Move

PP 是会在战斗中减少的。如果两只 Pokémon 直接共用同一份 Move 数据，其中一只使用 `tackle`
以后，另一只的 `tackle` PP 也会跟着减少。

因此程序在给 Pokémon 分配 Move 时，为每只 Pokémon 分别复制一份。这样每只 Pokémon
都有自己的 PP 记录，彼此不会意外影响。这也是第一份讲义中“对象可变、修改会保留”概念在本作业里的实际应用。

---

## 4. 一次攻击是怎样执行的

`useMove()` 接收两样东西：本次选择的 Move，以及被攻击的对手。一次攻击按下面的顺序进行。

### 4.1 先检查是否还有 PP

PP 可以理解成招式的“可用次数”。`useMove()` 一开始就检查剩余 PP；如果已经用完，
程序只显示提示，不再判断命中，也不会造成伤害。

### 4.2 使用一次就扣除 1 PP

课件要求无论命中还是未命中，只要使用了 Move，就要减少 1 PP。程序因此在判断命中之前
先把 PP 减 1。PP 记录的是“尝试使用了几次”，不是“成功命中了几次”。

### 4.3 判断是否命中

生成一个从 0 到 1 的随机数。当随机数小于 Move 的 `accuracy` 时，攻击命中。

程序使用同样的概率规则，只是从反面表达：

- 随机数大于或等于 `accuracy`：Miss，攻击结束；
- 否则：命中，继续计算伤害。

例如，`accuracy = 0.95` 代表约 95% 的命中概率；`accuracy = 1.0` 代表一定命中。

### 4.4 选择 Physical 或 Special 的计算属性

- Physical Move：攻击方使用 `attack`，防守方使用 `defense`；
- Special Move：攻击方和防守方都使用 `special`。

程序先读取 Move 的 `category`，再选择伤害公式中的攻击值和防御值。也就是说，
同一只 Pokémon 使用 Physical Move 和 Special Move 时，依赖的能力并不相同。

### 4.5 计算伤害修正值

课程给出的修正值为：

$$
Modifier = Stability \times Effect \times Critical \times Luck
$$

程序逐项实现：

- `Stability`：如果 Move 类型属于攻击方自身类型，则为 1.5，否则为 1。这通常也称为
  STAB，即使用本系招式会获得 50% 加成；
- `Effect`：Assignment 1 固定为 1，因此暂时没有类型克制；
- `Critical`：随机数小于 `speed / 512` 时为 2，否则为 1；
- `Luck`：在 0.85（包含）到 1（不包含）之间随机变化。

因此，即使双方和 Move 都完全相同，每次造成的伤害也可能略有不同；Speed 越高，
出现双倍暴击的概率也越高。

### 4.6 代入课程伤害公式

$$
Damage =
\left\lfloor
\left(
\frac{2 \times Level + 10}{250}
\times
\frac{Attack}{Defense}
\times Power
+ 2
\right)
\times Modifier
\right\rfloor
$$

这条公式可以分成三层理解：

1. Level、Attack/Defense 比值和 Move Power 决定基础伤害；
2. 本系加成、暴击和随机 Luck 对基础伤害进行放大或缩小；
3. 最后向下取整，因为 HP 和伤害都用整数表示。

Assignment 1 中所有 Pokémon 都是 Level 1，因此当前等级不会变化，但公式仍保留了 Level，
为后续加入升级系统留下了位置。

### 4.7 从对手 HP 中扣除伤害

命中后，程序把 Damage 从对手的 `current_hp` 中扣除，同时保证结果最低为 0。
这样界面不会显示 `-3 HP` 一类没有实际意义的负生命值。

---

## 5. 主程序和对战流程

### 5.1 创建 Trainer

程序首先询问 Trainer 名字。若用户直接按 Enter，没有提供名字，程序会使用 `Ash` 作为默认名字。

### 5.2 选择 Starter

程序列出三个编号：

- `0`：Bulbasaur；
- `1`：Charmander；
- `2`：Squirtle。

用户输入编号后，程序根据课件数据创建对应的 Pokémon，并通过 `add_pokemon()` 把它加入 Trainer
的队伍。如果输入不是有效整数或超出范围，程序会安全地默认选择编号 0，也就是 Bulbasaur。

### 5.3 创建敌方 Pokémon

为了测试战斗，程序从另外两只 Starter 中选择一只作为对手：

- 玩家选 Bulbasaur，对手是 Charmander；
- 玩家选 Charmander，对手是 Squirtle；
- 玩家选 Squirtle，对手是 Bulbasaur。

这个顺序由 Starter 列表中的下一个位置决定，目的只是稳定地创建一个不同的敌人，
并不表示课程要求了这组固定对战关系。

### 5.4 完成一场可交互战斗

课件只要求测试 `useMove()`，本程序在此基础上增加了一个完整的小型回合循环：

1. 显示双方当前 HP；
2. 显示玩家的 Move 和剩余 PP；
3. 用户输入要使用的 Move 编号；
4. 玩家攻击；如果敌人 HP 归零，玩家获胜；
5. 如果敌人仍存活，敌人使用第一个还有 PP 的 Move 反击；
6. 重复以上过程，直到一方 HP 归零。

如果用户输入了不存在的 Move 编号，程序会提示 `Invalid move.`，然后重新等待选择，
不会让程序直接崩溃。

### 5.5 为什么使用 `if __name__ == "__main__"`

主程序只在直接运行 `assignment_1.py` 时启动。如果其他文件只是导入其中的两个类，
程序不会突然询问名字或开始战斗。这符合第一份讲义介绍的 Python 主程序最佳实践，
也方便自动化测试只调用需要测试的类和方法。

---

## 6. 如何运行

在项目根目录执行：

```bash
conda run -n PyPro python assignment_1.py
```

如果已经激活 `PyPro` 环境，也可以执行：

```bash
python assignment_1.py
```

一次典型操作如下：

```text
Trainer name: Misty
Options:
0: Bulbasaur
1: Charmander
2: Squirtle
Choose starter: 2

Squirtle: 44 HP | Bulbasaur: 45 HP
0: tackle (PP: 35)
1: water gun (PP: 25)
Choose move: 1
```

因为命中、暴击和 Luck 都带有随机性，每次运行显示的具体伤害和战斗回合数可能不同。

---

## 7. 测试

项目中的 [`tests/test_assignments.py`](../tests/test_assignments.py) 对 Assignment 1
检查了以下关键行为：

- 命中后 PP 减少，且对手 HP 下降；
- 未命中时仍然减少 PP，但对手 HP 不变；
- Trainer 最多只能携带 6 只 Pokémon。

这些测试验证的是最容易出错的状态变化。代码中还直接检查了每只 Pokémon
最多 4 个 Move 且不能重名。

运行 Assignment 1 测试：

```bash
conda run -n PyPro python -m unittest \
  tests.test_assignments.Assignment1Tests -v
```

---

## 8. Assignment 1 没有包含的功能

下面这些功能没有出现在 Assignment 1 中，不应在本次汇报里误说成已经实现：

- Potion、Poké Ball、捕获和逃跑；
- Pokémon Center 和 Store；
- Type effectiveness，当前 `Effect` 固定为 1；
- 等级提升，当前 Level 固定为 1；
- 从 JSON 文件加载完整 Pokémon 数据；
- 对战统计、图表或机器学习推荐。

它们属于后续 Assignment。Assignment 1 的重点始终是：用类建立基础对象，并正确完成一次
Move 对对手状态的影响。
