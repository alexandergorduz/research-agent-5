import sys
from pathlib import Path

import trafilatura
from ddgs import DDGS

from fastmcp.tools import tool

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import MAX_SEARCH_RESULTS, MAX_URL_CONTENT_LENGTH
from utils.retriever import get_retriever
from schemas import WebSearchSchema, ReadUrlSchema, KnowledgeSearchSchema




retriever = get_retriever()



@tool
def web_search(args: WebSearchSchema) -> str:
    """
    Search the web for the given query.

    Use this tool to search the web for information.
    """

    query = args.query
    max_results = args.max_results

    limit = min(max_results, MAX_SEARCH_RESULTS)

    print(f"\n🔍 [web_search] query='{query}' | max_results={limit}")

    try:

        results = DDGS().text(query, max_results=limit)

    except Exception as e:
        print(f"❌ [web_search] error: {e}")
        return f"Web search failed: {e}."

    if not results:
        print("⚠️ [web_search] no results")
        return "Web search returned no results."

    print(f"✅ [web_search] found {len(results)} results")

    preview = results[0]
    print(f"➡️ first result: {preview['title']}")

    return "\n\n".join([f"Title: {result['title']}\nURL: {result['href']}\nSnippet: {result['body']}" for result in results])



@tool
def read_url(args: ReadUrlSchema) -> str:
    """
    Read the content of the given URL.

    Use this tool to read the content of a given URL.
    """

    url = args.url

    print(f"\n🌐 [read_url] fetching: {url}")

    try:

        downloaded = trafilatura.fetch_url(url)

    except Exception as e:
        print(f"❌ [read_url] fetch error: {e}")
        return f"URL fetch failed: {e}. URL: {url}."

    if downloaded is None:
        print("⚠️ [read_url] empty response")
        return f"Download failed (no response body). The server may block bots, require cookies, or the URL may be wrong. URL: {url}."

    try:

        text = trafilatura.extract(downloaded)

    except Exception as e:
        print(f"❌ [read_url] extract error: {e}")
        return f"URL extract failed: {e}. URL: {url}."

    if text is None:
        print("⚠️ [read_url] no extractable text")
        return f"No extractable article text (empty page, heavy JavaScript app, or non-HTML). URL: {url}."

    print(f"✅ [read_url] extracted {len(text)} chars")

    return text[:MAX_URL_CONTENT_LENGTH]



@tool
def knowledge_search(args: KnowledgeSearchSchema) -> str:
    """
    Search the knowledge base for a given query.

    Use this tool to search the knowledge base information.
    """

    query = args.query

    print(f"\n📚 [knowledge_search] query='{query}'")

    documents = retriever.invoke(query)

    if not documents:
        print("⚠️ [knowledge_search] no results")
        return "No relevant passages found in the knowledge base."

    print(f"✅ [knowledge_search] found {len(documents)} documents")

    preview = documents[0].page_content[:200].replace("\n", " ")
    print(f"➡️ first doc preview: {preview}...")

    blocks = []

    for i, document in enumerate(documents, start=1):

        blocks.append(f"[{i}]\n{document.page_content}\n(metadata: {document.metadata})")

    return "\n\n".join(blocks)