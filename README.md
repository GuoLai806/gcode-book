# 图解 GCode · Agent Harness 源码与实验

**[打开交互读本](https://guolai806.github.io/gcode-book/)**　·　7 章　·　57 节　·　38 个交互练习　·　22 道面试追问

Agent 已经显示了工具卡片，文件为什么一次都没读？一次测试失败，主循环怎么还能正常结束？20 条运行记录全部写着 `BLOCKED`，最后为什么通过了 19 题？

从这些问题出发，看一段 GCode 真实调用链，读几行决定分支的源码，再用固定输入验证自己的判断。读者无需从头手写 Agent。每章末尾都有一段可以交给 AI 的实验任务和需要自己解释的取舍。

## 七个技术专题

点击专题在 GitHub 阅读，点击问题进入交互版。优先级是本书的面试复习建议。

| 专题 | 用一个问题开场 | 面试优先级 |
| --- | --- | --- |
| [01　Agent Runtime](chapters/01.md) | [Agent 到底在循环什么？](https://guolai806.github.io/gcode-book/#runtime-1) | S |
| [02　上下文工程](chapters/02.md) | [为什么工具越多，Agent 反而越慢？](https://guolai806.github.io/gcode-book/#context-1) | S |
| [03　Multi-Agent](chapters/03.md) | [SubAgent 开得越多，开发就越快吗？](https://guolai806.github.io/gcode-book/#team-1) | S |
| [04　执行可靠性](chapters/04.md) | [Agent 跑到一半挂了，能从哪儿接着跑？](https://guolai806.github.io/gcode-book/#recovery-1) | S |
| [05　Agent Evaluation](chapters/05.md) | [20 次全是 BLOCKED，怎么还通过了 19 题？](https://guolai806.github.io/gcode-book/#evaluation-1) | S |
| [06　Computer Use](chapters/06.md) | [Computer Use 点了保存，凭什么说成功？](https://guolai806.github.io/gcode-book/#computer-1) | S+ |
| [07　记忆系统](chapters/07.md) | [提示词说最多选 5 条，为什么召回了 7 条？](https://guolai806.github.io/gcode-book/#memory-1) | A |

## 与 MCode 对照的五项机制

| 顺序 | MCode 机制 | 放到 GCode 里，先弄清什么 |
| --- | --- | --- |
| 1 | [Window Freeze](https://guolai806.github.io/gcode-book/#context-4) | 第 2.4 节 · 固定一个压缩窗口内的工具声明 |
| 2 | [Tool Output Budget](https://guolai806.github.io/gcode-book/#context-6) | 第 2.6 节 · 根据消费方和回读能力分配空间 |
| 3 | [Bunny Coordinator](https://guolai806.github.io/gcode-book/#team-6) | 第 3.6 节 · 任务调度与注意力分配 |
| 4 | [Asynchronous Compaction](https://guolai806.github.io/gcode-book/#context-8) | 第 2.8 节 · 后台生成，满足条件后再提交 |
| 5 | [Programmatic Tool Calling](https://guolai806.github.io/gcode-book/#runtime-7) | 第 1.7 节 · 程序化工具调用 |

## 从三个实验开始

- [切换文件存在、缺失和响应中断](https://guolai806.github.io/gcode-book/#runtime-8)，看真实 Agent 事件序列和送回第二轮的回执。
- [逐题展开两条评测轨迹](https://guolai806.github.io/gcode-book/#evaluation-3)，对照工作流终态、提前交付和独立复跑。
- [重放计算器六步记录](https://guolai806.github.io/gcode-book/#computer-4)，判断哪一次观察真的证明了界面恢复。

[实验目录](experiments/README.md) 包含本地探针、结构化观测结果、历史评测的脱敏摘录和复算脚本。读本完全在浏览器里运行，不需要密钥。电子邮箱与批处理练习不接入真实系统。

## 材料范围

GCode 源码片段固定在 [e480127](https://github.com/GuoLai806/gcode/tree/e480127bc1590efadf505aca4a71f86ed95f6742)。对照阅读采用 [MCode 787f87a](https://github.com/MiniMax-AI/minimax-code/tree/787f87af8420e55fb7f3c51e254db696e6eb3ab2) 和 [MiniMax Code 技术报告](https://arxiv.org/html/2612.13801v1)。开发版的工作流控制逻辑用标注过的伪代码和实验数据讲解，数据与设计推演分别标明。

如果想横向对照其他 Agent 的实现，可以读小林 Coding 的 [主循环图解](https://xiaolinnote.com/claudecode/source/cc_query_loop.html) 和 [多 Agent 图解](https://xiaolinnote.com/claudecode/source/cc_multi_agent.html)。这两篇适合作为教学延伸，书中对 GCode 的实现判断以对应源码与实验为准。
