# M1 · T5 的加法参数从哪一轮来？

[学习记录](../../README.md) · [T5 原预测](01-m1-prediction.md#t5--读取求和与比较) · [06 反馈](06-m1-call-order.md#反馈) · [实验脚本](../../../lab1_tool_call.py)

**第 2 周 · 约 5 分钟**　复盘一次真实的 T5。已有这道题的完整输出就直接使用。重新运行 Python 脚本会消耗 API 额度。

## 场景

你在 01 页预测 T5 需要 3 次模型请求、3 次工具执行。本次验收要求助手先查到两份文件的字节数，再用计算工具求和。

## 取一条轨迹

如果还没有日志，在项目根目录用 PowerShell 运行。第一条命令独立核对当前文件大小，第二条运行原题。两条命令之间请保持文件不变。

```powershell
Get-Item -LiteralPath main.py,model.py | Select-Object Name,Length
python lab1_tool_call.py "查两个文件的字节数，再用计算工具求和，并指出哪个更大。文件是 main.py 和 model.py。"
```

保留第一次运行的结果，即使它和预测不同。可直接贴控制台输出，或只摘录轮次、调用 ID、工具名、参数、对应结果、结束原因和最终回答。无需粘贴密钥或环境配置。

## 本次只审查一个问题

**这次运行能否通过“先查两个文件，再用计算工具求和”的验收？** 用日志说明加法在哪一轮提出、两个参数与之前的工具结果能否对应。若实际路径与预测不同，指出第一处分歧。

### 我的作答

**文件大小和运行记录**
第 1 轮  user
模型 deepseek-flash，结束原因 tool_calls
Token 用量  输入 538，输出 116
  assistant [call_00_YHMBqyKDQYjVlBxVbr588980] get_file_size({"path": "main.py"})
  tool      [call_00_YHMBqyKDQYjVlBxVbr588980] 文件 'main.py' 的大小是 7241 字节（约 7.07 KB）。
  assistant [call_01_2yLnXAd01llGX1Zkv5uS6102] get_file_size({"path": "model.py"})
  tool      [call_01_2yLnXAd01llGX1Zkv5uS6102] 文件 'model.py' 的大小是 4316 字节（约 4.21 KB）。

第 2 轮  user → assistant → tool → tool
模型 deepseek-flash，结束原因 tool_calls
Token 用量  输入 716，输出 82
  assistant [call_00_VhxvGK72s82kG5lcTWm50396] calculate({"a": 7241, "b": 4316, "op": "add"})
  tool      [call_00_VhxvGK72s82kG5lcTWm50396] 11557.0

第 3 轮  user → assistant → tool → tool → assistant → tool
模型 deepseek-flash，结束原因 stop
Token 用量  输入 814，输出 107
```text

```

**判断和依据**　完全判断一致的，我试了3次。理论上只要是正确的模型只有在得到文件的大小结果后才能进行计算。

### 反馈

**07 通过。** 你判断求和依赖两次查询的结果，这条日志支持你的判断。3 次模型请求、3 次工具执行，和 [T5 预测](01-m1-prediction.md#t5--读取求和与比较)一致。最有力的证据是第二轮请求里已经有两条 `tool` 消息，加法的两个参数也能逐个对上。

| 第 1 轮查询 | 工具结果 | 第 2 轮 `calculate` 参数 |
|---|---:|---:|
| `main.py` | 7,241 字节 | `a = 7241` |
| `model.py` | 4,316 字节 | `b = 4316` |

第二轮指定 `op = "add"`，工具返回 `11557.0`。批改时用文件系统独立核对了两个文件，大小和日志一致，合计 11,557 字节。

**从模型行为到程序保证**　你说“只有在得到文件的大小结果后才能进行计算”，作为这道题的验收要求成立。你试了 3 次都符合预期。假设模型传入 `7242` 和 `4315`，两个数都错了，和却仍然是 11,557。[CalculateArgs](../../../tools.py) 也会接受这组参数，因为它校验数字和运算类型，没有核对数字来源。如果业务必须保证来源，程序可以直接从两次成功查询的记录取值，交给计算工具。

**核验范围**　页面贴出了其中一次运行的记录。第三轮的 `stop` 表示生成结束，未附最终回答正文，无法核验模型最后是否正确指出 `main.py` 更大。本题只验收查询和求和过程，无需为此重跑。
