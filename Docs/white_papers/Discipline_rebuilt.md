## Discipline Rebuilt: Deterministic Primitives for a Probabilistic Engine

DOI: 10.5281/zenodo.25113133

Large language models accept any input, hold no state between calls, resolve no branch to a hard true or false, and never abend. The deterministic machines that came before them enforced all of these guarantees in the substrate. This paper argues that probabilistic inference did not remove the need for that discipline. It moved enforcement from the substrate to the architect, and discipline that is optional decays. The industry is now rebuilding memory management, error handling, idempotency and access control under new names, often one incident at a time.

The paper maps fifteen deterministic disciplines onto their AI-era counterparts in a Translation Table, then sorts them into three groups: disciplines that transfer cleanly, disciplines whose guarantees survive only as probabilities, and disciplines that cannot be recovered inside the model at all. The third group is where real-world damage happens, and it leads to the paper's prescription: a deterministic shell around a probabilistic core, built in five layers, each with a named mainframe ancestor. The paper also names the cost of rebuilding these guarantees without their lineage, the rediscovery tax. It is a practitioner argument grounded in documented incidents and published research, not an empirical study.

Full paper at [Zenodo](https://zenodo.org/records/25113133)
