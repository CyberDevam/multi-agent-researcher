# load all the libraries
from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print
load_dotenv()


# Creating tavily client
tavily = TavilyClient(api_key=os.environ['TAVILY_API_KEY'])


# tool 1 - web search
@tool
def web_search(query: str) -> str:
  """Search the web for recent and reliable information on a topic. Returns Titles, URLs and snippets"""

  results = tavily.search(query=query,max_results=5)

  out = []
  for r in results['results']:
    out.append(
      f"Title : {r['title']}\nURL : {r['url']}\nSnippet : {r['content'][:300]}\n"
    )

  return "\n----\n".join(out)



@tool
def scrape_url(url: str) -> str:
  """Scrape the URL and return the clean text content for deeper reading"""

  try:
    resp = requests.get(url,timeout=8, headers={"User-Agent":"Mozilla/5.0"})
    soup = BeautifulSoup(resp.text,"html.parser")
    for tag in soup(['script','style','nav','footer']):
      tag.decompose()
    return soup.get_text(separator=" ",strip=True)[:3000]
  except Exception as e:
    return f"Could not scrape the url {url}\n error occured - {str(e)}"
