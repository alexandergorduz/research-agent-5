from typing import Any

from acp_sdk.client import Client as SubagentsAcpClient
from fastmcp import Client as ReportToolsMcpClient
from langchain_core.tools import tool

from supervisor.schemas import PlanSchema, ResearchSchema, CritiqueSchema, WriteReportSchema




@tool(args_schema=PlanSchema)
async def plan(**kwargs: dict[str, Any]) -> str:
    """
    Planner agent as a tool.
    """

    async with SubagentsAcpClient(base_url="http://127.0.0.1:8903", headers={"content-type": "application/json"}) as subagents_acp_client:

        request = kwargs["request"]

        print(f"\n🧭 [plan] request:\n{request}\n")

        run = await subagents_acp_client.run_sync(request, agent="planner_agent")

        run.raise_for_status()

        if not run.output:
            print("⚠️ [plan] planner returned no output")
            return "Planner agent returned no output."

        agent_messages = [
            message
            for message in run.output
            if getattr(message, "role", None) == "agent/planner_agent"
        ]

        if not agent_messages:
            print("⚠️ [plan] planner returned no agent messages")
            return "Planner agent returned no agent messages."

        last_message = agent_messages[-1]

        if not last_message.parts:
            print("⚠️ [plan] planner returned no agent message parts")
            return "Planner agent returned no agent message parts."

        contents = []

        for part in last_message.parts:

            content = getattr(part, "content", None)

            if content is None:
                continue

            if isinstance(content, str):
                contents.append(content)

            else:
                contents.append(str(content))

        if not contents:
            print("⚠️ [plan] planner returned empty content")
            return "Planner agent returned empty content."

        plan_result = "\n".join(contents)

        print("✅ [plan] plan result received")

        return plan_result



@tool(args_schema=ResearchSchema)
async def research(**kwargs: dict[str, Any]) -> str:
    """
    Research agent as a tool.
    """

    async with SubagentsAcpClient(base_url="http://127.0.0.1:8903", headers={"content-type": "application/json"}) as subagents_acp_client:

        request = kwargs["request"]

        print(f"\n🔎 [research] request:\n{request}\n")

        run = await subagents_acp_client.run_sync(request, agent="research_agent")

        run.raise_for_status()

        if not run.output:
            print("⚠️ [research] research returned no output")
            return "Research agent returned no output."

        agent_messages = [
            message
            for message in run.output
            if getattr(message, "role", None) == "agent/research_agent"
        ]

        if not agent_messages:
            print("⚠️ [research] research returned no agent messages")
            return "Research agent returned no agent messages."

        last_message = agent_messages[-1]

        if not last_message.parts:
            print("⚠️ [research] research returned no agent message parts")
            return "Research agent returned no agent message parts."

        contents = []

        for part in last_message.parts:

            content = getattr(part, "content", None)

            if content is None:
                continue

            if isinstance(content, str):
                contents.append(content)

            else:
                contents.append(str(content))

        if not contents:
            print("⚠️ [research] research returned empty content")
            return "Research agent returned empty content."

        research_result = "\n".join(contents)

        print("✅ [research] research result received")

        return research_result



@tool(args_schema=CritiqueSchema)
async def critique(**kwargs: dict[str, Any]) -> str:
    """
    Critic agent as a tool.
    """

    async with SubagentsAcpClient(base_url="http://127.0.0.1:8903", headers={"content-type": "application/json"}) as subagents_acp_client:

        findings = kwargs["findings"]

        print(f"\n🧪 [critique] findings preview:\n{findings[:500]}")

        if len(findings) > 500:
            print("... [truncated]")

        print()

        run = await subagents_acp_client.run_sync(findings, agent="critic_agent")

        run.raise_for_status()

        if not run.output:
            print("⚠️ [critique] critic returned no output")
            return "Critic agent returned no output."

        agent_messages = [
            message
            for message in run.output
            if getattr(message, "role", None) == "agent/critic_agent"
        ]

        if not agent_messages:
            print("⚠️ [critique] critic returned no agent messages")
            return "Critic agent returned no agent messages."

        last_message = agent_messages[-1]

        if not last_message.parts:
            print("⚠️ [critique] critic returned no agent message parts")
            return "Critic agent returned no agent message parts."

        contents = []

        for part in last_message.parts:

            content = getattr(part, "content", None)

            if content is None:
                continue

            if isinstance(content, str):
                contents.append(content)

            else:
                contents.append(str(content))

        if not contents:
            print("⚠️ [critique] critic returned empty content")
            return "Critic agent returned empty content."

        critique_result = "\n".join(contents)

        print("✅ [critique] critique result received")

        return critique_result



@tool(args_schema=WriteReportSchema)
async def write_report(**kwargs: dict[str, Any]) -> str:
    """
    Save a research report as a Markdown file on disk.

    ALWAYS USE THIS TOOL TO SAVE A RESEARCH REPORT AS A MARKDOWN FILE ON DISK.
    """

    async with ReportToolsMcpClient("http://127.0.0.1:8902/mcp") as report_tools_mcp_client:

        filename = kwargs["filename"]
        content = kwargs["content"]

        print(f"\n📝 [write_report] filename: {filename}")
        print(f"➡️ [write_report] content preview:\n{content[:500]}")

        if len(content) > 500:
            print("... [truncated]")

        print()

        resolved_path = await report_tools_mcp_client.call_tool_mcp("write_report", {"args": {"filename": filename, "content": content}})

        print(f"✅ [write_report] saved to: {resolved_path}")

        return str(resolved_path)