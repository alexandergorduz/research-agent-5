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
from critic_agent.schemas import CritiqueResult
from critic_agent.system_prompts import CRITIC_AGENT_SYSTEM_PROMPT




critic_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



@agent(name="critic_agent")
async def critic_agent_handler(input: list[Message]):
    """
    Critic agent that evaluates the provided findings for quality, evidence, and completeness.
    """

    async with Client("http://127.0.0.1:8901/mcp") as search_tools_mcp_client:

        mcp_tools = await search_tools_mcp_client.list_tools()
        langchain_tools = mcp_tools_to_langchain_tools(search_tools_mcp_client, mcp_tools)

        critic_agent_langchain_tools = [langchain_tool for langchain_tool in langchain_tools if langchain_tool.name in ["web_search", "read_url", "knowledge_search"]]

        critic_agent = create_agent(
            model=critic_agent_llm,
            tools=critic_agent_langchain_tools,
            system_prompt=CRITIC_AGENT_SYSTEM_PROMPT,
            response_format=CritiqueResult
        )

        findings = input[-1].parts[0].content

        print(f"\n🧪 [critique] findings preview:\n{findings[:500]}")

        if len(findings) > 500:
            print("... [truncated]")

        print()

        current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        result = await critic_agent.ainvoke({
            "messages": [
                SystemMessage(content=f"Current datetime: {current_datetime}"),
                HumanMessage(content=findings)
            ]
        })

        verdict = result.get("structured_response")

        if verdict is None:
            print("⚠️ [critique] critic returned no structured response")
            return "Critic agent returned no response."

        print("✅ [critique] structured response received")
        print(f"➡️ [critique] verdict: {getattr(verdict, 'verdict', 'N/A')}")
        print(f"➡️ [critique] is_fresh: {getattr(verdict, 'is_fresh', 'N/A')}")
        print(f"➡️ [critique] is_complete: {getattr(verdict, 'is_complete', 'N/A')}")
        print(f"➡️ [critique] is_well_structured: {getattr(verdict, 'is_well_structured', 'N/A')}")

        return Message(
            role="agent",
            parts=[MessagePart(content=verdict.model_dump_json(indent=2, ensure_ascii=False))]
        )