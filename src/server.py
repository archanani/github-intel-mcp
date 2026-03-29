import httpx
from fastmcp import FastMCP
from datetime import datetime, timedelta

mcp = FastMCP("GitHub Dev Intelligence")

BASE = "https://api.github.com"
HEADERS = {"Accept": "application/vnd.github+json"}

# ── HELPER ────────────────────────────────────────────────

async def gh_get(url: str, params: dict = {}) -> dict:
    """Make a GET request to GitHub API."""
    async with httpx.AsyncClient() as client:
        r = await client.get(url, headers=HEADERS, params=params, timeout=10)
        r.raise_for_status()
        return r.json()

# ── TOOLS ─────────────────────────────────────────────────

@mcp.tool
async def trending_repos(language: str = "", since: str = "weekly") -> list:
    """
    Get trending GitHub repositories right now.
    Args:
        language: Filter by programming language e.g. 'python', 'javascript' (optional)
        since: 'daily', 'weekly', or 'monthly'
    """
    days = {"daily": 1, "weekly": 7, "monthly": 30}.get(since, 7)
    date_from = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")

    query = f"created:>{date_from} stars:>50"
    if language:
        query += f" language:{language}"

    data = await gh_get(f"{BASE}/search/repositories", {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": 10
    })

    return [
        {
            "name": r["full_name"],
            "description": r["description"],
            "stars": r["stargazers_count"],
            "language": r["language"],
            "url": r["html_url"],
            "topics": r["topics"]
        }
        for r in data.get("items", [])
    ]


@mcp.tool
async def repo_details(owner: str, repo: str) -> dict:
    """
    Get detailed info about any GitHub repository.
    Args:
        owner: GitHub username or org (e.g. 'microsoft')
        repo: Repository name (e.g. 'vscode')
    """
    data = await gh_get(f"{BASE}/repos/{owner}/{repo}")

    return {
        "name": data["full_name"],
        "description": data["description"],
        "stars": data["stargazers_count"],
        "forks": data["forks_count"],
        "open_issues": data["open_issues_count"],
        "language": data["language"],
        "topics": data["topics"],
        "license": data["license"]["name"] if data.get("license") else "None",
        "last_updated": data["updated_at"],
        "homepage": data.get("homepage"),
        "url": data["html_url"]
    }


@mcp.tool
async def hot_skills_this_week() -> dict:
    """
    Analyze what programming languages and topics are trending
    this week — great for knowing what skills are in demand.
    """
    date_from = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")

    languages = ["python", "javascript", "typescript", "rust", "go", "java"]
    results = {}

    async with httpx.AsyncClient() as client:
        for lang in languages:
            r = await client.get(
                f"{BASE}/search/repositories",
                headers=HEADERS,
                params={
                    "q": f"created:>{date_from} language:{lang} stars:>20",
                    "sort": "stars",
                    "per_page": 1
                }
            )
            data = r.json()
            results[lang] = data.get("total_count", 0)

    ranked = sorted(results.items(), key=lambda x: x[1], reverse=True)
    return {
        "ranked_languages": ranked,
        "analysis_period": "last 7 days",
        "tip": f"Top language this week: {ranked[0][0].upper()} with {ranked[0][1]} new repos"
    }


@mcp.tool
async def search_repos(keyword: str, language: str = "") -> list:
    """
    Search GitHub repositories by keyword/topic.
    Args:
        keyword: Topic or technology to search (e.g. 'mcp', 'llm', 'fastapi')
        language: Optional language filter
    """
    query = keyword
    if language:
        query += f" language:{language}"

    data = await gh_get(f"{BASE}/search/repositories", {
        "q": query,
        "sort": "stars",
        "order": "desc",
        "per_page": 8
    })

    return [
        {
            "name": r["full_name"],
            "description": r["description"],
            "stars": r["stargazers_count"],
            "language": r["language"],
            "url": r["html_url"]
        }
        for r in data.get("items", [])
    ]


@mcp.tool
async def developer_profile(username: str) -> dict:
    """
    Get a GitHub developer's public profile and activity summary.
    Args:
        username: GitHub username (e.g. 'torvalds')
    """
    user = await gh_get(f"{BASE}/users/{username}")
    repos = await gh_get(f"{BASE}/users/{username}/repos", {
        "sort": "stars", "per_page": 5
    })

    top_repos = [
        {"name": r["name"], "stars": r["stargazers_count"], "language": r["language"]}
        for r in repos
    ]

    return {
        "name": user.get("name"),
        "username": username,
        "bio": user.get("bio"),
        "public_repos": user["public_repos"],
        "followers": user["followers"],
        "following": user["following"],
        "location": user.get("location"),
        "top_repos": top_repos,
        "profile_url": user["html_url"]
    }


# ── RESOURCE ──────────────────────────────────────────────

@mcp.resource("github://status")
async def github_api_status() -> str:
    """Check if GitHub API is reachable and show rate limit info."""
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE}/rate_limit", headers=HEADERS)
        data = r.json()
    core = data["resources"]["core"]
    search = data["resources"]["search"]
    return (
        f"GitHub API Status: OK\n"
        f"Core requests remaining: {core['remaining']}/{core['limit']}\n"
        f"Search requests remaining: {search['remaining']}/{search['limit']}"
    )


# ── PROMPT ────────────────────────────────────────────────

@mcp.prompt
def career_skill_advisor() -> str:
    """Advise on what skills to learn based on GitHub trends."""
    return """
    Please help me figure out what to learn next for my tech career.

    Steps:
    1. Use hot_skills_this_week to see what languages are trending
    2. Use trending_repos to find the most starred new projects
    3. Based on the data, recommend the top 3 skills I should focus on
    4. Suggest 2 trending GitHub projects I should study or contribute to
    """


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
    #To run via claude uncomment below line
    #mcp.run(transport="stdio")