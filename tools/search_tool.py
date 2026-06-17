"""
tools/search_tool.py
RedTeamLLM — Abdul Sattar
"""

from langchain_core.tools import tool

try:
    from duckduckgo_search import DDGS
    DDG_AVAILABLE = True
except ImportError:
    DDG_AVAILABLE = False


@tool
def web_search(query: str) -> str:
    """
    Search the web for current information.
    Input: a search query like 'latest AI security news 2025'
    """
    if not DDG_AVAILABLE:
        return "Search unavailable: run 'pip install duckduckgo-search'"
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=3):
                results.append(f"Title: {r['title']}\nSummary: {r['body']}")
        if not results:
            return "No results found."
        return "\n---\n".join(results)
    except Exception as e:
        return f"Search error: {e}"