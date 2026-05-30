"""Knowledge graph foundation to connect trades, strategies, experiments, and reviews."""
import json
import os
from typing import Any, Dict, List, Optional

from config import KNOWLEDGE_GRAPH_PATH


class KnowledgeGraph:
    def __init__(self, path: Optional[str] = None):
        self.path = path or KNOWLEDGE_GRAPH_PATH
        self._ensure_file()
        self.graph = self._load_graph()

    def _ensure_file(self) -> None:
        if not os.path.exists(self.path):
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump({"nodes": [], "edges": []}, file)

    def _load_graph(self) -> Dict[str, List[Dict[str, Any]]]:
        with open(self.path, "r", encoding="utf-8") as file:
            return json.load(file)

    def _save_graph(self) -> None:
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.graph, file, indent=2)

    def add_node(self, node_id: str, node_type: str, attributes: Optional[Dict[str, Any]] = None) -> None:
        if any(node["node_id"] == node_id for node in self.graph["nodes"]):
            return
        self.graph["nodes"].append({"node_id": node_id, "node_type": node_type, "attributes": attributes or {}})
        self._save_graph()

    def add_edge(self, source: str, target: str, relation: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        self.graph["edges"].append({"source": source, "target": target, "relation": relation, "metadata": metadata or {}})
        self._save_graph()

    def find_related(self, node_id: str) -> List[Dict[str, Any]]:
        return [edge for edge in self.graph["edges"] if edge["source"] == node_id or edge["target"] == node_id]

    def query_nodes(self, node_type: str) -> List[Dict[str, Any]]:
        return [node for node in self.graph["nodes"] if node.get("node_type") == node_type]
