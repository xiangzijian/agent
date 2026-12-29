# 学习记录

[换电脑继续学习 · 进度快照与当前练习](../STUDY-PROGRESS.md)

**当前练习**　[第 2 周 · M2 签到奖励核查的 6 个架构决策](phase-01/week-02/11-m2-reward-audit.md)　约 20～30 分钟。可按题号分批讨论，无需写代码或跑脚本。

**出题偏好**　围绕一个真实感强的业务场景，一次给出多道有关联的题。每题聚焦一个不同的架构决策，明确约束和取舍，减少重复核对日志的练习。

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
- [11 · M2 签到奖励少发了吗？上线前的 6 个架构决策](phase-01/week-02/11-m2-reward-audit.md)　待作答
- [非流式演示与运行方法](phase-01/week-02/notes.md#m1--非流式工具调用演示) · [实验脚本](../lab1_tool_call.py)
- [讨论笔记与待验证问题](phase-01/week-02/notes.md)
- [阶段一计划与题库](../phase1-study-plan.md)

## 阶段零 · 多轮对话与用量

- [原始自测与两组实测日志](../phase0-checkpoint.md)
