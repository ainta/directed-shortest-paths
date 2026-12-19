# Linear-Time Directed Shortest Paths after Near-Linear Preprocessing

**[Sunghyeon Jo](https://orcid.org/0009-0006-1059-3112)** · QED, Georgia Tech

[Paper](deliverable/paper.pdf) · [LaTeX](deliverable/paper.tex) · [Proof and verification guide](deliverable/README.md) · [Test report](deliverable/CHECKS.txt)

## The result

For a directed graph with $n$ vertices, $m$ arcs and nonnegative, polynomially bounded integer weights, the manuscript gives a deterministic algorithm on a word RAM with $\Theta(\log n)$-bit words.

| Operation | Bound |
|---|---|
| Source-independent preprocessing | $O((m+n)\log\log n)$ time |
| One source to all vertices | $O(m+n)$ worst-case time |
| Space including the current answer | $O(m+n)$ |
| Total time for $k$ adaptive sources, including preprocessing | $O((m+n)(k+\log\log n))$ |

On sparse graphs, once $k=\Omega(\log\log n)$, the total matches the cost of writing $kn$ distances. A single source on a fresh graph still pays for preprocessing. The source can depend on earlier answers. The graph topology is fixed. Theorems 3 and 8 describe which weight changes the index supports.

## Files

- [Source archive](dist/shortest-paths-hexagon-source.zip) contains one self-contained paper.tex with an embedded bibliography and figure.
- [Verification archive](dist/shortest-paths-verification.zip) contains the matching PDF, TeX source, proof guide, Python checks and reproducible reports.
- [SHA-256 checksums](dist/SHA256SUMS) identify the two archives.

## Reproduce the checks

From the repository root, run these commands with Python 3 and its standard library. On systems with GNU coreutils the checksum commands verify both the archives and the extracted materials.

```sh
(cd dist && sha256sum --check SHA256SUMS)
(cd deliverable && sha256sum --check SHA256SUMS)
sh deliverable/verification/run.sh > reproduced.log
diff -u deliverable/verification/checks.log reproduced.log
```

The main suites compare 213,108 distance vectors with Dijkstra's algorithm. Additional tests cover the examples and packed calendar operations. The tests provide finite evidence. Correctness on all inputs and the asymptotic time bounds rely on the written proofs.

See the [verification notes](deliverable/verification/README.md) for the seeds and the [build instructions](deliverable/README.md#reproduction) for pdfLaTeX.

## AI assistance

OpenAI Codex assisted with the algorithms, proofs, manuscript, literature review and verification code under the author's direction. The Python programs are executable specifications. No proof-assistant formalization is claimed.
