import asyncio

from fastmcp import FastMCP

from tools import write_report
from resources import output_dir




mcp_server = FastMCP(name="report_tools_mcp")



mcp_server.add_tool(write_report)
mcp_server.add_resource(output_dir)



async def main():

    print("🚀 Starting MCP server report_tools_mcp...")

    await mcp_server.run_async(
        transport="streamable-http",
        host="127.0.0.1",
        port=8902
    )



if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\n🛑 MCP server report_tools_mcp stopped by user.")