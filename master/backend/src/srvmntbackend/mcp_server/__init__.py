"""MCP server module.

Provides a FastMCP instance configured for ServersMonitor.
"""

from fastmcp import FastMCP

mcp = FastMCP(
    name="ServersMonitor",
    instructions=(
        "ServersMonitor は LAN 内の GPU サーバーを監視するアプリケーションです。"
        "このMCPサーバーを使って、監視対象サーバーの一覧取得、"
        "最新ステータスの確認、メトリクス履歴の取得ができます。"
    ),
)

# Import tools to register them with the mcp instance
import srvmntbackend.mcp_server.tools as _tools  # noqa: F401, E402
