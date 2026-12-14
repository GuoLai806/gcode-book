# 图解 GCode · 从一条需求到一次交付

**[打开交互读本](https://guolai806.github.io/gcode-book/)**　·　7 个专题　·　57 节　·　38 个交互练习　·　22 道面试追问

> AI 说「已经帮你保存了草稿」。你会先看它的回复，还是重新打开草稿箱？

这本书写给习惯用 AI 编程、想弄懂自己项目的人。不用背函数名。先读现场，猜一下会发生什么，再动手换一个条件。每章最后都留了一段可以直接交给 AI 的实验，以及需要自己回答的面试题。

## 按专题读

左边的链接可以直接在 GitHub 阅读正文。中间的问题会打开对应的网页练习。

| 专题 | 用一个问题开场 | 面试优先级 |
| --- | --- | --- |
| [01　Agent Runtime](chapters/01.md) | [它真的读过文件吗？](https://guolai806.github.io/gcode-book/#runtime-1) | S |
| [02　上下文工程](chapters/02.md) | [资料越来越多，模型怎么读？](https://guolai806.github.io/gcode-book/#context-1) | S |
| [03　Multi-Agent](chapters/03.md) | [三个工人怎么还交不了货？](https://guolai806.github.io/gcode-book/#team-1) | S |
| [04　执行可靠性](chapters/04.md) | [进度条卡住了，再点一次吗？](https://guolai806.github.io/gcode-book/#recovery-1) | S |
| [05　Agent Evaluation](chapters/05.md) | [多加一道评审，项目变好了吗？](https://guolai806.github.io/gcode-book/#evaluation-1) | S |
| [06　Computer Use](chapters/06.md) | [点了保存，真的存好了吗？](https://guolai806.github.io/gcode-book/#computer-1) | S+ |
| [07　记忆系统](chapters/07.md) | [昨天教会它的，今天还该照做吗？](https://guolai806.github.io/gcode-book/#memory-1) | A |

## 沿着 MCode 的五个机制读

| 顺序 | MCode 机制 | 放到 GCode 里，先弄清什么 |
| --- | --- | --- |
| 1 | [Window Freeze](https://guolai806.github.io/gcode-book/#context-4) | 第 2.4 节 · 固定一段对话里的工具清单 |
| 2 | [Tool Output Budget](https://guolai806.github.io/gcode-book/#context-6) | 第 2.6 节 · 给工具结果分配阅读空间 |
| 3 | [Bunny Coordinator](https://guolai806.github.io/gcode-book/#team-6) | 第 3.6 节 · 一个人对接多个任务 |
| 4 | [Asynchronous Compaction](https://guolai806.github.io/gcode-book/#context-8) | 第 2.8 节 · 在后台整理历史 |
| 5 | [Programmatic Tool Calling](https://guolai806.github.io/gcode-book/#runtime-7) | 第 1.7 节 · 程序化工具调用 |

## 三个适合先试的场景

- [改一张工单的时长](https://guolai806.github.io/gcode-book/#team-5)，看看增加并发为什么有时一点也不快。
- [比较 20 对历史任务](https://guolai806.github.io/gcode-book/#evaluation-3)，查清楚为何没漏评审，最终交付却少了一份。
- [试一次保存回执丢失](https://guolai806.github.io/gcode-book/#computer-1)，在模拟草稿箱里判断能不能再点一次。

## 怎么看证据

[GCode 公开代码](https://github.com/GuoLai806/gcode/tree/e480127bc1590efadf505aca4a71f86ed95f6742)和[MCode 公开代码](https://github.com/MiniMax-AI/minimax-code/tree/787f87af8420e55fb7f3c51e254db696e6eb3ab2)都按固定版本核对。与 MCode 对照的设计还参考了 [MiniMax Code 技术报告](https://arxiv.org/html/2612.13801v1)。有原始依据的小节可在末尾展开链接。正文区分已有能力、历史实验、案例推演和候选设计。优先级是本书建议的复习重点。

第 3、5 章的研发流程涉及开发版实验。网页里只保留教学所需的匿名事件与统计。第 6 章把真实只读任务、程序驱动的桌面操作和模拟草稿箱分别标注。模拟练习在浏览器里运行，不会登录邮箱、发送消息或操作电脑。

[下载单文件网页](https://raw.githubusercontent.com/GuoLai806/gcode-book/main/index.html) 后可以离线阅读，打开外部参考资料时需要网络。
