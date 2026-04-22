import asyncio

from fastmcp import FastMCP

from tools import web_search, read_url, knowledge_search
from resources import knowledge_base_stats




mcp_server = FastMCP(name="search_tools_mcp")



mcp_server.add_tool(web_search)
mcp_server.add_tool(read_url)
mcp_server.add_tool(knowledge_search)
mcp_server.add_resource(knowledge_base_stats)



async def main():

    print("🚀 Starting MCP server search_tools_mcp...")

    await mcp_server.run_async(
        transport="streamable-http",
        host="127.0.0.1",
        port=8901
    )



if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\n🛑 MCP server search_tools_mcp stopped by user.")