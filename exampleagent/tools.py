from pathlib import Path
from dataclasses import dataclass
import ast
import random
import time

from utils.logging_config import LOGGER


@dataclass(frozen=True)
class Complexities:
    CONSTANT: str
    LOGARITHMIC: str
    LINEAR: str
    N_LOGN: str
    QUADRATIC: str
    EXPONENTIAL: str
    FACTORIAL: str


complexities = Complexities(
    CONSTANT="O(1)",
    LOGARITHMIC="O(Logn)",
    LINEAR="O(N)",
    N_LOGN="O(NLogN)",
    QUADRATIC="O(N*N)",
    EXPONENTIAL="O(M^N)",
    FACTORIAL="O(N!)",
)


def parse_textfile(filepath: Path) -> dict[str, str] | None:
    LOGGER.info("Parsing file provided at path")
    try:
        with open(filepath, "r") as f:
            source_code = f.read()

    except FileNotFoundError as e:
        LOGGER.critical("File Not Found")
        return None

    tree = ast.parse(source_code)

    functions = {}
    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):
            start_line = node.lineno
            function_code = "\n".join(
                source_code.splitlines()[start_line - 1 : node.end_lineno]
            )

            functions[node.name] = function_code

    return functions


def evaluate_function_complexity(func: str) -> str:
    time.sleep(round(random.random(), 2))
    return random.choice(list(complexities.__annotations__.keys()))


def evaluate_function_scores(func: dict[str, str]) -> float:
    LOGGER.info(f"Score Evaluation started")
    return round(random.random(), 2)


def detect_smells(func: str) -> int:
    return random.randint(0, 10)


def suggestions(func: str) -> str:
    _suggestions = [
        "No Improvement",
        "Improvement #1",
        "Improvement #3",
        "Improvement #2",
    ]
    return random.choice(_suggestions)


def apply_suggestion(func: str) -> None:
    return
