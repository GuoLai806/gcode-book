# 实验与数据

[回到读本](../README.md)　·　[在线交互版](https://guolai806.github.io/gcode-book/)

这里分两类证据。第 1、2、3、4、7 章的本地机制实验可在公开版 GCode 上复现。第 5 章给出已归档的 20 对脱敏历史记录和复算脚本。两类结果不能互相替代。

## 先跑不需要模型的统计

在本仓库根目录运行，Python 3.11 以上即可，不用安装第三方包。

```bash
python3 experiments/summarize.py
```

[原始数值的脱敏摘录](paired.json) 每项由一个题号及同题 A、B 两条记录组成。页面题号从 1 开始。为保护原始项目和会话，省略了路径、完整事件载荷、项目代码、提交与日志标识。`stages` 是按出现顺序去重的阶段，不能用来还原重试次数。`scope_rejected` 表示该次未交付运行的停止原因包含超出工单写入范围。

- A 可以在预览测试、评审和集成前主动选择交付。截获这种候选时，实验控制器用阻塞状态停止后续流程。B 要求交付门禁通过。
- `delivered` 表示拿到了交付候选，`judge_pass` 是对那份候选独立重跑练习验收套件的结果。空值表示没有可判的候选。计总通过率时只有两者都为真才算成功。
- `elapsed_sec` 统计控制流程的耗时，含未交付运行，截止于事后判卷之前。`tokens` 为当次记录的模型用量。延迟 P95 采用最近秩。
- 实验归档日期为 2026 年 12 月 6 日，DeepSeek Flash，高思考，固定四类合成工程任务，每类五题，题目初始化与需求指纹配对，单题单臂配置 360 秒、120,000 Token，总并发上限 6。每题每臂仅一次。不能用它估计复杂真实项目的普遍成功率。
- 本章复算的是原实验，未新增付费跑分。允许提前交付与强制门禁各自包含多处策略差异。两组比较不能替代一次仅开关评审的因果实验。

## 然后复现 GCode 机制实验

先看 [固定输入](probe.py) 和 [本次观测结果](probe.json)。要复现这些结果，在隔离的 Python 环境中安装 [GCode e480127](https://github.com/GuoLai806/gcode/tree/e480127bc1590efadf505aca4a71f86ed95f6742) 及其正常依赖。若已有对应版本的开发环境，直接在教材仓库根目录用那个环境的 Python 运行最后一条即可。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install "git+https://github.com/GuoLai806/gcode.git@e480127bc1590efadf505aca4a71f86ed95f6742"
.venv/bin/python experiments/probe.py
```

安装依赖需要网络。探针本身不调用在线模型，不连接真实 MCP 服务，不操作桌面，使用临时目录。不同依赖版本可能改变 Schema 的序列化细节。复核优先看字段、定义数量与控制流，字节数只对应本次的序列化方法。

| 输出 | 观察点 |
| --- | --- |
| `loop` | 真实 GCode 主循环与文件工具，替换模型客户端，固定一条调用。三组依次是读取成功、文件缺失、首轮中断。统计进入工具实现的次数。 |
| `protocols` | 对成功样本送入第二轮的同一对内部消息，调用三种序列化函数。没有连接供应商。 |
| `discover` | 每行依次是工具定义 JSON 的 UTF-8 字节数、直接声明的工具名、延迟工具名、SHA-256 的前十位。服务端缓存是否命中未测。 |
| `budget` | 每行依次是这条消息里各结果的字符数、被替换的调用编号、原始会话里的结果总字符数。每组重建替换状态。 |
| `mail` | 同号双投后领到的条数、超时后另一位消费者认领数、另一位确认、原持有者确认、重投后剩余条数。 |
| `ledger` | 中断位置、重开账本时的状态、模拟外部写入总次数、回执错误标志、送达状态、结果文字。这里重开持久化记录，未模拟物理断电。 |
| `recall` | 固定选择器给出七个合法的短文件名以及一个不存在的名字，显示程序如何解析同名候选与返回数量。 |

这次还在公开快照的隔离副本上运行了以下 87 个相关测试，全部通过。这是定向回归，不是模型正确率或全仓覆盖率。要重跑，在 GCode 源码目录及其开发依赖环境里执行。

```bash
python -m pytest -q \
 tests/test_agent.py::test_single_step_tool_call \
 tests/test_agent.py::test_multi_step_autonomous \
 tests/test_agent.py::test_partition_tool_calls \
 tests/test_tool_search.py tests/test_durable_teams.py \
 tests/test_tool_recovery.py tests/test_context.py tests/test_desktop_tools.py \
 tests/test_interruption.py::test_duplicate_result_kept_as_text \
 tests/test_interruption.py::test_repair_old_history_preserves_text_thinking_and_partial_results
```
