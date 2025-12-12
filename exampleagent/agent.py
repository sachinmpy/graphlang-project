from typing_extensions import TypedDict
from pathlib import Path
from graphengine.engine import WorkFlowEngine, StateGraph
from .tools import (
    parse_textfile,
    evaluate_function_complexity,
    evaluate_function_scores,
    detect_smells,
    suggestions,
    apply_suggestion
)

from utils.logging_config import LOGGER

from graphengine.constants import START, END

class CodeReviewAgentState(TypedDict):
    file_path: str | Path
    functions_extracted: dict[str, str] | None
    successful_extraction: bool
    function_complexities: dict[str, str] | None

    issues: dict[str, int] | None
    suggestions: dict[str, str] | None

    quality_threshold: float
    current_quality_score: float | None

    final_message: str | None


def function_extraction_node(state: CodeReviewAgentState) -> CodeReviewAgentState:
    functions = parse_textfile(state["file_path"])

    if not functions:
        state["successful_extraction"] = False
        state["final_message"] = "File not found on given path"
        return state

    state["functions_extracted"] = functions
    state["successful_extraction"] = True

    return state


def evaluate_function_complexities_node(
    state: CodeReviewAgentState,
) -> CodeReviewAgentState:

    _complexity = {}
    for func, code in state["functions_extracted"].items():
        _complexity[func] = evaluate_function_complexity(code)
    print("Finished")
    state["function_complexities"] = _complexity
    LOGGER.info("Function Evaluation Completed")
    return state


def evaluate_score_node(state: CodeReviewAgentState) -> CodeReviewAgentState:
    score = evaluate_function_scores(state["function_complexities"])
    state["current_quality_score"] = score
    return state


def detect_issue_node(state: CodeReviewAgentState) -> CodeReviewAgentState:
    _issues = {}
    for func, code in state["functions_extracted"].items():
        _issues[func] = detect_smells(code)

    state["issues"] = _issues
    return state


def suggest_improvement_node(state: CodeReviewAgentState) -> CodeReviewAgentState:
    _suggestions = {}
    for func, code in state["issues"].items():
        _suggestions[func] = suggestions(state["functions_extracted"][func])

    state["suggestions"] = _suggestions
    return state


def apply_suggested_improvement_node(
    state: CodeReviewAgentState,
) -> CodeReviewAgentState:

    for func, code in state["suggestions"].items():
        apply_suggestion(func)

    return state


def create_agent() -> WorkFlowEngine:
    workflow = StateGraph(CodeReviewAgentState)

    workflow.add_node("function_extraction", function_extraction_node)
    workflow.add_node(
        "evaluate_function_complexities", evaluate_function_complexities_node
    )
    workflow.add_node("evaluate_score", evaluate_score_node)
    workflow.add_node("detect_issue", detect_issue_node)
    workflow.add_node("suggest_improvement", suggest_improvement_node)
    workflow.add_node("apply_suggested_improvement", apply_suggested_improvement_node)

    workflow.set_entry_point("function_extraction")
    workflow.add_conditional_edge(
        "function_extraction",
        route_function_extraction_node,
        {
            "evaluate_function_complexities": "evaluate_function_complexities",
            END: END
        },
    )
    workflow.add_edge("evaluate_function_complexities", "evaluate_score")
    workflow.add_conditional_edge(
        "evaluate_score",
        route_evaluate_score_node,
        {"detect_issue": "detect_issue", END: END},
    )
    workflow.add_edge("detect_issue", "suggest_improvement")
    workflow.add_edge("suggest_improvement", "apply_suggested_improvement")
    workflow.add_edge("apply_suggested_improvement", "evaluate_function_complexities")

    return workflow.compile()


def route_function_extraction_node(state: CodeReviewAgentState) -> str:
    if not state["successful_extraction"]:
        return END

    return "evaluate_function_complexities"


def route_evaluate_score_node(state: CodeReviewAgentState) -> str:
    if state["current_quality_score"] >= state["quality_threshold"]:
        state["final_message"] = "Code Quality threshold met"
        return END

    return "detect_issue"
