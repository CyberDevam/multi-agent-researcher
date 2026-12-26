from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

def sep(step):
  print("\n"+"-"*50)
  print(step)
  print("-"*50)


def run_research_agent(topic: str) -> dict:
  state = {}

  sep("Step 1 : Search agent is working ...")

  search_agent = build_search_agent()
  search_result = search_agent.invoke({
    "messages": [("user",f"Find recent, reliable and detailed information about: {topic}")]
  })

  state['search_result'] = search_result['messages'][-1].content

  print("\n search result ", state['search_result'])

  sep("Step 2 : Reader agent is scraping top resources ...")

  reader_agent = build_reader_agent()
  reader_result = reader_agent.invoke({
      "messages": [
        (
          "user",
          f"Based on the following search results about '{topic}', "
          f"pick the most relevant URL and scrape it for deeper content.\n\n"
          f"Search Results:\n{state['search_result'][:800]}"
        )
      ]
    })

  state['scraped_content'] = reader_result['messages'][-1].content

  print("\nscraped content: \n", state['scraped_content'])

  sep("Step 3 - Writer is drafting the report ...")

  research_combined = (
      f"SEARCH RESULTS : \n {state['search_result']} \n\n"
      f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
  )

  state["report"] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
  })

  print("\n Final Report\n",state['report'])

  sep("Step 4 - critic is reviewing the report")

  state["feedback"] = critic_chain.invoke({
    "report":state['report']
  })
  print("\n critic report \n", state['feedback'])

  return state





if __name__ == '__main__':
  topic = input("Enter Your research topic : ")
  run_research_agent(topic=topic)


