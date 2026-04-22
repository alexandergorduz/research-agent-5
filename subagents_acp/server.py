import asyncio

from acp_sdk.server import Server

from planner_agent.agent import planner_agent_handler
from research_agent.agent import research_agent_handler
from critic_agent.agent import critic_agent_handler




acp_server = Server()



acp_server.register(planner_agent_handler)
acp_server.register(research_agent_handler)
acp_server.register(critic_agent_handler)



async def main():

    print("🚀 Starting ACP server...")

    await acp_server.serve(
        host="127.0.0.1",
        port=8903
    )



if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\n🛑 ACP server stopped by user.")