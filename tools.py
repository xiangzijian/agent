from collections.abc import Callable
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

# 只允许访问当前项目目录内的文件，防止 ../ 路径穿越
WORKSPACE_ROOT = Path(__file__).resolve().parent


# ---------- 1. 工具参数模型（同时用于生成 JSON Schema 和校验模型传参） ----------


class GetFileSizeArgs(BaseModel):
    path: str = Field(..., description="相对于项目根目录的文件路径，例如 'main.py' 或 'frontend/app.js'")


class CalculateArgs(BaseModel):
    a: float = Field(..., description="第一个数字")
    b: float = Field(..., description="第二个数字")
    op: Literal["add", "sub", "mul", "div"] = Field(
        ...,
        description="运算类型：add(加)、sub(减)、mul(乘)、div(除)",
    )


# ---------- 2. 工具实际执行函数（统一返回给模型看的字符串） ----------


def get_file_size(args: GetFileSizeArgs) -> str:
    target = (WORKSPACE_ROOT / args.path).resolve()

    # 安全边界：禁止访问项目根目录之外的路径
    if not target.is_relative_to(WORKSPACE_ROOT):
        return f"错误：拒绝访问项目目录之外的路径 '{args.path}'。"
    if not target.exists():
        return f"错误：文件 '{args.path}' 不存在，请检查文件名或路径是否正确。"
    if not target.is_file():
        return f"错误：'{args.path}' 不是普通文件（可能是目录）。"

    size_bytes = target.stat().st_size
    rel_path = target.relative_to(WORKSPACE_ROOT).as_posix()
    return f"文件 '{rel_path}' 的大小是 {size_bytes} 字节（约 {size_bytes / 1024:.2f} KB）。"


def calculate(args: CalculateArgs) -> str:
    if args.op == "add":
        result = args.a + args.b
    elif args.op == "sub":
        result = args.a - args.b
    elif args.op == "mul":
        result = args.a * args.b
    elif args.op == "div":
        if args.b == 0:
            return "错误：除数不能为 0，请检查输入参数。"
        result = args.a / args.b
    else:
        return f"错误：不支持的运算符 '{args.op}'。"

    return str(result)


# ---------- 3. 导出给模型看的 Schema 列表 + 统一执行分发器 ----------


def _build_tool_schema(name: str, description: str, args_model: type[BaseModel]) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": args_model.model_json_schema(),
        },
    }


TOOLS: list[dict] = [
    _build_tool_schema(
        name="get_file_size",
        description="查询当前项目目录内指定文件的大小（字节与 KB）。需要知道某个文件多大时调用。",
        args_model=GetFileSizeArgs,
    ),
    _build_tool_schema(
        name="calculate",
        description="对两个数字做精确四则运算（加、减、乘、除）。涉及数值计算时优先调用，不要心算。",
        args_model=CalculateArgs,
    ),
]

_TOOL_REGISTRY: dict[str, tuple[type[BaseModel], Callable[[Any], str]]] = {
    "get_file_size": (GetFileSizeArgs, get_file_size),
    "calculate": (CalculateArgs, calculate),
}


def execute_tool(name: str, raw_arguments: str) -> str:
    """按工具名分发执行：统一做参数校验与异常兜底，永远返回可读字符串给模型。"""
    entry = _TOOL_REGISTRY.get(name)
    if entry is None:
        return f"错误：未知工具 '{name}'，可用工具：{list(_TOOL_REGISTRY.keys())}"

    args_model, handler = entry
    try:
        parsed_args = args_model.model_validate_json(raw_arguments)
    except ValidationError as e:
        return f"错误：工具 '{name}' 参数校验失败：{e}"

    try:
        return handler(parsed_args)
    except Exception as e:
        return f"错误：执行工具 '{name}' 时发生异常：{e}"
