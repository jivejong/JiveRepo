## Rediscovery: What Classic Computer Science Already Knew About Building Safe AI Agents

DOI: 10.5281/zenodo.25588758

Part I of this series argued that agentic AI engineering is relearning management theory. Part II turns to the systems layer underneath. It argues that the reliability and security vocabulary now forming around AI agents is largely a rediscovery of computer science foundations laid between 1870 and 2007, and that the old mechanisms still define the shape of the solution.

Five pairings are examined: agentic access control and the principle of least privilege (Saltzer and Schroeder, 1975); micro-agent architectures and the Unix philosophy (McIlroy et al., 1978); structured outputs and Design by Contract (Meyer, 1986); safe tool retries and idempotency (Peirce, 1870); and iteration caps and token budgets as fuses, circuit breakers, and bulkheads (Nygard, 2007).

The central finding is that each classical mechanism assumed a deterministic component, and an LLM-driven agent is neither deterministic nor reliably able to tell data from instructions. The mechanisms therefore survive, but they must be enforced outside the model, at the boundaries, in code. Taken together they form a defensive stack in which each layer contains a different failure. The paper is conceptual, and its numerical examples are illustrative.

Full paper at [Zenodo](https://doi.org/10.5281/zenodo.25588758)
