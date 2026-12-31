"""Run five representative retrieval demonstrations through the real MCP stdio connection."""
import asyncio,json,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[1]
CASE=[
 ("Premium hospital website","search_design_patterns","hospital hero appointment form responsive"),
 ("Cinematic animated landing page","search_animation_patterns","scroll GSAP cinematic 3D"),
 ("Complex React web application","search_design_patterns","react dashboard state admin"),
 ("Professional product advertisement","search_video_techniques","product advertisement commercial storyboard"),
 ("Website and video campaign","search_knowledge","website and video combined media sync"),
]
async def main():
 async with stdio_client(StdioServerParameters(command=sys.executable,args=[str(ROOT/"run_server.py")])) as (read,write):
  async with ClientSession(read,write) as s:
   await s.initialize()
   print("# Real MCP retrieval demonstration\n")
   for title,tool,q in CASE:
    r=await s.call_tool(tool,{"query":q,"limit":3})
    if r.isError:raise RuntimeError(r.content)
    p=r.structuredContent or json.loads(r.content[0].text)
    print(f"## {title}\n\nTool: `{tool}` | Query: {q}\n")
    for item in p["results"]:
     print(f"- **{item['title']}** (`{item['id']}`) — {item['description']}")
    print()
if __name__=="__main__":asyncio.run(main())
