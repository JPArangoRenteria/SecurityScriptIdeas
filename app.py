#!/usr/bin/env python3
"""Streamlit demo for the Website Graph Analyzer."""

import os
import tempfile

import streamlit as st
import streamlit.components.v1 as components

from website_graph import build_website_graph, graph_stats, to_pyvis

st.set_page_config(page_title="Website Graph Analyzer", page_icon="🕸️", layout="wide")

st.title("🕸️ Website Graph Analyzer")
st.caption("Crawl a public website and explore its internal link structure.")

with st.sidebar:
    st.header("Crawl settings")
    start_url = st.text_input("Starting URL", "https://example.com")
    max_pages = st.slider("Maximum pages", 10, 300, 100, 10)
    max_depth = st.slider("Maximum depth", 1, 4, 2)
    same_domain = st.checkbox("Restrict to starting domain", True)
    respect_robots = st.checkbox("Respect robots.txt", True)
    delay = st.slider("Delay between requests", 0.0, 2.0, 0.5, 0.1)

if st.button("Analyze website", type="primary", use_container_width=True):
    if not start_url.startswith(("http://", "https://")):
        st.error("Enter a valid URL beginning with http:// or https://")
    else:
        with st.spinner("Crawling pages and building the graph…"):
            try:
                graph = build_website_graph(
                    start_url,
                    max_pages=max_pages,
                    max_depth=max_depth,
                    same_domain=same_domain,
                    delay=delay,
                    respect_robots=respect_robots,
                )
                stats = graph_stats(graph)
            except Exception as exc:
                st.error(f"Unable to crawl this website: {exc}")
                st.stop()

        st.subheader("Graph metrics")
        columns = st.columns(4)
        columns[0].metric("Nodes", stats["nodes"])
        columns[1].metric("Edges", stats["edges"])
        columns[2].metric("Density", stats["density"])
        columns[3].metric("Type", stats["classification"])

        if graph.number_of_nodes() == 0:
            st.warning("No pages were discovered. Check the URL and robots.txt settings.")
        else:
            st.subheader("Interactive graph")
            network = to_pyvis(graph, height="700px")
            temp = tempfile.NamedTemporaryFile(delete=False, suffix=".html")
            temp.close()
            network.show(temp.name)
            with open(temp.name, "r", encoding="utf-8") as html_file:
                components.html(html_file.read(), height=700, scrolling=True)
            os.unlink(temp.name)
