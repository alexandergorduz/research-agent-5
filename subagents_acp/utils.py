from typing import Optional
from pydantic import Field, create_model

from langchain_core.tools import StructuredTool




def mcp_tools_to_langchain_tools(mcp_client, mcp_tools):

    type_map = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool
    }

    langchain_tools = []

    for mcp_tool in mcp_tools:

        tool_name = mcp_tool.name
        tool_description = mcp_tool.description or tool_name

        tool_input_schema = mcp_tool.inputSchema or {}
        tool_input_properties = tool_input_schema.get("properties", {})
        tool_schema = tool_input_properties.get(
            "args",
            {"type": "object", "properties": {}, "required": []}
        )

        tool_properties = tool_schema.get("properties", {})
        tool_required = set(tool_schema.get("required", []))

        tool_fields = {}

        for field_name, field_property in tool_properties.items():

            if "anyOf" in field_property:

                any_of_types = [item.get("type") for item in field_property["anyOf"]]
                non_null_types = [item for item in any_of_types if item != "null"]

                if len(non_null_types) == 1 and "null" in any_of_types:
                    py_type = Optional[type_map.get(non_null_types[0], str)]

                elif len(non_null_types) == 1:
                    py_type = type_map.get(non_null_types[0], str)

                else:
                    py_type = str

            else:
                property_type = field_property.get("type")
                py_type = type_map.get(property_type, str)

            default = ... if field_name in tool_required else field_property.get("default")

            tool_fields[field_name] = (
                py_type,
                Field(
                    default=default,
                    description=field_property.get("description", "")
                )
            )

        args_schema = create_model(f"{tool_name}_args", **tool_fields)

        _name = tool_name
        _client = mcp_client

        async def _invoke(_name=_name, _client=_client, **kwargs):
            return str(await _client.call_tool(_name, {"args": kwargs}))

        langchain_tools.append(
            StructuredTool.from_function(
                coroutine=_invoke,
                name=tool_name,
                description=tool_description,
                args_schema=args_schema
            )
        )

    return langchain_tools