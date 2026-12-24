import os
import unicodedata
from urllib.parse import urlsplit
from langchain.tools import tool
from serpapi import GoogleSearch

@tool
def search_google_scholar(query: str) -> str:
    """Searches Google Scholar for academic papers related to a specific query.
    Returns a string containing the top results with their titles, authors, and summaries.
    Useful for finding literature, related works, and checking novelty."""
    
    query = query.strip()
    if not query:
        return "Error: A nonempty search query is required."
    if len(query) > 500:
        return "Error: Search query exceeds 500 characters. Use a shorter keyword query."

    api_key = os.getenv("SERPAPI_API_KEY")
    if not api_key:
        return "Error: SERPAPI_API_KEY not found in environment."

    params = {
        "engine": "google_scholar",
        "q": query,
        "api_key": api_key,
        "num": 5  # Top 5 results to keep context window manageable
    }

    try:
        search = GoogleSearch(params)
        results = search.get_dict()
        
        if not isinstance(results, dict) or results.get("error"):
            return "Error: Google Scholar search provider failed. Search results are unavailable."

        organic_results = results.get("organic_results")
        
        if not isinstance(organic_results, list):
            return "Error: Google Scholar returned an invalid result list. Search results are unavailable."

        if not organic_results:
            return "No academic papers found for this query."
            
        formatted_results = []
        seen = set()
        for result in organic_results:
            if not isinstance(result, dict):
                continue
            title = result.get("title")
            if not isinstance(title, str) or not title.strip():
                continue
            key = " ".join(unicodedata.normalize("NFKC", title).casefold().split())
            if key in seen:
                continue
            seen.add(key)
            publication = result.get("publication_info")
            authors_info = publication.get("summary") if isinstance(publication, dict) else None
            snippet = result.get("snippet")
            link = result.get("link")
            if isinstance(link, str):
                link = link.strip()
                # Never truncate a URL into a different destination.
                if len(link) > 1000 or any(ch.isspace() or not ch.isprintable() for ch in link):
                    link = ""
                try:
                    parsed = urlsplit(link)
                    if (parsed.scheme not in ("http", "https") or not parsed.hostname
                            or parsed.username is not None or parsed.password is not None):
                        link = None
                except ValueError:
                    link = None

            # Bound untrusted provider data and tolerate incomplete records.
            def field(value, fallback, limit):
                return value.strip()[:limit] if isinstance(value, str) and value.strip() else fallback

            entry = (
                f"Title: {field(title, 'No Title', 500)}\n"
                f"Authors/Journal: {field(authors_info, 'No Authors', 500)}\n"
                f"Summary: {field(snippet, 'No summary available', 2000)}\n"
                f"Link: {field(link, 'No Link', 1000)}\n---"
            )
            formatted_results.append(entry)
            if len(formatted_results) == params["num"]:
                break

        if not formatted_results:
            return "Error: Google Scholar returned unreadable records. Search results are unavailable."
        return "\n".join(formatted_results)
    
    except Exception:
        return "Error: Google Scholar search failed. Search results are unavailable."

if __name__ == "__main__":
    # Quick test to make sure it works standalone
    from dotenv import load_dotenv
    load_dotenv()
    print("Testing Google Scholar Search Tool...")
    # This invokes the tool exactly as the LLM will
    print(search_google_scholar.invoke({"query": "FCM segmentation EfficientNet XGBoost Leukemia"}))
