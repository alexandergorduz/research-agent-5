import sys
from pathlib import Path
from datetime import datetime

from fastmcp import Client
from acp_sdk.server import agent
from acp_sdk.models import Message, MessagePart
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, HumanMessage

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import settings
from utils import mcp_tools_to_langchain_tools
from research_agent.system_prompts import RESEARCH_AGENT_SYSTEM_PROMPT




research_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



@agent(name="research_agent")
async def research_agent_handler(input: list[Message]):
    """
    Research agent that executes the provided research plan.
    """

    async with Client("http://127.0.0.1:8901/mcp") as search_tools_mcp_client:

        mcp_tools = await search_tools_mcp_client.list_tools()
        langchain_tools = mcp_tools_to_langchain_tools(search_tools_mcp_client, mcp_tools)

        research_agent_langchain_tools = [langchain_tool for langchain_tool in langchain_tools if langchain_tool.name in ["web_search", "read_url", "knowledge_search"]]

        research_agent = create_agent(
            model=research_agent_llm,
            tools=research_agent_langchain_tools,
            system_prompt=RESEARCH_AGENT_SYSTEM_PROMPT
        )

        request = input[-1].parts[0].content

        print(f"\n🔎 [research] request:\n{request}\n")

        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        result = await research_agent.ainvoke({
            "messages": [
                SystemMessage(content=f"Current datetime: {current_datetime}"),
                HumanMessage(content=request)
            ]
        })

        messages = result.get("messages", [])

        if not messages:
            print("⚠️ [research] research agent returned no messages")
            return "Research agent returned no response."

        last_content = str(messages[-1].content)

        print("✅ [research] response received")
        print(f"➡️ [research] preview: {last_content[:300]}")

        if len(last_content) > 300:
            print("... [truncated]")

        return Message(
            role="agent",
            parts=[MessagePart(content=last_content)]
        )