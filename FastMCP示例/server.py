# 导入FastMCP类，用于创建MCP服务器
from fastmcp import FastMCP

# 创建FastMCP服务器实例，命名为"Demo"
mcp = FastMCP("Demo")


# 使用装饰器注册一个名为"hello"的工具函数
# 该函数接收一个name参数，并返回包含该名称的问候语
@mcp.tool
def hello(name: str) -> str:
    """
    向指定名称的用户发送问候
    参数:
        name: 字符串，要问候的用户名称
    返回:
        字符串，包含问候语的响应
    """
    return f"Hello, {name}!"


# 当脚本作为主程序运行时
if __name__ == "__main__":
    # 启动MCP服务器
    # 默认使用STDIO传输方式，通过标准输入输出与客户端通信
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=25822,
        path="/mcp"
    )  # Use Streamable HTTP transport
