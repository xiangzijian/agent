# M1 · 把工具结果交回模型

[学习记录](../../README.md) · [前一次预测](01-m1-prediction.md) · [工具定义与执行入口](../../../tools.py)

**第 2 周 · 约 10 分钟**　这次只检查第二次请求里带了什么。模型消息、调用 ID 和完成顺序是教学模拟，工具返回文本来自本地执行。没有请求模型。

## 先看 T2 的一次完整往返

用户问 `main.py` 有多少字节。第一次请求带上用户消息和 `tools`，其中列出工具名称、用途和参数格式。模型可以在一条 `assistant` 消息的 `tool_calls` 中提出调用。下面只展示与这次调用有关的字段。

```json
{
  "role": "assistant",
  "tool_calls": [
    {
      "id": "call_17",
      "type": "function",
      "function": {
        "name": "get_file_size",
        "arguments": "{\"path\":\"main.py\"}"
      }
    }
  ]
}
```

程序把函数名和参数交给 `execute_tool`，得到结果后构造一条消息。

```json
{
  "role": "tool",
  "tool_call_id": "call_17",
  "content": "文件 'main.py' 的大小是 7241 字节（约 7.07 KB）。"
}
```

第二次请求的消息列表依次保留用户问题、上面的 `assistant` 消息和 `tool` 消息。模型现在有了文件大小，可以组织最终答复。联系[错题集 E01](../../mistakes.md#e01--上下文窗口与输入-token)，这次新增的调用记录和工具结果也会占用上下文空间。

## 轮到你审查 T6

> `main.py` 和 `missing_demo.py` 合计多大？

第一轮模型回复同时提出两次调用。

| 调用 ID | 工具 | 参数 |
|---|---|---|
| `call_31` | `get_file_size` | `{"path":"main.py"}` |
| `call_52` | `get_file_size` | `{"path":"missing_demo.py"}` |

假设程序并发执行，缺失文件的查询先完成。下面是程序准备追加到第二次请求中的两条消息，尚未发送。

```json
[
  {"role":"tool","tool_call_id":"call_31","content":"错误：文件 'missing_demo.py' 不存在，请检查文件名或路径是否正确。"},
  {"role":"tool","tool_call_id":"call_52","content":"文件 'main.py' 的大小是 7241 字节（约 7.07 KB）。"}
]
```

**如果由你审查这次请求，你会原样放行吗？** 写出判断依据和你会发送的两条结果。用简写即可。最后用一句话说明你期望用户看到什么。

### 我的作答

- 放行或退回的理由　____
- `call_31` 对应的结果　____
- `call_52` 对应的结果　____
- 给用户的一句话　____

### 反馈

作答后补充。
