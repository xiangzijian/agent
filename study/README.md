# 学习记录

[换电脑继续学习 · 进度快照与当前练习](../STUDY-PROGRESS.md)

**2026-12-29 学习进度**　[第 2 周 · M2 签到奖励核查](phase-01/week-02/11-m2-reward-audit.md#反馈)六题已完成，[讨论笔记](phase-01/week-02/notes.md#m2--签到奖励核查评审)已更新。本组无待复习错题。下次从 [M2 故障推演](../STUDY-PROGRESS.md#从这里继续)开始，届时新建第 12 页，比较流水查询超时和数据未齐两种情况，画出处理时序图。

**出题偏好**　围绕同一业务场景给出多道关联题，按[工程评审](../agent.md#架构题按工程评审来出)组织。每题用一段接口返回、调用链或故障记录呈现一个设计决策。明确固定约束，留出模型和程序的职责划分让我决定，再用具体输入验证方案。题面要能[独立读懂](../agent.md#题目要能独立读懂)，前题链接仅供回顾。

**2026-12-29 接续**　[三组文件名变体](phase-01/week-02/notes.md#文件名纠错与跨次记忆)已完成真实往返。[03 的实验设计](phase-01/week-02/03-m1-extra-query.md#反馈)已批改，工具示例的影响尚未实测。[04 配表场景](phase-01/week-02/04-m1-config-control.md#反馈)已通过 E03 复习。

打开答题页，直接在每题下方填写。保存后在聊天里说“答完了”或“先看 T1～T3”即可。原始答案保留在原页，批改意见另附。

[错题集](mistakes.md) · [26 周计划](../agent-architect-study-plan.md) · [学习协作规则](../agent.md)

## 阶段一 · 工具调用与职责划分

### 第 2 周

- [01 · M1 工具调用预测](phase-01/week-02/01-m1-prediction.md)　[预测已批改](phase-01/week-02/01-m1-prediction.md#反馈与实测对照)，[T2 首轮实测](phase-01/week-02/notes.md#t2-首轮实测与升级风险)，[三组文件名查询完整往返](phase-01/week-02/notes.md#文件名纠错与跨次记忆)
- [02 · M1 把工具结果交回模型](phase-01/week-02/02-m1-tool-results.md)　[已批改](phase-01/week-02/02-m1-tool-results.md#反馈)
- [03 · M1 为什么多查了 main.py](phase-01/week-02/03-m1-extra-query.md)　[已批改](phase-01/week-02/03-m1-extra-query.md#反馈)
- [04 · M1 策划查签到表，为什么还查了 VIP 表](phase-01/week-02/04-m1-config-control.md)　[已批改，E03 复习通过](phase-01/week-02/04-m1-config-control.md#反馈)
- [05 · M1 第二次请求还能留出多少回答空间？](phase-01/week-02/05-m1-context-budget.md)　[已批改，E01 复习通过](phase-01/week-02/05-m1-context-budget.md#反馈)
- [06 · M1 第二个文件是在什么时候选的？](phase-01/week-02/06-m1-call-order.md)　[已批改](phase-01/week-02/06-m1-call-order.md#反馈)
- [07 · M1 T5 的加法参数从哪一轮来？](phase-01/week-02/07-m1-sum-trace.md)　[已批改](phase-01/week-02/07-m1-sum-trace.md#反馈) · [T5 求和参数核对](phase-01/week-02/notes.md#t5-求和参数核对)
- [08 · M1 T6 文件缺失时，最终回答有依据吗？](phase-01/week-02/08-m1-missing-trace.md)　[补答已批改，含核对示范](phase-01/week-02/08-m1-missing-trace.md#反馈) · [T6 实测笔记](phase-01/week-02/notes.md#m1--t6-工具失败时哪些结论还能给)
- [09 · M1 T4 哪条记录支持文件大小的比较？](phase-01/week-02/09-m1-comparison-trace.md)　已跳过，保留实测日志
- [10 · M2 两份签到奖励表都能读，谁来确认哪份生效？](phase-01/week-02/10-m2-reward-table.md)　[聊天作答](phase-01/week-02/10-m2-reward-table.md#澄清后的方案) · [方案评审通过](phase-01/week-02/10-m2-reward-table.md#反馈) · [讨论笔记](phase-01/week-02/notes.md#m2--查询步骤与生效配置)
- [11 · M2 签到奖励少发了吗？上线前的 6 个架构决策](phase-01/week-02/11-m2-reward-audit.md)　[六题已批改](phase-01/week-02/11-m2-reward-audit.md#反馈) · [评审笔记](phase-01/week-02/notes.md#m2--签到奖励核查评审)
- [非流式演示与运行方法](phase-01/week-02/notes.md#m1--非流式工具调用演示) · [实验脚本](../lab1_tool_call.py)
- [讨论笔记与待验证问题](phase-01/week-02/notes.md)
- [阶段一计划与题库](../phase1-study-plan.md)

## 阶段零 · 多轮对话与用量

- [原始自测与两组实测日志](../phase0-checkpoint.md)
