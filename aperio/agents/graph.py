"""LangGraph pipeline for the Aperio application agent.

Wires all agents into a StateGraph with three nodes:

    planner  ->  parallel_agents  ->  synthesis  ->  END

``run_pipeline`` is the public entry point.  It builds the graph, creates
an initial state from the provided arguments, and invokes the compiled
graph synchronously.
"""

from langgraph.graph import END, StateGraph

from aperio.agents.answer import run_answer_agent
from aperio.agents.cover_letter import run_cover_letter_agent
from aperio.agents.planner import run_planner
from aperio.agents.resume import run_resume_agent
from aperio.agents.state import AperioState, make_initial_state
from aperio.agents.synthesis import run_synthesis_agent


def parallel_agents(state: AperioState) -> dict:
    """Run resume, cover-letter, and answer agents, then merge outputs.

    Each sub-agent returns its own partial state dict.  This node
    combines the three outputs into a single update that the graph
    merges back into AperioState.
    """
    resume_out = run_resume_agent(state)
    cl_out = run_cover_letter_agent(state)
    answer_out = run_answer_agent(state)

    merged_scores = {
        **resume_out.get("confidence_scores", {}),
        **cl_out.get("confidence_scores", {}),
        **answer_out.get("confidence_scores", {}),
    }

    return {
        "resume_tailored": resume_out["resume_tailored"],
        "cover_letter": cl_out["cover_letter"],
        "ats_answers": answer_out["ats_answers"],
        "confidence_scores": merged_scores,
    }


def build_graph() -> StateGraph:
    """Construct and compile the Aperio agent pipeline graph.

    Returns a compiled ``StateGraph`` ready to be invoked.
    """
    g = StateGraph(AperioState)

    g.add_node("planner", run_planner)
    g.add_node("parallel_agents", parallel_agents)
    g.add_node("synthesis", run_synthesis_agent)

    g.set_entry_point("planner")
    g.add_edge("planner", "parallel_agents")
    g.add_edge("parallel_agents", "synthesis")
    g.add_edge("synthesis", END)

    return g.compile()


def run_pipeline(job_url: str, profile: dict, run_id: str) -> dict:
    """Execute the full Aperio pipeline end-to-end.

    Parameters
    ----------
    job_url : str
        URL of the job posting to apply to.
    profile : dict
        Candidate profile data (name, skills, experience, etc.).
    run_id : str
        Unique identifier for this pipeline run.

    Returns
    -------
    dict
        Final ``AperioState`` after all nodes have executed.
    """
    graph = build_graph()
    state = make_initial_state(job_url, profile, run_id)
    return graph.invoke(state)
