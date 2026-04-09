# Atlas

Atlas is a Model Context Protocol (MCP) server that exposes arXiv as a structured interface for LLMs, enabling interaction with academic papers through search and retrieval.

The current implementation provides a single tool for searching arXiv by topic, keyword, author, or title. Planned extensions include full paper retrieval, as well as summarisation and comparison, completing the broader interaction model.

Observability is implemented with OpenTelemetry (OTel), exporting logs and metrics to a self-hosted stack (Loki, Grafana), with planned support for tracing and Prometheus-backed metrics.

---

## Running

The project is managed via a `Makefile`, which provides the easiest way to install dependencies, run the server, and execute supporting scripts.

Setup the project:

```bash
make setup
```

Start the server:

```bash
make server-up
```

Run the sample client:

```bash
make client-run
```

For available targets:

```bash
make help
```

---

## Acknowledgement

This project uses the public API provided by arXiv.

> “Thank you to arXiv for use of its open access interoperability.”

For more information, see the official [arXiv API documentation](https://info.arxiv.org/help/api/index.html).
