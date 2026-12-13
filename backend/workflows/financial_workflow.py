from time import perf_counter
from uuid import uuid4

from langgraph.graph import END, START, StateGraph

from backend.agents.nodes.enquiry_agent import enquiry_agent
from backend.agents.nodes.escalation_agent import escalation_agent
from backend.agents.nodes.general_agent import general_agent
from backend.agents.nodes.intent_classifier import intent_classifier
from backend.agents.nodes.lead_agent import lead_agent
from backend.agents.nodes.rag_agent import rag_agent
from backend.agents.nodes.response_validator import response_validator
from backend.agents.nodes.safety_agent import safety_agent
from backend.agents.state import AgentState
from backend.models.agent import AgentIntent, AgentRequest


def route_after_safety(state: AgentState) -> str:
    safety = state.get("safety")

    if (
        safety is None
        or not safety.is_safe
        or state.get("requires_human")
    ):
        return "escalation"

    return "classifier"


def route_after_classification(state: AgentState) -> str:
    classification = state.get("classification")

    if classification is None or state.get("requires_human"):
        return "escalation"

    routes = {
        AgentIntent.FINANCIAL_QUERY: "rag",
        AgentIntent.CUSTOMER_ENQUIRY: "enquiry",
        AgentIntent.LEAD_MANAGEMENT: "lead",
        AgentIntent.GENERAL_QUERY: "general",
        AgentIntent.HUMAN_ESCALATION: "escalation",
    }

    return routes.get(classification.intent, "escalation")


def route_after_task(state: AgentState) -> str:
    if state.get("requires_human"):
        return "escalation"

    return "validator"


def build_workflow():
    graph = StateGraph(AgentState)

    graph.add_node("safety", safety_agent)
    graph.add_node("classifier", intent_classifier)
    graph.add_node("rag", rag_agent)
    graph.add_node("enquiry", enquiry_agent)
    graph.add_node("lead", lead_agent)
    graph.add_node("general", general_agent)
    graph.add_node("escalation", escalation_agent)
    graph.add_node("validator", response_validator)

    graph.add_edge(START, "safety")

    graph.add_conditional_edges(
        "safety",
        route_after_safety,
        {
            "classifier": "classifier",
            "escalation": "escalation",
        },
    )

    graph.add_conditional_edges(
        "classifier",
        route_after_classification,
        {
            "rag": "rag",
            "enquiry": "enquiry",
            "lead": "lead",
            "general": "general",
            "escalation": "escalation",
        },
    )

    for node in ["rag", "enquiry", "lead", "general"]:
        graph.add_conditional_edges(
            node,
            route_after_task,
            {
                "escalation": "escalation",
                "validator": "validator",
            },
        )

    graph.add_edge("escalation", "validator")
    graph.add_edge("validator", END)

    return graph.compile()


financial_workflow = build_workflow()


def run_financial_workflow(message: str) -> AgentState:
    request = AgentRequest(message=message)
    start_time = perf_counter()

    initial_state: AgentState = {
        "request_id": str(uuid4()),
        "message": request.message,
        "execution_steps": [],
        "sources": [],
        "enquiry_data": {},
        "lead_data": {},
        "total_tokens": 0,
        "requires_human": False,
        "requires_confirmation": False,
        "error": None,
    }

    result = financial_workflow.invoke(initial_state)

    result["latency_ms"] = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    return result
