# PyProDSE Pokemon 五次课程作业

本项目根据课程 **Python Programming for Data Science and Engineering** 的 10 份幻灯片，实现了 5 次递进式 Pokemon 作业。每次作业对应一个独立 Python 文件，可以单独运行、演示和测试。

完整的幻灯片要求摘录见 [COURSE_ASSIGNMENTS.md](COURSE_ASSIGNMENTS.md)。各作业的要求、代码流程和输出说明见：

- [Assignment 1 README](doc/README_assignment_1.md)
- [Assignment 2 README](doc/README_assignment_2.md)
- [Assignment 3 README](doc/README_assignment_3.md)
- [Assignment 4 README](doc/README_assignment_4.md)
- [Assignment 5 README](doc/README_assignment_5.md)

本 README 主要用于配置 `PyPro` Conda 环境、运行程序和了解整个项目。

## 1. 当前完成状态

| 作业 | 文件 | 状态 | 主要产出 |
|---|---|---|---|
| Assignment 1 | `assignment_1.py` | 已完成并测试 | Pokemon/Trainer 类、Move、基础战斗 |
| Assignment 2 | `assignment_2.py` | 已完成并测试 | Story、Battle、道具、捕获、逃跑、Pokemon Center/Store |
| Assignment 3 | `assignment_3.py` | 已完成并测试 | JSON、Type effectiveness、225,000 条对战记录、4 张图 |
| Assignment 4 | `assignment_4.py` | 已完成并测试 | DataFrame、Level/ActStats、Battle/Turn CSV、2 张图 |
| Assignment 5 | `assignment_5.py` | 已完成并测试 | ML 数据集、训练验证、模型保存、Pokemon 推荐器 |

统一自动化测试共 12 项，当前全部通过。

Moodle 提供的 `pokemons.json`、`moves.json` 和 `type_effectiveness.json` 已于 2026-07-16 放入 `data/`。三个程序均已成功读取正式数据，共识别 151 个 Pokemon、99 个 `power` 非空的可用 Move，以及 225 条 Type effectiveness。Assignment 3 已整理成只接受正式数据的提交版；数据缺失时会直接报错，不会静默使用演示数据。

## 2. 项目文件

```text
PyPro/
├── assignment_1.py              # 作业 1：类与基础战斗
├── assignment_2.py              # 作业 2：完整游戏引擎
├── assignment_3.py              # 作业 3：JSON、随机仿真和难度分析
├── assignment_4.py              # 作业 4：Pandas、Level 和逐回合分析
├── assignment_5.py              # 作业 5：机器学习推荐系统
├── tests/
│   └── test_assignments.py       # 统一自动化测试
├── data/                         # Moodle 提供的三个 JSON Lines 数据文件
├── doc/                          # 每次 Assignment 的独立 README
├── outputs/                      # 运行后生成的数据、图和模型（Git 忽略）
├── Slides/                       # 原课程幻灯片
├── COURSE_ASSIGNMENTS.md         # 幻灯片要求详细整理
├── environment.yml               # Conda 环境定义
├── requirements.txt              # 五次作业共用的 pip 依赖
├── requirements_assignment_3.txt # Assignment 3 最小依赖
├── requirements_assignment_4.txt # Assignment 4 最小依赖
├── requirements_assignment_5.txt # Assignment 5 最小依赖
└── README.md                      # 本文档
```

## 3. 环境配置

推荐使用 Conda 和 Python 3.12。以下命令需要在项目根目录，也就是包含
`environment.yml` 和 `assignment_1.py` 的目录中执行。

### 3.1 第一次创建环境

先安装 Miniconda 或 Anaconda，然后打开终端：

```bash
cd /path/to/PyPro
conda env create -f environment.yml
conda activate PyPro
python --version
```

`environment.yml` 会创建名为 `PyPro` 的环境，并安装五次作业需要的全部第三方包：

- NumPy
- Pandas
- Matplotlib
- scikit-learn
- joblib

Assignment 1 和 2 只使用 Python 标准库；上面的第三方包用于 Assignment 3-5 和统一测试。

### 3.2 已经存在 `PyPro` 环境

如果电脑中已经有同名环境，可以用项目中的配置补齐或更新依赖：

```bash
conda env update -n PyPro -f environment.yml
conda activate PyPro
```

### 3.3 使用 requirements.txt 创建环境

如果不想让 Conda 安装第三方包，也可以只用 Conda 创建 Python 环境，再通过 pip 安装：

```bash
conda create -n PyPro python=3.12 pip -y
conda activate PyPro
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

请使用 `python -m pip`，这样依赖会安装到当前激活的 `PyPro` 环境，而不是系统 Python。

### 3.4 检查是否安装成功

确认当前解释器来自 `PyPro`：

```bash
python -c "import sys; print(sys.executable); print(sys.version)"
```

检查第三方包：

```bash
python -c "import numpy, pandas, matplotlib, sklearn, joblib; print('Dependencies OK')"
```

最后运行统一测试：

```bash
python -m unittest discover -s tests -v
```

正常结果应为：

```text
Ran 12 tests
OK
```

### 3.5 VS Code 解释器

在 VS Code 中按 `Command Palette -> Python: Select Interpreter`，选择名称为 `PyPro`
的 Conda 环境。也可以先在终端执行：

```bash
conda activate PyPro
python -c "import sys; print(sys.executable)"
```

再将输出的解释器路径选入 VS Code。

### 3.6 常见问题

#### `ModuleNotFoundError`

通常是终端或编辑器没有使用 `PyPro`：

```bash
conda activate PyPro
python -m pip install -r requirements.txt
```

#### 找不到 `data/*.json`

请从项目根目录运行程序，并确认转发的项目中保留了：

```text
data/pokemons.json
data/moves.json
data/type_effectiveness.json
```

#### Conda 下载速度慢或找不到包

环境文件已经指定 `conda-forge`。可以先更新 Conda，再重新执行创建或更新命令：

```bash
conda update -n base conda
conda env update -n PyPro -f environment.yml
```

### 3.7 转发给同学

同学需要完整运行项目时，请至少保留：

```text
assignment_1.py ... assignment_5.py
data/
tests/
environment.yml
requirements.txt
requirements_assignment_3.txt
requirements_assignment_4.txt
requirements_assignment_5.txt
README.md
doc/
```

`requirements.txt` 用于一次安装五份作业的全部依赖；三个
`requirements_assignment_*.txt` 用于单独提交 Assignment 3、4、5。

`outputs/` 可以不转发，让同学重新运行程序生成；如果希望对方直接查看正式数据、图片和模型，
则应一起保留。Assignment 5 的 `training_dataset.csv` 较大，发送前请先确认文件大小。

## 4. Moodle 数据文件

Moodle 的 Additional Materials & Links 提供以下三个文件，当前已经放置完成：

```text
data/
├── pokemons.json
├── moves.json
└── type_effectiveness.json
```

当前程序按 JSON Lines/JSONL 格式读取：每一行必须是一个完整的 JSON 对象。
请直接保留项目中 `data/` 目录的原始文件，不要把它们改成一个完整 JSON 数组。

加载规则与幻灯片一致：

- Pokemon 初始 Level 设为 1。
- 排除 `power = null` 的 Move。
- 忽略 Move 中的 `effect`、`effects`、`changes` 字段。
- Pokemon 可以使用与自身 Type 相同的 Move，也可以使用 `normal` Move。
- 程序启动时为每只 Pokemon 随机分配 2 个合法且不重复的 Move；本次运行期间保持不变。
- 防守方有两个 Type 时，Type effectiveness 连乘。

Assignment 3 直接读取 Moodle 正式数据；Assignment 4-5 当前默认同样读取 `data/`。

当前验证输出为：

```text
Pokemon: 151
Usable moves: 99
Type-effectiveness relations: 225
```

## 5. 快速运行

在项目根目录执行：

```bash
conda activate PyPro

python assignment_1.py
python assignment_2.py
python assignment_3.py
python assignment_4.py
python assignment_5.py
```

建议先运行 Assignment 1、2 或统一测试确认环境。Assignment 3-5 会执行大规模仿真，
并覆盖 `outputs/assignment_3`、`outputs/assignment_4` 或 `outputs/assignment_5`
中的同名输出文件。

Assignment 1 不需要任何命令行参数，直接运行便会按照课件要求询问 Trainer 名字、Starter 和 Move：

```bash
python assignment_1.py
```

Assignment 2 同样不需要命令行参数，直接运行便会创建角色并立即进入 Story：

```bash
python assignment_2.py
```

## 6. Assignment 1：Pokemon 类与基础战斗

### 6.1 作业目标

建立 Pokemon 游戏最基本的对象和战斗机制：

- `PokemonTrainer` 类；
- `PokemonCharacter` 类；
- Move 数据；
- 课件指定的 `useMove(move, opponent)` 战斗方法；
- 创建 Trainer、Starter 和敌方 Pokemon 的主程序。

### 6.2 核心类

Move 使用与课件示例一致的字典保存：

- `name`
- `type`
- `category`
- `power`
- `accuracy`
- `pp`

`PokemonCharacter` 保存：

- Name、Level、Types；
- BaseStats；
- 最多 4 个且不重复的 Move；
- 当前 HP；
- `useMove()` 攻击方法。

`PokemonTrainer` 保存名字、最多 6 只 Pokemon 和初始为空的物品列表。

### 6.3 战斗实现逻辑

一次攻击的流程为：

1. 检查 Move 索引与剩余 PP。
2. 使用 Move 后立即减少 1 PP，包括未命中的情况。
3. 产生随机数并与 `accuracy` 比较。
4. 根据 Physical/Special 选择对应的 Attack 和 Defense。
5. 计算 STAB、Critical 和 Luck。
6. 使用课程公式计算 Damage。
7. 扣除敌方 HP，并限制最低 HP 为 0。

伤害公式：

$$
Damage = \left\lfloor
\left(
\frac{2L+10}{250}\frac{Attack}{Defense}Power+2
\right)Modifier
\right\rfloor
$$

Assignment 1 中：

$$
Modifier = Stability \times 1 \times Critical \times Luck
$$

- Move Type 属于 Pokemon Types 时，`Stability = 1.5`，否则为 1。
- `random < speed / 512` 时 Critical 为 2，否则为 1。
- Luck 在 `[0.85, 1)` 中随机生成。
- Type effectiveness 在 Assignment 3 才加入，因此本次固定为 1。

### 6.4 运行方法

```bash
# 最终提交入口：询问 Trainer、Starter 和 Move，并完成战斗测试
python assignment_1.py
```

Assignment 1 的自动化验证位于 `tests/test_assignments.py`，不在提交入口中增加额外运行模式。

### 6.5 PPT 可讲内容

- 为什么使用类表示 Trainer 和 Pokemon，并使用字典表示 Move。
- Move 的 PP 会随着使用次数减少。
- Physical 和 Special 攻击使用不同 Stats。
- 随机命中、Critical 和 Luck 使同一场战斗具有不确定性。
- 展示一次完整终端对战截图和伤害公式。

## 7. Assignment 2：完整 Game Engine

### 7.1 作业目标

在 Assignment 1 上增加 Story 和完整 Battle，使程序成为可玩的终端游戏。

### 7.2 Story 状态

`Story` 类提供四个动作：

- Explore：按照给定概率遭遇随机野生 Pokemon。
- Pokemon Center：恢复队伍中所有 Pokemon 的 HP 和 PP。
- Pokemon Store：把 Potion 和 Pokeball 补充到各 10 个。
- Exit：退出交互循环。

### 7.3 Battle 动作

`Battle` 类实现：

- Attack：选择 active Pokemon 的 Move。
- Change Pokemon：只能切换到未倒下的 Pokemon。
- Use Potion：恢复 20 HP，不能超过最大 HP。
- Throw Pokeball：按当前敌方 HP 计算捕获概率。
- Run away：成功概率 60%。
- Enemy turn：敌方随机选择有 PP 的 Move。

捕获公式：

$$
P_{catch}=1-\frac{HP_{current}}{HP_{maximum}}
$$

因此敌方满血时捕获率为 0，HP 越低越容易捕获，HP 为 0 时捕获率为 1。

### 7.4 战斗结束逻辑

- 敌方 HP 为 0：`win`。
- 捕获成功：`caught`，保留敌方当前 HP 和 PP。
- 逃跑成功：`escaped`。
- 玩家全部 Pokemon 倒下：`lost`，随后 Story 将队伍送回 Pokemon Center。

### 7.5 运行方法

```bash
python assignment_2.py
```

提交入口不包含自动演示、命令行模式或内置自测；自动化验证位于
`tests/test_assignments.py`。

### 7.6 PPT 可讲内容

- 展示 Story 和 Battle 两层状态结构。
- 解释为什么把每个动作封装成一个方法。
- 展示 Potion、Pokeball 和逃跑概率的处理。
- 展示“玩家动作 -> 判断结束 -> 敌方动作 -> 判断结束”的回合流程。

## 8. Assignment 3：数据驱动随机战斗与难度分析

### 8.1 作业目标

- 从 JSON 加载 Pokemon、Move 和 Type effectiveness。
- 在伤害中加入 Type effectiveness。
- 建立全自动 Random Battle Mode。
- 保存数据并分析适合不同熟练度玩家的敌人。

### 8.2 数据结构

`load_game_data()` 返回：

- 以 Pokemon 名称为 Key 的字典；
- 以 Move 名称为 Key 的字典；
- 以 `(attack_type, defend_type)` 为 Key 的 effectiveness 字典。

这种结构让战斗中按名称和类型查找数据的复杂度接近常数时间。

### 8.3 Type effectiveness

最终 Modifier 为：

$$
Modifier = STAB \times Effect \times Critical \times Luck
$$

当防守方有多个 Type 时：

$$
Effect=\prod_i Effectiveness(MoveType, DefenderType_i)
$$

例如 Electric 对 Water/Flying 为 `2 x 2 = 4`；Electric 对 Ground 为 0，伤害也为 0。

### 8.4 Random Battle Mode

- 自动 Explore，遭遇概率 100%。
- 双方只使用随机 Move。
- 不使用物品、不换 Pokemon、不逃跑。
- 不计算 PP。
- 每场结束后等价于进入 Pokemon Center，下一场从满 HP 开始。
- 对 Bulbasaur、Charmander、Squirtle 分别运行相同规模的实验。

保存字段：

- Starter、Game、Battle；
- Enemy；
- Win/Lose；
- Turns；
- 战后剩余 HP 百分比。

### 8.5 输出文件

默认写入 `outputs/assignment_3/`：

- `battle_statistics.pickle`
- `cumulative_victories.png`
- `enemy_difficulty_bulbasaur.png`
- `enemy_difficulty_charmander.png`
- `enemy_difficulty_squirtle.png`

图表采用课件给出的两类分析：累计胜场曲线，以及每个 Starter 面对全部 Pokemon 时的胜率与剩余 HP 均值/标准差。敌方难度图使用绿色星号标记 Novice 候选、紫色菱形标记 Skilled 候选。

### 8.6 运行方法

```bash
# 直接运行就是正式提交规模：每个 Starter 500 games x 150 battles
python assignment_3.py
```

VS Code 已固定使用 `PyPro` Conda 解释器。打开 `assignment_3.py` 后点击右上角 **Run Python File** 即等价于第一条命令，会直接读取 `data/`、运行 225,000 场战斗并覆盖生成正式提交结果。

完整模式总战斗数为：

```text
3 starters x 500 games x 150 battles = 225,000 battles
```

提交时同时包含 `requirements_assignment_3.txt`，其中只列出本作业使用的
`matplotlib` 和 `numpy`。

### 8.7 PPT 可讲内容

- 从硬编码数据过渡到 JSON 数据驱动设计。
- 双 Type effectiveness 的连乘逻辑。
- 为什么 Random Battle Mode 可以估计难度。
- 用胜率、剩余 HP 和回合数定义 Novice/Skilled 难度。
- PPT 中优先展示累计胜场和对应 Starter 的 `enemy_difficulty_*.png`。

## 9. Assignment 4：Pandas、Level 与逐回合分析

### 9.1 作业目标

- Pokemon、Move 和 Type effectiveness 全部转换为 DataFrame。
- Starter 与敌方 Pokemon 的 Level 随机取 1-20。
- 按 Level 计算 ActStats。
- 使用 Pandas 保存 Battle 和每一回合数据。
- 从逐回合数据生成更细致的分析图。

### 9.2 ActStats

HP：

$$
ActHP=\left\lfloor\frac{2\times BaseHP\times Level}{100}\right\rfloor+Level+10
$$

其他 Stats：

$$
ActStat=\left\lfloor\frac{2\times BaseStat\times Level}{100}\right\rfloor+5
$$

战斗和伤害计算只使用 ActStats，不再直接使用 BaseStats。

### 9.3 两级数据表

Battle-level 表每场一行：

- Game、Battle；
- Starter、Player Level；
- Enemy、Enemy Level、Enemy Type；
- Win、Turns、Residual HP。

Turn-level 表每回合一行：

- Player 当前 HP 和百分比；
- Player 选择的 Move 和造成的 Damage；
- Enemy 选择的 Move 和造成的 Damage；
- 对应 Game、Battle、Level 信息。

分成两张表的原因是：一场 Battle 包含多个 Turn，两者是典型的一对多关系。

### 9.4 输出文件

默认写入 `outputs/assignment_4/`：

- 三个原始 DataFrame CSV；
- `battle_statistics.csv`；
- `turn_statistics.csv`；
- `hp_over_turns.png`：平均 HP 曲线和标准差；
- `win_rate_level_type_heatmap.png`：敌方 Level/Type 与胜率热力图。

### 9.5 运行方法

```bash
# 直接运行正式规模：1000 games x 150 battles
python assignment_4.py
```

提交入口不包含 demo 数据、命令行模式或内置自测。提交时同时包含
`requirements_assignment_4.txt`，其中只列出 `matplotlib`、`numpy` 和 `pandas`。

### 9.6 PPT 可讲内容

- DataFrame 相比普通字典更适合筛选、分组、聚合和保存。
- 为什么需要 Battle-level 与 Turn-level 两张表。
- Level 如何改变 ActStats，进而影响 Damage 和 Win Rate。
- 用 HP 曲线解释战斗过程，用热力图解释 Level 与 Type 的共同作用。

## 10. Assignment 5：机器学习 Pokemon Recommender

### 10.1 作业目标

- 从所有 Pokemon 中随机选择 Player Pokemon，而不再局限于三只 Starter。
- 生成足够大的 Battle 数据集。
- 训练能够预测胜率的分类模型。
- 用独立测试集验证模型。
- 将模型加入游戏，在战斗前推荐 Pokemon 或建议逃跑。

### 10.2 数据集特征

每场战斗是一条样本，目标 `win` 为 0 或 1。

数值特征：

- Player 的 HP、Attack、Defense、Speed、Special；
- Enemy 的 HP、Attack、Defense、Speed、Special。

类别特征：

- Player Type 1、Type 2；
- Enemy Type 1、Type 2。

单 Type Pokemon 的第二个 Type 记为 `none`。

### 10.3 模型 Pipeline

模型采用一个完整的 scikit-learn Pipeline：

1. 数值特征用 `StandardScaler` 标准化。
2. Type 特征用 `OneHotEncoder(handle_unknown="ignore")` 编码。
3. 使用 Logistic Regression 分类。

选择 Logistic Regression 的原因：

- 能直接输出胜率 `predict_proba()`；
- 训练速度快，适合幻灯片建议的 500,000 条样本；
- Pipeline 可以保证离线训练和游戏内预测使用完全相同的预处理；
- 模型较容易解释，适合课程汇报。

### 10.4 训练与验证

- 数据按 75%/25% 分成训练集和测试集。
- 使用 `stratify` 保持两部分的胜负比例一致。
- 输出 Accuracy、ROC-AUC、Confusion Matrix 和 ROC Curve。
- 模型通过 joblib 保存，游戏不需要每次启动都重新训练。

正式运行使用 500,000 条 Moodle 数据仿真样本，本次验证结果为：

- Accuracy：0.874
- ROC-AUC：0.945

指标会随随机生成的训练数据略有变化。

### 10.5 推荐逻辑

在战斗开始时：

1. 对 Trainer 列表中的每只 Pokemon 和当前 Enemy 组合成特征。
2. 调用同一个 Pipeline 预测每只 Pokemon 的胜率。
3. 按预测胜率从高到低排序。
4. 如果最高胜率不超过 50%，建议 `run_away`。
5. 否则推荐最高胜率的 Pokemon 作为 Active Pokemon。

返回结果同时保留全部候选的概率排名，便于在游戏界面显示。

### 10.6 输出文件

默认写入 `outputs/assignment_5/`：

- `training_dataset.csv`
- `pokemon_recommender.joblib`
- `model_validation.png`

### 10.7 运行方法

```bash
# 直接运行正式规模：1000 games x 500 battles = 500,000 samples
python assignment_5.py
```

提交入口不包含 demo 数据、命令行模式、内置自测或 optional 游戏扩展。
提交时同时包含 `requirements_assignment_5.txt`。

### 10.8 PPT 可讲内容

- 展示一行训练样本，解释 Feature、Sample 和 Target。
- 展示类别 Type 的 One-Hot Encoding。
- 展示训练/测试分割与 Pipeline。
- 展示 Confusion Matrix 和 ROC Curve。
- 现场演示推荐结果：Enemy、候选 Pokemon、各自胜率、最终选择。
- 强调 50% 阈值来自幻灯片的 chance level。

## 11. 自动化测试

统一运行：

```bash
conda activate PyPro
python -m unittest discover -s tests -v
```

当前结果：

```text
Ran 12 tests
OK
```

覆盖范围：

- Assignment 1：Damage、HP、PP、Trainer 最多 6 只 Pokemon。
- Assignment 2：Potion、捕获、Pokemon Center、换人和敌方随机攻击。
- Assignment 3：双 Type effectiveness、合法随机 Move、仿真记录数、Pickle 和图表生成。
- Assignment 4：ActStats 公式、DataFrame、Battle/Turn 数据和全部图表。
- Assignment 5：数据集、训练验证、ROC-AUC、推荐结果、模型保存与重新加载。

还可以做全部文件的语法检查：

```bash
python -m py_compile assignment_1.py assignment_2.py assignment_3.py assignment_4.py assignment_5.py
```

## 12. 正式提交前检查清单

- [x] 从 Moodle 下载三个正式 JSON，放到 `data/`。
- [x] 直接运行 Assignment 3 和 Assignment 4 正式规模。
- [x] 直接运行 Assignment 5 正式规模并训练推荐模型。
- [x] 确认 Assignment 3 直接读取 Moodle 正式数据。
- [x] 检查 Pickle 样本数为 225,000。
- [ ] 打开所有 PNG，确认标题、坐标轴、图例和文字可读。
- [ ] 为每次 Assignment 保存一份最终运行日志和结果目录。
- [ ] 随 Assignment 3 上传 `requirements_assignment_3.txt`。
- [ ] 随 Assignment 4 上传 `requirements_assignment_4.txt`。
- [ ] 随 Assignment 5 上传 `requirements_assignment_5.txt`。
- [ ] 在 Moodle 提交五次作业后，再与教师确认 Final exam 日期。

大规模模式会生成较多数据，尤其 Assignment 4 的逐回合表和 Assignment 5 的 500,000 条训练样本。建议运行前确认磁盘空间。

## 13. 最终汇报 PPT 建议结构

课程要求每次 Assignment 最多 1-2 页，可以使用以下 10 页结构：

1. 标题页：姓名、导师、PhD cycle、课程名。
2. Assignment 1：类结构 + Damage 公式 + 终端战斗截图。
3. Assignment 2：Story/Battle 流程 + 道具/捕获逻辑。
4. Assignment 3：JSON 数据流 + Type effectiveness。
5. Assignment 3：累计胜场或敌方难度分析图。
6. Assignment 4：DataFrame 和 Battle/Turn 两级数据设计。
7. Assignment 4：HP 曲线或 Level/Type 热力图。
8. Assignment 5：Dataset、One-Hot Encoding、训练 Pipeline。
9. Assignment 5：Confusion Matrix/ROC + 推荐示例。
10. 自己的 PhD 研究：约 10 行介绍、1 张研究图、Python 的具体作用。

汇报时建议始终采用“问题 -> 设计选择 -> 实现 -> 结果 -> 下一次作业如何扩展”的叙事方式。五次作业的主线非常清晰：

```text
面向对象战斗
    -> 可玩的游戏引擎
    -> 数据驱动难度分析
    -> Pandas 细粒度统计
    -> 机器学习决策支持
```
