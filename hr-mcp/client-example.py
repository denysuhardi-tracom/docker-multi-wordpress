#!/usr/bin/env python3
"""
Example client for testing the Frappe HR MCP Server
This demonstrates how to interact with the MCP server programmatically
"""

import asyncio
import json
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    """Example client demonstrating MCP server usage"""

    # For HTTP transport, you would use:
    # from mcp.client.http import http_client
    # async with http_client("https://hr.mcp.tattva.cloud") as (read, write):
    #     async with ClientSession(read, write) as session:
    #         await session.initialize()

    # For local testing with stdio transport:
    server_params = StdioServerParameters(
        command="python",
        args=["server.py"],
        env={
            "FRAPPE_URL": "https://shivankittech.frappehr.com",
            "FRAPPE_API_KEY": "your_api_key",
            "FRAPPE_API_SECRET": "your_api_secret"
        }
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()

            print("Connected to Frappe HR MCP Server!")
            print("\n" + "="*60)

            # Example 1: List available tools
            print("\n1. Listing available tools...")
            tools = await session.list_tools()
            print(f"Found {len(tools.tools)} tools:")
            for tool in tools.tools[:5]:  # Show first 5
                print(f"  - {tool.name}: {tool.description}")
            print(f"  ... and {len(tools.tools) - 5} more tools")

            # Example 2: List employees
            print("\n" + "="*60)
            print("\n2. Fetching employees...")
            result = await session.call_tool(
                "list_employees",
                arguments={
                    "limit_page_length": 5,
                    "fields": "name,employee_name,department,designation"
                }
            )
            print("Employees:")
            employees = json.loads(result.content[0].text)
            print(json.dumps(employees, indent=2))

            # Example 3: Get leave applications
            print("\n" + "="*60)
            print("\n3. Fetching recent leave applications...")
            result = await session.call_tool(
                "list_leave_applications",
                arguments={
                    "status": "Open",
                    "limit": 5
                }
            )
            print("Leave Applications:")
            leave_apps = json.loads(result.content[0].text)
            print(json.dumps(leave_apps, indent=2))

            # Example 4: Get departments
            print("\n" + "="*60)
            print("\n4. Fetching departments...")
            result = await session.call_tool("list_departments", arguments={})
            print("Departments:")
            departments = json.loads(result.content[0].text)
            print(json.dumps(departments, indent=2))

            # Example 5: Use a prompt
            print("\n" + "="*60)
            print("\n5. Getting onboarding prompt...")
            prompts = await session.list_prompts()
            print(f"Found {len(prompts.prompts)} prompts:")
            for prompt in prompts.prompts:
                print(f"  - {prompt.name}: {prompt.description}")

            # Example 6: Access a resource
            print("\n" + "="*60)
            print("\n6. Fetching employee schema...")
            resources = await session.list_resources()
            print(f"Found {len(resources.resources)} resources:")
            for resource in resources.resources:
                print(f"  - {resource.uri}: {resource.description}")

            if resources.resources:
                # Read the first resource
                resource_content = await session.read_resource(resources.resources[0].uri)
                print(f"\nResource content preview:")
                content = json.loads(resource_content.contents[0].text)
                print(json.dumps(content, indent=2)[:500] + "...")

            print("\n" + "="*60)
            print("\nClient examples completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
