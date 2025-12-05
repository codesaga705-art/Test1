from langchain_mcp_adapters.client import MultiServerMCPClient

async def get_data_fetch_tools(url):
    client = MultiServerMCPClient(
        {
            "Fetch-Data-Server": {
                "transport": "streamable_http",
                "url": url
            },
            
        }
    )
    tools = await client.get_tools()
    return tools