# Quadrant Subspace Ledger

**Coming soon.**

A Star Trek: The Next Generation themed log system shared by six factions: Ferengi, Federation, Cardassian, Klingon, Romulan and Vulcan. Each faction gets its own backend service in a different language (Python, C#, Java, Go, TypeScript and Rust), so the same problems can be compared side by side: version conflicts, idempotency, audit trails and AI-generated log entries.

An operations console will trigger actions and show execution traces, and an analytics dashboard will combine every faction's records. The planned data stack is PostgreSQL for the operational stores, BigQuery for analytics and Gemini for synthesis.

See [SPEC.md](SPEC.md) for the requirements.
