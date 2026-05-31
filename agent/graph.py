from langgraph.graph import StateGraph, START, END
from agent.state import SocialMediaState
from agent.planner import planner_node
from agent.writer import writer_node
from agent.formatter import formatter_node
from agent.validator import validator_node
from agent.media_fetcher import media_fetcher_node


def build_graph():
    g = StateGraph(SocialMediaState)
    g.add_node("planner",   planner_node)
    g.add_node("writer",    writer_node)
    g.add_node("formatter", formatter_node)
    g.add_node("validator", validator_node)
    g.add_node("media",     media_fetcher_node)

    g.add_edge(START,       "planner")
    g.add_edge("planner",   "writer")
    g.add_edge("writer",    "formatter")
    g.add_edge("formatter", "validator")
    g.add_edge("validator", "media")
    g.add_edge("media",     END)

    return g.compile()
