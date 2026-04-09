import asyncio

from fastmcp import Client

TRANSPORT = "http"
URL = "src/atlas/server.py" if TRANSPORT == "stdio" else "http://localhost:3000/mcp"


async def main() -> None:
    async with Client(URL) as client:
        tools = await client.list_tools()
        print(f"Tools: \n{tools}\n")

        result = await client.call_tool(
            "search_arxiv_papers",
            {"title": "quantum"},
        )
        print(result)


asyncio.run(main())
