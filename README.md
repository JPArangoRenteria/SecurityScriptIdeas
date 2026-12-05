# Website Graph Analyzer

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-demo-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![NetworkX](https://img.shields.io/badge/NetworkX-graph-blue)](https://networkx.org)

A focused Python project for discovering a website’s link structure and presenting it as an interactive graph. It demonstrates web crawling, defensive HTTP handling, robots.txt support, graph theory, and interactive data visualization.

## Preview

> Run the Streamlit app locally to explore the graph in your browser.

## Highlights

- Breadth-first crawling with configurable depth and page limits
- Same-domain restrictions to keep scans predictable
- robots.txt compliance enabled by default
- URL normalization and fragment filtering
- Directed graph metrics and connectivity classification
- Interactive PyVis visualization
- Streamlit interface for live demonstrations
- Safe CLI defaults suitable for public educational demos

## Run the demo

```bash
git clone https://github.com/JPArangoRenteria/SecurityScriptIdeas.git
cd SecurityScriptIdeas
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

On Windows, activate the environment with:

```powershell
.venv\Scripts\activate
```

## Use the CLI

```bash
python website_graph.py https://example.com --same-domain --max-pages 100 --max-depth 2
```

The command prints graph metrics and writes `graph.html`.

## Example output

```text
{'classification': 'Disconnected Directed Graph', 'nodes': 8, 'edges': 7, 'average_degree': 1.75, 'density': 0.125}
```

## Only crawl websites you own or are authorized to test

This tool sends real HTTP requests. Review `robots.txt`, use delays, and honor each website’s terms before scanning. Avoid sensitive or private targets.

## Project structure

```text
app.py             Streamlit demonstration
website_graph.py   Crawler, graph analysis, and PyVis export
requirements.txt   Python dependencies
```

## Possible extensions

- Export GraphML and JSON
- Add rate limiting and retry policies
- Display in-degree and out-degree rankings
- Compare snapshots over time
- Add scheduled and authenticated crawl profiles
