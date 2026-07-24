# Assignment 5：Pokémon Recommender System

对应代码：[`assignment_5.py`](../assignment_5.py)

## 1. 作业要求

Assignment 5 使用前一次作业的随机对战生成训练数据，再训练一个预测胜率的机器学习模型。
模型最后用于比较 Trainer 队伍中的 Pokémon，并给出出战或逃跑建议。

主要任务是：

1. 从全部 Pokémon 中随机选择玩家，收集足够大的对战数据集；
2. 选择分类模型，离线训练并验证；
3. 把 Pokémon 类型转换成模型能够处理的数值特征；
4. 保存训练好的模型和验证结果；
5. 用模型预测队伍中每只 Pokémon 对当前敌人的胜率；
6. 最高胜率不超过 50% 时建议逃跑，否则推荐胜率最高的 Pokémon。

正式要求见 [`PyProDSE_10.pdf`](../Slides/PyProDSE_10.pdf) 第 2-6 页。

### 代码对应关系

| 课程要求 | 代码位置 |
| --- | --- |
| 加载 Pokémon、Move 和克制数据 | `load_data()` |
| 从全部 Pokémon 生成训练样本 | `collect_dataset()` |
| 构造数值和类型特征 | `feature_row()`、`type_columns()` |
| 数值标准化和类型 One-Hot Encoding | `build_model()` |
| 模型训练和验证 | `train_and_validate()` |
| Confusion Matrix 和 ROC Curve | `plot_validation()` |
| Pokémon 推荐与逃跑判断 | `recommend_pokemon()` |
| 保存数据、模型和图片 | `run_experiment()` |

---

## 2. 对战规则

Assignment 5 继续使用 Assignment 4 的核心规则：

- Level 在 1 到 20 之间；
- 根据 BaseStats 和 Level 计算 ActStats；
- Physical 和 Special Move 使用不同属性；
- Type effectiveness 对双类型逐项相乘；
- STAB、暴击、Luck 和命中率进入伤害计算；
- 双方每回合随机选择一个 Move；
- Random Battle Mode 不使用 PP。

每只 Pokémon 仍然得到两个合法的随机 Move：Move 必须是 Normal，或者与 Pokémon
自身类型相同。

---

## 3. 训练数据怎样生成

正式规模为：

```text
NGAMES = 1000
NBATTLES = 500
```

### 3.1 玩家

Assignment 4 的玩家只可能是 Bulbasaur、Charmander 或 Squirtle。本次作业改为从
`pokemons.json` 的全部 151 只 Pokémon 中随机选择。

每局开始时：

- 随机选择一只玩家 Pokémon；
- 随机分配 1 到 20 级。

同一局的 500 场战斗使用相同的玩家 Pokémon 和 Level。

### 3.2 敌人

每场战斗都会：

- 从全部 Pokémon 中随机选择敌人；
- 为敌人随机分配 1 到 20 级；
- 让双方从满 HP 开始自动战斗。

正式运行最终得到：

```text
1000 Games × 500 Battles = 500,000 Samples
```

一场 Battle 对应机器学习数据集中的一个 Sample。

---

## 4. 特征和标签

模型的任务是根据战斗开始前双方的信息预测玩家是否会获胜。

### 4.1 数值特征

玩家和敌人各有五个 ActStats：

| 玩家 | 敌人 |
| --- | --- |
| `player_hp` | `enemy_hp` |
| `player_attack` | `enemy_attack` |
| `player_defense` | `enemy_defense` |
| `player_speed` | `enemy_speed` |
| `player_special` | `enemy_special` |

共 10 个数值特征。

### 4.2 类型特征

为了让单双类型 Pokémon 使用同一组列，`type_columns()` 把类型拆成：

- `player_type_1`
- `player_type_2`
- `enemy_type_1`
- `enemy_type_2`

单类型 Pokémon 的第二类型写为 `none`。

### 4.3 其他记录

CSV 还保留：

- `game`
- `battle`
- `player_name`
- `enemy_name`

这些字段方便检查样本来源，但不进入模型特征。

### 4.4 标签

`win` 是模型要预测的目标：

- 玩家获胜：`win = 1`；
- 玩家失败：`win = 0`。

当前正式数据集有 500,000 条记录，玩家胜率约为 54.09%。

---

## 5. 模型 Pipeline

`build_model()` 把数据预处理和分类器放在一个 Scikit-learn Pipeline 中。
训练和预测时都经过同一套转换，避免手动处理新数据时遗漏步骤。

### 5.1 数值标准化

10 个 ActStats 使用 `StandardScaler`。它会根据训练集计算均值和标准差，
把不同量级的数值调整到相近尺度。

### 5.2 类型 One-Hot Encoding

4 个类型字段使用 `OneHotEncoder`。例如 Fire、Water 和 Grass 会转换成不同的 0/1 列，
而不是给它们随意编号。

`handle_unknown="ignore"` 允许预测数据中出现训练集未见过的类别，而不会直接报错。

### 5.3 Logistic Regression

分类器使用 `LogisticRegression(max_iter=2000)`。它输出的 `predict_proba()` 结果
可以直接解释成预测获胜概率，适合后面的 Pokémon 排名和 50% 阈值判断。

---

## 6. 训练和验证

`train_and_validate()` 按以下方式划分数据：

- 75% Training set；
- 25% Test set；
- `random_state = 41`，固定划分结果；
- `stratify=win`，让训练集和测试集保持相近的胜负比例。

模型只在 Training set 上拟合。Test set 用来计算：

- Accuracy：分类结果中有多少比例正确；
- ROC-AUC：模型把胜利样本排在失败样本之前的整体能力。

当前保存模型在正式 500,000 条数据上的验证结果为：

```text
Accuracy: 0.8722
ROC-AUC:  0.9447
```

这些数值对应当前生成的 `outputs/assignment_5/training_dataset.csv`
和 `outputs/assignment_5/pokemon_recommender.joblib`。
重新生成随机对战数据后，结果可能略有变化。

---

## 7. 验证图

`outputs/assignment_5/model_validation.png` 包含两部分。

### 7.1 Confusion Matrix

Confusion Matrix 把测试集结果分成：

- 实际失败，预测失败；
- 实际失败，预测胜利；
- 实际胜利，预测失败；
- 实际胜利，预测胜利。

它可以看出模型的错误来自哪一类，而不只是给出一个总 Accuracy。

### 7.2 ROC Curve

ROC Curve 展示不同分类阈值下 True Positive Rate 和 False Positive Rate 的变化。
灰色对角线代表随机判断，曲线越靠近左上角越好。

图例中的 AUC 与终端输出的 ROC-AUC 相同。当前图中的 AUC 约为 0.945。

---

## 8. Recommender 怎样工作

`recommend_pokemon()` 接收：

- 已训练模型；
- Trainer 当前可以选择的 Pokémon；
- 即将面对的敌人。

程序为每个候选 Pokémon 构造一行与训练数据相同的特征，再调用 `predict_proba()` 得到胜率。
所有候选按照胜率从高到低排序。

### 8.1 推荐 Pokémon

如果最高预测胜率大于 50%，返回：

```text
action = choose_pokemon
recommended_pokemon = 最高胜率的 Pokémon
best_probability = 它的预测胜率
ranking = 全部候选的排名
```

### 8.2 建议逃跑

如果连队伍中最好的 Pokémon 都只有 50% 或更低的预测胜率，返回：

```text
action = run_away
best_probability = 队伍中的最高预测胜率
ranking = 全部候选的排名
```

判断条件使用 `<= 0.50`，所以刚好 50% 时也会建议逃跑。

### 8.3 当前程序中的演示

模型训练完成后，`run_experiment()` 会：

1. 从全部 Pokémon 中随机抽取 6 只组成示例队伍；
2. 为队伍成员随机分配 Level；
3. 随机创建一个敌人；
4. 运行推荐器；
5. 在终端显示推荐 Pokémon 或 Run away。

这部分完成了模型调用和推荐规则，但没有把推荐菜单接回 Assignment 2 的交互式 Story/Battle
界面。当前形式是一次可运行的推荐演示。

---

## 9. 输出文件

正式运行后的 `outputs/assignment_5` 包含：

| 文件 | 内容 |
| --- | --- |
| `training_dataset.csv` | 500,000 条训练和验证样本 |
| `pokemon_recommender.joblib` | 包含预处理和分类器的完整 Pipeline |
| `model_validation.png` | Confusion Matrix 和 ROC Curve |

Joblib 文件可以直接重新加载：

```python
import joblib

model = joblib.load("outputs/assignment_5/pokemon_recommender.joblib")
```

因为标准化和 One-Hot Encoding 已经包含在 Pipeline 中，加载后不需要单独恢复预处理器。

---

## 10. 如何运行

完整规模：

```bash
conda run -n PyPro python assignment_5.py
```

程序会重新生成 500,000 条样本并覆盖 Assignment 5 的三个输出文件。
正式规模需要一定运行时间和磁盘空间。

依赖文件为 [`requirements_assignment_5.txt`](../requirements_assignment_5.txt)：

```text
joblib>=1.3
matplotlib>=3.8
pandas>=2.1
scikit-learn>=1.4
```

---

## 11. 测试

Assignment 5 的自动化测试使用较小规模的数据检查：

- 生成的数据行数是否正确；
- ROC-AUC 是否至少优于随机水平；
- 推荐结果是否为 `choose_pokemon` 或 `run_away`；
- CSV、Joblib 模型和验证图是否保存；
- 保存后的模型能否重新加载并调用 `predict_proba()`。

运行测试：

```bash
conda run -n PyPro python -m unittest \
  tests.test_assignments.Assignment5Tests -v
```

---

## 12. Assignment 5 的范围

课件还给出了几项可选扩展，当前代码没有实现：

- 战胜 Wild Pokémon 后 Level +1；
- 保存和加载 Trainer 进度；
- 与其他 Trainer 战斗；
- 让 5 到 10 位用户比较有无推荐器时的 Difficulty、Engagement 和 Fun；
- 对用户评分进行统计和绘图。

这些内容是 Optional，不影响当前数据集、模型训练、验证和推荐功能。
