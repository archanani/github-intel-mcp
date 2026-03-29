# python
# File: tests/run_local.py
import asyncio
import json
from src import server

async def main():
    print("Calling hot_skills_this_week()...")
    hot = await server.hot_skills_this_week()
    print(json.dumps(hot, indent=2))

    print("\nCalling trending_repos(language='python')...")
    repos = await server.trending_repos(language="python", since="weekly")
    print(json.dumps(repos, indent=2))

    print("\nCalling developer_profile(username='torvalds')...")
    profile = await server.developer_profile("torvalds")
    print(json.dumps(profile, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
