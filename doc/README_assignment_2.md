# Assignment 2：Pokémon Game Engine

对应代码：[`assignment_2.py`](../assignment_2.py)

## 1. 作业要求

Assignment 2 在第一次作业的角色和攻击规则上继续扩展，目标是让程序具备完整的游戏流程：

1. 创建 Trainer，选择 Starter，并准备初始物品；
2. 实现 Story，让玩家可以探索、恢复、补充物品或退出；
3. 实现完整的野生 Pokémon 战斗；
4. 用 `main()` 把角色创建、Story 和 Battle 连在一起。

正式要求见 [`PyProDSE_4.pdf`](../Slides/PyProDSE_4.pdf) 第 3-10 页。

### 代码对应关系

| 课程要求 | 代码位置 |
| --- | --- |
| Trainer、Pokémon 和 Move | `PokemonTrainer`、`PokemonCharacter`、`MOVE_DATA` |
| 创建角色并选择 Starter | `create_character()` |
| Story 的四种操作 | `Story.play()` |
| Pokémon Center | `Story.pokemon_center()` |
| Pokémon Store | `Story.pokemon_store()` |
| 80% 概率遇到野生 Pokémon | `Story.explore()` |
| 完整回合制战斗 | `Battle.play()` |
| Potion、Poké Ball、换人和逃跑 | `Battle` 中对应的方法 |
| 创建角色后立即进入 Story | `main()` |

---

## 2. 从 Assignment 1 保留下来的内容

`PokemonCharacter` 仍然保存名字、类型、Level、BaseStats、Move 和当前 HP。
`useMove()` 也继续使用第一次作业的伤害公式：

- Physical Move 使用攻击方的 `attack` 和防守方的 `defense`；
- Special Move 的攻击和防御都使用 `special`；
- Move 可能未命中；
- 使用 Move 会消耗 PP；
- 本系 Move 有 1.5 倍加成；
- 暴击和 Luck 会让伤害出现变化；
- 对手 HP 最低为 0。

Assignment 2 还没有加入 Type effectiveness，因此伤害公式中的 `effect` 仍然固定为 1。

---

## 3. Pokémon 和 Move 数据

程序直接保存了课件中会用到的六只 Pokémon：

- Starter：Bulbasaur、Charmander、Squirtle；
- Wild Pokémon：Caterpie、Pidgey、Rattata。

Move 包括：

- 第一次作业已有的 `tackle`、`razor leaf`、`ember`、`water gun`；
- 本次新增的 `peck` 和 `twineedle`。

`create_pokemon()` 根据名字读取 Pokémon 资料，并为它创建自己的 Move 副本。这里同时增加了
`max_pp`：`pp` 记录当前还可以使用多少次，`max_pp` 记录恢复时应该回到的上限。

如果多只 Pokémon 共用同一份 Move，任何一只使用招式都会影响其他 Pokémon 的 PP。
分别复制以后，每只 Pokémon 的 PP 都独立变化。

---

## 4. 创建 Trainer

`create_character()` 先询问 Trainer 名字，再让玩家从三只 Starter 中选择一只。
如果名字为空，默认使用 `Ash`；如果 Starter 编号无效，默认选择 Bulbasaur。

新建的 `PokemonTrainer` 包含：

- 玩家名字；
- 以 Starter 开始的 `pokemon_list`；
- 当前出战的 `active_pokemon`；
- 10 个 Potion；
- 10 个 Poké Ball。

Trainer 最多携带 6 只 Pokémon。`add_pokemon()` 在队伍已满时返回 `False`，
因此捕获逻辑可以知道新 Pokémon 是否还能加入。

---

## 5. Story

创建角色以后，程序立即进入 `Story.play()`。Story 会一直循环，直到玩家主动选择 Exit。

| 操作 | 程序中的行为 |
| --- | --- |
| Explore | 以 80% 概率遇到 Caterpie、Pidgey 或 Rattata，并开始 Battle |
| Pokémon Center | 恢复队伍中所有 Pokémon 的 HP 和 PP |
| Pokémon Store | 把 Potion 和 Poké Ball 都补到 10 个 |
| Exit | 结束 Story 和整个程序 |

### 5.1 Explore

程序先生成一个随机数：

- 随机数小于 0.80：创建一只随机 Wild Pokémon，开始战斗；
- 随机数大于或等于 0.80：本次没有遇到 Pokémon，回到 Story。

如果玩家全队在战斗中倒下，`Battle.play()` 返回 `lost`。Story 收到这个结果后会自动进入
Pokémon Center，恢复全队，再继续游戏。

### 5.2 Pokémon Center

`PokemonCharacter.restore()` 把当前 HP 恢复到最大 HP，并把每个 Move 的 PP 恢复到 `max_pp`。
`pokemon_center()` 对队伍中的每只 Pokémon 都执行一次恢复。

### 5.3 Pokémon Store

Store 不做购买和货币计算，只按照课件要求把两种物品重新补到：

```text
Potion: 10
Poké Ball: 10
```

---

## 6. Battle

`Battle` 保存当前 Trainer 和本次遇到的对手。战斗开始后，每一轮先由玩家选择行动，
只要战斗尚未结束，敌方就会随机选择一个仍有 PP 的 Move 反击。

玩家有四种行动：

1. Attack；
2. Change Pokémon；
3. Use Item；
4. Run away。

### 6.1 Attack

程序显示当前 Pokémon 的 Move 和剩余 PP。玩家选中合法 Move 后调用 `useMove()`。

- 对手 HP 归零：战斗结束，返回 `win`；
- 对手仍有 HP：进入敌方回合；
- Move 编号无效或 PP 已用完：重新选择，本轮不会进入敌方攻击。

### 6.2 Change Pokémon

程序列出 Trainer 队伍中所有 Pokémon 及其当前 HP。玩家不能选择已经倒下的 Pokémon，
也不能输入不存在的编号。选择成功后，`active_pokemon` 指向新的出战 Pokémon，
随后敌方进行一次攻击。

如果当前 Pokémon 被敌方打倒，程序会要求玩家换成另一只仍有 HP 的 Pokémon。

### 6.3 Potion

Potion 只能在 Battle 中使用。使用成功时：

- 当前 Pokémon 恢复 20 HP；
- 恢复后的 HP 不会超过最大 HP；
- Potion 数量减 1；
- 随后敌方攻击。

如果 Potion 已用完，或者当前 Pokémon 已经是满 HP，本次使用失败，物品不会减少。

### 6.4 Poké Ball

Poké Ball 只能在 Battle 中使用，并且 Trainer 队伍必须还有空位。每次投掷都会先消耗一个
Poké Ball，然后按照课件公式计算捕获概率：

$$
CatchProbability =
1 -
\frac{CurrentOpponentHP}{MaximumOpponentHP}
$$

对手 HP 越低，捕获概率越高。对手满 HP 时概率为 0，对手接近 0 HP 时概率接近 1。

捕获成功后：

- 对手直接加入 Trainer 的 `pokemon_list`；
- 战斗返回 `caught`；
- 被捕获 Pokémon 保留当时的 HP 和 PP。

程序加入的是正在战斗的同一个 Pokémon 对象，所以不需要重新复制状态。

### 6.5 Run away

逃跑成功率固定为 60%：

- 成功：战斗返回 `escaped`，立即回到 Story；
- 失败：战斗继续，敌方进行一次攻击。

### 6.6 战斗怎样结束

| 结束原因 | 返回结果 | 后续流程 |
| --- | --- | --- |
| 对手 HP 归零 | `win` | 回到 Story |
| 捕获成功 | `caught` | 回到 Story |
| 逃跑成功 | `escaped` | 回到 Story |
| Trainer 全队倒下 | `lost` | 先去 Pokémon Center，再回到 Story |

---

## 7. 主程序

`main()` 只做两件事：

```text
create_character()
        ↓
Story(...).play()
```

角色创建完成以后没有额外菜单或暂停，Story 会立即开始，这与课件要求一致。

---

## 8. 如何运行

在项目根目录执行：

```bash
conda run -n PyPro python assignment_2.py
```

如果已经激活 `PyPro` 环境：

```bash
python assignment_2.py
```

程序使用 Python 标准库 `math` 和 `random`，不需要单独安装第三方依赖。

---

## 9. 测试

[`tests/test_assignments.py`](../tests/test_assignments.py) 中的 Assignment 2 测试覆盖：

- Potion 恢复 20 HP，并消耗一个物品；
- Poké Ball 捕获成功后保留对手当前 HP 和 PP；
- Pokémon Store 把两种物品补到 10 个；
- Pokémon Center 恢复 HP 和 PP；
- 逃跑概率的 60% 边界；
- 换 Pokémon 和敌方随机攻击；
- `main()` 创建角色后立即启动 Story。

运行测试：

```bash
conda run -n PyPro python -m unittest \
  tests.test_assignments.Assignment2Tests -v
```

---

## 10. Assignment 2 没有包含的功能

- 从 JSON 文件加载完整 Pokémon 数据；
- Type effectiveness；
- 随机对战统计和结果图；
- Pokémon Level 对属性的影响；
- 机器学习推荐。

这些内容从 Assignment 3 开始逐步加入。
