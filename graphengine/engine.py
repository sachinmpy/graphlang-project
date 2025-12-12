from typing_extensions import TypedDict
from typing import Callable
from typing import Dict
from typing import Self
from typing import Tuple

import uuid

from utils.logging_config import LOGGER
from .constants import START, END


class StateGraph:

    def __init__(self, state_model: TypedDict) -> None:
        self.nodes = {}
        self.edges = set()
        self.branches = {}
        self.state_model = state_model

        self._compiled = False
        self._edge_list = list()

    def add_node(self, node_name: str, action: Callable) -> Self:

        # TODO: add check for complied == True

        if not isinstance(node_name, str):
            raise ValueError(f"Node name must be string")

        if node_name == START or node_name == END:
            raise ValueError(f"Node {node_name} is reserved.")

        if node_name in self.nodes:
            raise ValueError(f"Node {node_name} already present")

        if action is None:
            raise RuntimeError

        LOGGER.info(f"Added Node {node_name}")
        self.nodes[node_name] = action
        return self

    def add_edge(self, start_key: str, end_key: str) -> Self:

        if isinstance(start_key, str):
            if start_key == END:
                raise ValueError("END cannot be start node")

            if end_key == START:
                raise ValueError("START cannot be end node")

        if start_key not in self.nodes and start_key != START:
            raise ValueError(f"Need to add `{start_key}` first")

        if end_key not in self.nodes and end_key != END:
            raise ValueError(f"Need to add `{end_key}` first")

        e = (start_key, end_key)
        self.edges.add(e)
        self._edge_list.append(e)
        LOGGER.info(f"Added Edge {e}")
        return self

    def add_conditional_edge(
        self, source: str, path: Callable[[TypedDict], str], path_map: Dict[str, str]
    ) -> Self:
        # TODO: Add helper method to check for correctnations of parameters

        LOGGER.info("Adding Condtional Edge...")
        self.branches[source] = path
        for key in path_map.keys():
            self.add_edge(source, key)

        return self
        LOGGER.info("Complete")

    def set_entry_point(self, key: str) -> Self:
        return self.add_edge(START, key)

    def set_finish_point(self, key: str) -> Self:
        return self.add_edge(key, END)

    def validate(self) -> Self:
        sources = {src for src, _ in self._edge_list}

        node_keys = self.nodes.keys()
        node_values = self.nodes.values()
        for source in sources:
            if source not in node_keys and source != START:
                raise ValueError(f"Edge starting from unknown node `{source}`")

        if START not in sources:
            raise ValueError(
                "No entry point found: graph must have atleast one START entry point"
            )

        targets = {end for _, end in self._edge_list}
        for target in targets:
            if target not in node_keys and target != END:
                print(target)
                raise ValueError(f"Edge ending at unkown node `{target}`")

        self._compiled = True
        return self

    def compile(self):
        self.validate()
        return WorkFlowEngine(
            self.state_model,
            self.nodes,
            self.edges,
            self.branches,
            self._edge_list
        )


class WorkFlowEngine:

    def __init__(self, state_model: StateGraph, nodes: dict, edges: set, branches: dict, edge_list: list) -> None:
        self.state_model = state_model
        self.uid = uuid.uuid4()
        self._results = list()
        self._edge_list = edge_list
        self.nodes = nodes
        self.edges = edges
        self.branches = branches

    def _get_initial_node(self) -> str:
        for start, node in self._edge_list:
            if start == START:
                return node

    def _get_next_node(self, node: str) -> str:
        # TODO: This function can introduce bugs
        for start, end in self._edge_list:
            if node == start:
                return end

        # TODO: Raise Exception here

    def invoke(self, state_model: TypedDict) -> TypedDict:

        # TODO: Check if state_model provided is same

        state = state_model
        current_node = self._get_initial_node()

        LOGGER.info("Invoking Workflow...")
        while current_node != END:
            node_func = self.nodes[current_node]
            try:
                state = node_func(state)
                LOGGER.info(f"Executed Node: {current_node}")
            except Exception as e:
                LOGGER.critical(e)
                break

            next_node = None

            if current_node in self.branches:
                next_node = self.branches[current_node](state)

            else:
                next_node = self._get_next_node(current_node)
            LOGGER.debug(f"Next Node {next_node}")
            current_node = next_node

        self._results.append(state)
        LOGGER.info("Workflow finished, appending results")
        return state

    def get_results(self):
        if self._results:
            return self._results[-1]
