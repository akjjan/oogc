# OGC 2026 项目说明

本工作区用于开发 Optimization Grand Challenge 2026 参赛算法，题目为 “The Grand Shipyard Puzzle: Pack the Block, Beat the Clock”。

## 已有资料

- 题面文档：
  - `problem-statement-latest-BSd0CSCk.pdf`
  - `problem-statement-latest-BSd0CSCk_中文翻译.pdf`
- Baseline 包：
  - `baseline-latest-oxXm57Lz/ogc2026/`
  - `baseline-latest-oxXm57Lz.zip`
- 训练实例：
  - `training_set1/train/prob_1.json` 到 `prob_20.json`
  - `train-set2-UXyrUSG6/train/prob_21.json` 到 `prob_40.json`
  - 原始 zip 文件也保留在工作区中。
- 入门教材：
  - `OGC2026_getting_started.md`

官方 baseline 包结构如下：

```text
baseline-latest-oxXm57Lz/ogc2026/
  README.txt
  ogc2026_env.yml
  baseline/
    myalgorithm.py
    baseline_greedy.py
    utils.py
    README.txt
  alg_tester/
    alg_tester_app.py
    utils.py
    settings.json
    README.txt
    example/example_B2_b10.json
    alg_tester_ui/
```

## 问题概述

这是一个船厂分段调度与装箱问题。每个船舶分段都需要被分配到一个工位，在该工位内以整数坐标 `(x, y)` 和某个允许姿态放置，并安排 `ENTRY` 与 `EXIT` 时间。

它和装箱问题有关，但不是普通装箱问题。它同时包含：

- 多个尺寸不同的箱体/工位；
- 释放时间、加工时间和交期；
- 由不规则多边形层组成的 3D 分段形状；
- 离散姿态选择；
- 同层碰撞约束；
- 垂直吊入/吊出的起重机约束；
- 工位工作量平衡和工位偏好目标。

主要决策包括：

- 每个分段分配到哪个工位；
- 每个分段采用哪个姿态；
- 放置整数坐标 `(x, y)`；
- `ENTRY_i` 和 `EXIT_i`；
- 每天的操作顺序，同一天所有 `EXIT` 操作必须早于任何 `ENTRY` 操作。

## 关键约束

### 分配约束

每个分段必须且只能分配到一个工位。每个分段必须恰好有一次 `ENTRY` 操作和一次 `EXIT` 操作。分段一旦放置后，不能再移动或旋转。

### 时间约束

对每个分段 `i`：

```text
ENTRY_i >= release_time_i
EXIT_i - ENTRY_i >= processing_time_i
```

如果 `EXIT_i > due_date_i`，该分段产生延期。

### 空间可行性

任意时间 `t`，同一工位中的所有分段必须满足空间可行：

- 每个已放置分段必须完全位于对应工位内；
- 同一工位中的任意两个分段，在相同高度层不能有内部重叠；
- 多边形边界接触允许，不算碰撞。

### 起重机约束

当一个分段进入或离开工位时，它必须能沿垂直方向移动且不被其他分段干涉。对正在操作的分段，它的每一层都必须与工位中其他分段的同层或更高层无碰撞。

这比静态的同层不重叠更严格。一个放置方案可能静态可行，但由于无法垂直吊入或吊出，仍然违反起重机约束。

### 同日操作顺序

对某一天，所有 `EXIT` 操作必须先于任何 `ENTRY` 操作执行。这并不是说一个分段可以先退出再进入，而是定义同一天发生的不同分段操作的执行顺序。

## 目标函数

最小化加权目标：

```text
w1 * Z1 + w2 * Z2 + w3 * Z3
```

其中：

- `Z1`：总延期；
- `Z2`：跨工位的最大归一化工作量不平衡；
- `Z3`：未分配到最偏好工位带来的总偏好损失。

每个实例的 `weights` 字段会给出 `w1`、`w2`、`w3`。

## 问题实例格式

每个训练实例是一个 JSON 对象，包含：

```text
name     问题名称
bays     工位尺寸列表
blocks   分段数据列表
weights  目标函数权重
```

工位示例：

```json
{
  "width": 125,
  "height": 15
}
```

分段字段：

```text
release_time
due_date
processing_time
workload
bay_preferences
shape
```

`shape` 是姿态列表。每个姿态包含：

```text
orientation
layers
```

`layers` 按从低层到高层排序。每一层是由顶点坐标对表示的多边形。第一层的第一个顶点始终为 `[0.0, 0.0]`，它是该分段的参考点。当算法把分段放在 `(x, y)` 时，就是把参考点平移到该坐标。

JSON 数据和算法输出中的工位、分段索引均从 0 开始。

## 解格式

`algorithm(prob_info, timelimit)` 必须返回一个 Python 字典：

```python
{
    "operations": {
        "0": [
            {
                "type": "ENTRY",
                "block_id": 48,
                "bay_id": 1,
                "x": 0,
                "y": 0,
                "orient_idx": 0,
            }
        ],
        "28": [
            {
                "type": "EXIT",
                "block_id": 25,
                "bay_id": 2,
            },
            {
                "type": "ENTRY",
                "block_id": 15,
                "bay_id": 0,
                "x": 106,
                "y": 0,
                "orient_idx": 0,
            },
        ],
    }
}
```

只需要包含有操作发生的日期。日期键是字符串。所有数值应为整数；评估器会在可行性检查前对位置值取整，因此不要依赖小数坐标。

## 开发环境

官方环境文件位置：

```text
baseline-latest-oxXm57Lz/ogc2026/ogc2026_env.yml
```

首次创建环境：

```powershell
cd D:\2026ogc\baseline-latest-oxXm57Lz\ogc2026
conda env create -f ogc2026_env.yml
conda activate ogc2026
```

题面说明评估服务器使用 Ubuntu 24.04 LTS，CPU 为 AMD Ryzen Threadripper PRO 9955WX。提交算法受以下限制：

- 执行期间不能访问外部互联网；
- 不能访问执行目录以上的父目录；
- 最多使用 4 个 CPU 核心；
- 最多使用 16 GB 内存；
- 每个问题有独立的墙钟时间限制。

## Baseline 算法

baseline 入口文件：

```text
baseline-latest-oxXm57Lz/ogc2026/baseline/myalgorithm.py
```

该文件必须定义：

```python
def algorithm(prob_info, timelimit=60):
    ...
    return solution
```

当前 baseline 实现会调用 `baseline_greedy.greedyalgorithm(prob_info, timelimit)`。

`utils.py` 包含官方风格的可行性检查和评分工具。提交时不要修改该文件；服务器运行前会覆盖它。

## 当前算法实现

当前提交入口仍为：

```text
baseline-latest-oxXm57Lz/ogc2026/baseline/myalgorithm.py
```

实现采用“可行性优先 + 时间允许时优化”的工程路线：

- `baseline_greedy.py` 保留为核心构造与修复内核，负责候选点枚举、起重机入口/出口检查、冲突修复和最终操作表生成。
- `myalgorithm.py` 在入口层做轻量预处理，计算每个分段的姿态 AABB、近似面积、层数、可放置工位数、slack、偏好后悔值和综合难度。
- `myalgorithm.py` 维护实例画像 `_profile_instance(...)` 和入口策略 `_strategy_for_profile(...)`。当前按分段数、工位数、平均处理时间和平均层数把实例粗分为 `small_dense`、`medium_two_bay`、`multi_bay`、`large_broad`、`long_or_tall`、`medium` 等类型，并据此决定 multi-start 次数、排序集合、首次启动最低剩余时间和停止比例。
- `myalgorithm.py` 生成多种分段顺序，包括 EDD、最小 slack、难放优先、释放时间优先、偏好后悔值优先和确定性随机扰动。
- `baseline_greedy.greedyalgorithm(...)` 已支持外部传入 `block_order` 和 `orientation_orders`，用于 multi-start 构造。
- `baseline_greedy.py` 的候选点搜索带有 `max_candidates` 上限，并按时间限制和工位数量调整；候选点采用低位优先排序，以降低后期几何检查开销。
- `baseline_greedy.py` 的 Phase 1 带有 `phase_deadline` 时间守卫。构造阶段接近预算后，剩余分段会转入空工位窗口兜底放置，避免修复阶段完全没有时间。
- `baseline_greedy.py` 的放置评分加入了很小的 `exit_time_weight` 退出时间 tie-break，用于在同等主要目标下偏向更早释放工位。该项只对较大或多工位实例启用；小型 2 工位实例保持原评分以避免退化。
- `baseline_greedy.py` 内部通过 `_search_strategy(...)` 集中设置候选点上限、Phase 1 时间占比和退出时间 tie-break 权重，避免策略分支散落在构造流程中。小型 2 工位实例保留更完整搜索且关闭退出时间 tie-break；大规模、多工位、长工时或高层数实例更强调候选截断、修复预算和更早释放工位。
- repair 的 forced placement 不再按最高偏好工位遇到第一个空窗就返回，而是枚举所有可容纳工位/姿态的空工位窗口，用官方权重近似打分后选择增量最低的 forced 放置。这样可以显著减少 forced block 被推到极晚日期的情况。
- `myalgorithm.py` 在返回最佳 multi-start 解前增加受时间保护的迟期块后处理：从可行解中还原分段 assignment，优先选择加权迟期最高的少数分段，尝试把它们迁移到其他工位中更早的空窗口；候选解必须通过 `utils.check_feasibility`，且目标值严格更低才接受。该 repair 不替代原 greedy，只利用剩余时间做局部改善。
- `myalgorithm.py` 还包含一个更强的 delete-and-reinsert 后处理：删除加权迟期最高的分段，并在剩余布局上调用现有 `_place_blocks` 完整重插。该策略在 60 秒预算下不够稳定，因此默认只在 `timelimit >= 90` 且构造/空窗修复后仍有至少约 25 秒剩余时启用。
- 时间很短时，`myalgorithm.py` 会直接返回“空工位窗口”兜底解：每个工位内部按互不重叠时间段顺排，位置取最小合法整数坐标。该方案目标值较差，但用于保证返回格式和可行性。
- 时间充足时，`myalgorithm.py` 会在时间预算内多次调用 greedy 内核，并用 `utils.check_feasibility` 选择目标值最低的可行解。若增强构造失败，则返回兜底解。

当前重要设计决策：

- 不修改 `utils.py`，以避免和评测服务器覆盖版本产生语义偏差。
- 不依赖外部互联网或额外包；只使用官方环境中已有的 Python 标准库、Shapely 和 baseline 工具。
- 兜底解优先保证可行性，multi-start 解负责优化目标值。
- 目前针对小工位数实例给予更完整的候选搜索；针对 3 个及以上工位实例更强调搜索截断和修复预算，避免构造阶段耗尽总时间。
- 不按训练实例编号写死策略；策略只能依赖实例画像和 `timelimit`，避免过拟合训练集编号。

独立可行性检查示例：

```python
from utils import check_feasibility

result = check_feasibility(prob_info, solution)
print(result)  # 成功时类似 {"stage": "PASS", "objective": <value>}
```

## Algorithm Tester

可视化测试器位置：

```text
baseline-latest-oxXm57Lz/ogc2026/alg_tester/
```

运行：

```powershell
cd D:\2026ogc\baseline-latest-oxXm57Lz\ogc2026\alg_tester
conda activate ogc2026
python alg_tester_app.py
```

使用流程：

1. 从 `training_set1/train/` 或 `train-set2-UXyrUSG6/train/` 选择一个问题 JSON 文件。
2. 选择包含 `myalgorithm.py` 的算法目录。
3. 设置时间限制并运行。
4. 在 Solution 标签页查看可行性结果和目标函数值。

测试器会把算法作为子进程运行，因此算法的 stdout/stderr 会显示在应用日志面板中。

## 本地评测脚本

项目根目录提供批量评测脚本：

```text
run_evaluate_training.sh
run_evaluate_training.ps1
```

`.sh` 用于类 Linux/官方环境，默认使用 `ogc2026` conda 环境：

```bash
./run_evaluate_training.sh 60 0
```

其中第一个参数是单实例 `timelimit`，第二个参数是最多评测实例数，`0` 表示全部训练实例。

Windows 本机可用 PowerShell 版本，并可显式指定 conda 环境：

```powershell
PowerShell -ExecutionPolicy Bypass -File D:\2026ogc\run_evaluate_training.ps1 -Timelimit 60 -Limit 0 -CondaEnv sgap -Workers 8
```

`evaluate_training.py` 支持实例级并行评测：

```text
--workers 1     串行，默认值
--workers 8     同时评测 8 个实例
--workers auto  按机器逻辑核心数自动选择，并不超过实例数量
--workers 0     等同于 auto
```

并行只缩短本地/Colab 上“一次测试多个实例”的总耗时，不改变单个实例在官方提交环境中的运行时间。Colab 上建议先用 `--workers 4` 到 `--workers 8`，避免因为共享 CPU 资源或内存压力导致单实例变慢。

底层评测脚本为：

```text
baseline-latest-oxXm57Lz/ogc2026/baseline/evaluate_training.py
```

它会调用 `myalgorithm.algorithm(...)`，再使用官方 `utils.check_feasibility(...)` 输出每个实例的可行性、阶段、目标值和耗时。

### 最近一次本地全量训练集评测

一次 40 个训练实例全量运行结果：

```text
feasible = 40 / 40
failed = 0
avg_objective = 214685987.400
```

观察到的主要瓶颈：

- 训练集最差目标主要集中在大规模或高延期实例：`prob_38`、`prob_20`、`prob_39`、`prob_27`、`prob_31`、`prob_35`、`prob_33`、`prob_30`、`prob_26`、`prob_18`。
- 大多数高目标实例的 `obj1` 总延期很高，说明后续优化应继续优先降低延期，而不是先追求偏好或负载平衡。
- `prob_36`、`prob_40` 这类虽然 `obj1` 很高，但目标值相对低，说明其 `w1` 较小；这些实例可接受更高延期，优化重点可转向偏好、负载或避免极端 forced placement。
- 当前算法已具备稳定可行性，下一阶段应以局部搜索和 repair 后优化为主，而不是继续只调初始 greedy 参数。

### 迟期块后处理代表测试

加入“迟期块空窗迁移修复”后，代表实例的局部测试显示该方向主要降低 `obj1`：

```text
prob_20: 828099490 -> 547242554
prob_38: 1847313086 -> 1492834947
prob_40: 63362682 -> 56042566
prob_18: 316759311 -> 96725348
prob_26: 304668812 -> 182930146
prob_27: 652585820 -> 479039912
prob_30: 315215904 -> 191216810
prob_31: 599325329 -> 427695704
prob_35: 416770534 -> 262270395
prob_39: 741988568 -> 562391257
```

前 10 个 `training_set1` 实例回归全部可行，平均目标 `1528989.800`；其中 `prob_6`、`prob_9`、`prob_10` 明显下降。`train-set2` 前 10 个实例回归全部可行，平均目标 `113365410.400`。该后处理目前看是正向策略，但尚未完成 40 个实例的全量复测。

delete-and-reinsert 后处理的测试结论：

- 在 60 秒预算下，带邻居重插对部分训练实例不够稳定，会挤压或扰动已有空窗 repair 的收益，因此不作为默认 60 秒路径。
- 在 120 秒预算下，代表大实例明显改善：`prob_20 = 59729658`，`prob_31 = 196979502`，`prob_38 = 893910102`。因此保留为长时间预算策略。

建议的代表回归集：

```text
prob_1, prob_5, prob_10,
prob_20, prob_21, prob_27, prob_30,
prob_31, prob_35, prob_38, prob_39, prob_40
```

评测脚本也支持直接指定代表实例，适合快速调参：

```powershell
conda run -n sgap python D:\2026ogc\baseline-latest-oxXm57Lz\ogc2026\baseline\evaluate_training.py `
  --timelimit 30 `
  --instance D:\2026ogc\training_set1\train\prob_1.json `
  --instance D:\2026ogc\training_set1\train\prob_20.json `
  --instance D:\2026ogc\train-set2-UXyrUSG6\train\prob_21.json `
  --instance D:\2026ogc\train-set2-UXyrUSG6\train\prob_40.json
```

## 训练数据

本地共有 40 个训练实例：

- 第一组：`prob_1.json` 到 `prob_20.json`；
- 第二组：`prob_21.json` 到 `prob_40.json`。

抽样观察：

- `prob_1.json`：2 个工位，100 个分段，权重 `{"w1": 29091, "w2": 7, "w3": 200}`；
- `prob_21.json`：3 个工位，100 个分段，权重 `{"w1": 13333, "w2": 10, "w3": 150}`。

实例规模会随几何复杂度、工位数量和分段数量变化。隐藏实例可能不同，因此不要过度针对训练集调参。

## 推荐工程路线

实用求解器应先保证可行性，再优化目标函数。

建议的 baseline 改进流程：

1. 预处理每个分段姿态：
   - 各层多边形；
   - bounding box；
   - 宽高范围；
   - 面积或近似 footprint；
   - 层数和放置难度。
2. 生成多种分段排序：
   - 最早交期优先；
   - 最小 slack 优先，其中 `slack = due_date - release_time - processing_time`；
   - 大分段/难放分段优先；
   - 用随机扰动做 multi-start。
3. 构造初始解：
   - 根据释放时间、交期、工作量平衡和偏好分数选择工位与进入日期；
   - 枚举允许姿态；
   - 只在候选点上尝试放置，避免连续平面搜索；
   - 使用官方可行性检查或语义一致的几何检查。
4. 生成放置候选点：
   - 工位原点和边界；
   - 已放置分段 AABB 的角点；
   - 如果已有几何模块，可加入多边形接触点；
   - 对困难实例使用网格点兜底。
5. 增量检查可行性：
   - 工位容纳；
   - 同层碰撞；
   - `ENTRY` 和 `EXIT` 的起重机可行性；
   - 同日操作顺序。
6. 积极修复不可行：
   - 延迟被阻塞的退出；
   - 将难放分段移到更晚日期；
   - 更换工位、姿态或位置；
   - 最终输出必须通过 `check_feasibility`。
7. 用局部搜索继续优化：
   - 将某个分段移动到其他工位/日期/位置；
   - 交换分配或操作顺序；
   - 提前退出以降低延期；
   - 删除并重插高惩罚分段；
   - 在接近 `timelimit` 前持续 multi-start。

NFP（No-Fit Polygon）可以作为可选加速器，用于不规则多边形碰撞过滤和接触候选点生成，但不能替代最终可行性检查。官方检查器的语义，尤其是边界接触和起重机约束，才是最终标准。

## 提交注意事项

题面中的官方提交要求：

- 邮件发送到 `submission@optichallenge.com`；
- 使用注册邮箱发送；
- 附件为单个 zip 文件；
- 解压后根目录必须包含 `myalgorithm.py`；
- 如果包含 `utils.py`，不得修改；
- zip 大小不得超过 15 MB；
- 已接受提交之间有 12 小时冷却期。

最新一次被接受的提交会用于评估，即使它之后在隐藏实例上崩溃或失败。因此提交前必须在本地测试 zip 内容。

## 官方提交记录

### 2026-06-16 07:39:12 UTC

第一次正式提交的官方隐藏实例评估全部返回可行解：

```text
P1 objective = 40930.0
P2 objective = 47088.0
P3 objective = 4774092.0
P4 objective = 22872320.0
P5 objective = 44393900.0
P6 objective = 92735799.0
```

长期判断：

- 当前可行性策略和 forced repair 方向有效，至少没有隐藏实例不可行。
- P1/P2 目标值很小，说明小型或较易实例已经能稳定处理。
- P4-P6 目标值明显更高，后续优化应优先面向大规模、多工位、长工时或高层数实例，重点减少 forced placement 导致的延期和 repair 后的极晚退出。

### 2026-06-17 04:28:46 UTC

第二次正式提交的官方隐藏实例评估全部返回可行解，且 6 个目标值与第一次完全一致：

```text
P1 objective = 40930.0
P2 objective = 47088.0
P3 objective = 4774092.0
P4 objective = 22872320.0
P5 objective = 44393900.0
P6 objective = 92735799.0
```

已确认本地第二次提交包 `baseline.zip` 中的 `myalgorithm.py` 包含 `_improve_tardy_empty_windows`，因此结果不变并非明显的旧代码打包问题。更可能的原因是隐藏 6 例上新增的迟期块空窗迁移 repair 没有找到严格改善，或官方单实例时间/实例结构导致该 repair 的收益没有体现。
