
from app.tools.search import search_web
from app.tools.read import open_url


available_tools = {
    "search_web": {
        "function": search_web,
        "duplicate_key": "query",
        "evidence_type": "search"
    },

    "open_url": {
        "function": open_url,
        "duplicate_key": "url",
        "evidence_type": "webpage"
    }
}



# Tool descriptions provided to the LLM
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the internet for information about a topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of search results"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_url",
            "description": "Open a webpage URL and extract its main readable article content. Use URLs returned by search_web.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL of the webpage to read"
                    }
                },
                "required": ["url"]
            }
        }
    }
]
