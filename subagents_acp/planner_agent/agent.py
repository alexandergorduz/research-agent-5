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
from planner_agent.schemas import ResearchPlan
from planner_agent.system_prompts import PLANNER_AGENT_SYSTEM_PROMPT




planner_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



@agent(name="planner_agent")
async def planner_agent_handler(input: list[Message]):
    """
    Planner agent that converts user request into a research plan.
    """

    async with Client("http://127.0.0.1:8901/mcp") as search_tools_mcp_client:

        mcp_tools = await search_tools_mcp_client.list_tools()
        langchain_tools = mcp_tools_to_langchain_tools(search_tools_mcp_client, mcp_tools)

        planner_agent_langchain_tools = [langchain_tool for langchain_tool in langchain_tools if langchain_tool.name in ["web_search", "knowledge_search"]]

        planner_agent = create_agent(
            model=planner_agent_llm,
            tools=planner_agent_langchain_tools,
            system_prompt=PLANNER_AGENT_SYSTEM_PROMPT,
            response_format=ResearchPlan
        )

        request = input[-1].parts[0].content

        print(f"\n🧭 [plan] request:\n{request}\n")

        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        result = await planner_agent.ainvoke({
            "messages": [
                SystemMessage(content=f"Current datetime: {current_datetime}"),
                HumanMessage(content=request)
            ]
        })

        plan = result.get("structured_response")

        if plan is None:
            print("⚠️ [plan] planner returned no structured response")
            return "Planner agent returned no response."

        print("✅ [plan] structured response received")
        print(f"➡️ [plan] goal: {getattr(plan, 'goal', 'N/A')}")

        return Message(
            role="agent",
            parts=[MessagePart(content=plan.model_dump_json(indent=2, ensure_ascii=False))]
        )