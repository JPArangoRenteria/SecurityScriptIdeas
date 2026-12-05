#!/usr/bin/env python3
"""Website Graph Analyzer — crawl a site and visualize its link structure."""

from __future__ import annotations

import argparse
import logging
import time
import urllib.robotparser
from collections import deque
from urllib.parse import urljoin, urlparse

import networkx as nx
import requests
from bs4 import BeautifulSoup
from pyvis.network import Network

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

USER_AGENT = "SecurityScriptIdeas-WebsiteGraph/1.0"
TIMEOUT = 10


def normalize_url(base: str, link: str = "") -> str:
    """Resolve a link and remove fragments and trailing slashes."""
    if not link:
        link = base
    return urljoin(base, link.split("#", 1)[0]).rstrip("/")


def is_valid_scheme(url: str) -> bool:
    return urlparse(url).scheme in {"http", "https"}


def extract_links(url: str, timeout: int = TIMEOUT) -> list[str]:
    """Fetch a page and return normalized HTTP(S) links."""
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    links: list[str] = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if href.lower().startswith(("mailto:", "javascript:", "tel:")):
            continue
        link = normalize_url(url, href)
        if is_valid_scheme(link):
            links.append(link)
    return list(dict.fromkeys(links))


def allowed_by_robots(url: str) -> bool:
    """Check robots.txt; deny only when rules are available and disallow the URL."""
    parsed = urlparse(url)
    if not parsed.scheme or not parsed.netloc:
        return False

    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    robots = urllib.robotparser.RobotFileParser()
    robots.set_url(robots_url)
    try:
        robots.read()
        return robots.can_fetch(USER_AGENT, url)
    except (OSError, requests.RequestException):
        logging.debug("Could not read robots.txt for %s", robots_url)
        return True


def build_website_graph(
    start_url: str,
    max_pages: int = 100,
    max_depth: int = 2,
    same_domain: bool = True,
    delay: float = 0.5,
    respect_robots: bool = True,
) -> nx.DiGraph:
    """Crawl a website breadth-first and return a directed NetworkX graph."""
    max_pages = max(1, int(max_pages))
    max_depth = max(0, int(max_depth))
    start_url = normalize_url(start_url)

    if not is_valid_scheme(start_url):
        raise ValueError("The start URL must begin with http:// or https://")

    domain = urlparse(start_url).netloc.lower()
    graph = nx.DiGraph()
    queue = deque([(start_url, 0)])
    seen = {start_url}

    while queue and graph.number_of_nodes() < max_pages:
        url, depth = queue.popleft()
        if depth > max_depth:
            continue
        if respect_robots and not allowed_by_robots(url):
            logging.info("Blocked by robots.txt: %s", url)
            continue

        graph.add_node(url)
        try:
            links = extract_links(url)
        except requests.RequestException as exc:
            logging.warning("Could not fetch %s: %s", url, exc)
            links = []

        for link in links:
            if same_domain and urlparse(link).netloc.lower() != domain:
                continue

            graph.add_edge(url, link)
            if link not in seen and depth + 1 <= max_depth:
                seen.add(link)
                queue.append((link, depth + 1))

        if delay:
            time.sleep(delay)

    return graph


def classify_graph(graph: nx.Graph) -> str:
    """Return a useful connectivity classification."""
    if graph.number_of_nodes() == 0:
        return "Empty Graph"

    if graph.is_directed():
        if nx.is_strongly_connected(graph):
            return "Strongly Connected"
        if nx.is_weakly_connected(graph):
            return "Weakly Connected"
        return "Disconnected Directed Graph"

    if nx.is_tree(graph):
        return "Tree"
    if nx.is_bipartite(graph):
        return "Bipartite"
    if nx.is_connected(graph):
        return "Connected Graph"
    return "Disconnected Graph"


def graph_stats(graph: nx.Graph) -> dict:
    node_count = graph.number_of_nodes()
    degrees = dict(graph.degree())
    return {
        "classification": classify_graph(graph),
        "nodes": node_count,
        "edges": graph.number_of_edges(),
        "average_degree": round(sum(degrees.values()) / node_count, 3) if node_count else 0,
        "density": round(nx.density(graph), 4) if node_count else 0,
    }


def to_pyvis(graph: nx.Graph, height: str = "750px", width: str = "100%") -> Network:
    """Convert a NetworkX graph into an interactive PyVis network."""
    net = Network(height=height, width=width, directed=graph.is_directed())
    net.barnes_hut(gravity=-25000, central_gravity=0.1)

    degrees = dict(graph.degree())
    for node in graph.nodes:
        label = node if len(node) <= 60 else f"{node[:57]}…"
        size = 12 + min(degrees[node] * 3, 30)
        net.add_node(node, label=label, title=node, value=size)

    for source, target in graph.edges:
        net.add_edge(source, target)

    return net


def main() -> None:
    parser = argparse.ArgumentParser(description="Crawl a website and build an interactive link graph.")
    parser.add_argument("url", help="Starting HTTP(S) URL")
    parser.add_argument("--max-pages", type=int, default=100)
    parser.add_argument("--max-depth", type=int, default=2)
    parser.add_argument("--same-domain", action="store_true", help="Only follow links on the starting domain")
    parser.add_argument("--delay", type=float, default=0.5)
    parser.add_argument("--ignore-robots", action="store_true", help="Skip robots.txt restrictions")
    parser.add_argument("--output", default="graph.html")
    args = parser.parse_args()

    graph = build_website_graph(
        args.url,
        max_pages=args.max_pages,
        max_depth=args.max_depth,
        same_domain=args.same_domain,
        delay=args.delay,
        respect_robots=not args.ignore_robots,
    )

    print(graph_stats(graph))
    to_pyvis(graph).show(args.output)
    print(f"Interactive graph saved to {args.output}")


if __name__ == "__main__":
    main()
