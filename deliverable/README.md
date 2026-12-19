# Linear-Time Directed Shortest Paths after Near-Linear Preprocessing

**Sunghyeon Jo · QED, Georgia Tech · 19 December 2026**

This review bundle pairs the manuscript with executable specifications. The claimed running times are for the word RAM in Section 1. The Python programs use deliberately simpler data structures where that makes independent checks easier.

## The claim to evaluate

For a directed graph with nonnegative, polynomially bounded integer weights, the manuscript gives one deterministic preparation in \(O((m+n)\log\log n)\) time, followed by exact, worst-case \(O(m+n)\) time per source in \(O(m+n)\) space. Each source can depend on all preceding answers. On a sparse graph, \(k=\Omega(\log\log n)\) queries take \(\Theta(kn)\) time including the preparation, matching the size of the output.

The interesting comparison is a small growing set of sources. [Hagerup](https://link.springer.com/chapter/10.1007/3-540-45022-X_7) describes how to reuse an ordered hierarchy, with a term of \(O(n\log\log n)\) in the time per source. [Orlin and Végh](https://arxiv.org/abs/2007.07975) have linear queries after \(O(m\sqrt n\log n)\) preprocessing for \(m=\Omega(n)\). The draft combines fast preparation with linear queries for the stated weight regime. The [December 17 preprint by Hajiaghayi and Mittal](https://hexagonmath.org/2612.03177v1) reports a faster expected upper bound for one fresh source on sparse graphs.

For one source on a fresh graph, the cost of constructing the hierarchy remains. Online refers to the choice of sources. The graph topology is fixed. Theorems 3 and 8 impose explicit conditions on changes to weights.

## A path through the proof

1. **Read the question and bounds on pages 1–2.** Table 1 charges each procedure for setup before totaling the first \(\lceil\log\log n\rceil\) queries. The only optimality claim for fixed weights uses the explicit output size.
2. **Follow the example on page 4.** The two initial routes to the frontier vertex have length 30. Visiting an earlier frontier child reveals another route of length 18. Reaching an already marked child must still create a reverse link. Section 4.3 gives the parameters that realize this example.
3. **Check the interface in Lemma 5.** A recursive call only needs a tight path from an exact, unsettled label to each target before its deadline. Check that the earliest frontier child cannot depend on an unvisited frontier predecessor. Then check the witness suffix after every batch of visits, even if a visit settles nothing.
4. **Check the accounting in Sections 3, 6 and 7.** Lemma 4 charges three different costs to one choice of scales. Lemma 6 charges repeated active boundary visits to a traversal of an existing list. Lemma 7 uses packed blocks to implement a calendar over offsets within an epoch. The amortizations end with the query.
5. **Read the construction in Section 8.** The recursion on thresholds sends each arc to at most one child problem at each depth. This is the source of the setup factor. Section 9 replaces numerical preprocessing with an ordered partition of the arcs.

## Evidence for each numbered result

| Result | What the checks cover | What rests on the written argument |
|---|---|---|
| Theorem 1, p. 1 | Adaptive sequences, exact vectors, valid predecessor paths and repeated sources in adaptive_check.py | Worst-case linear time, space and general correctness |
| Corollary 2, p. 1 | A new source is computed from each preceding answer in the adaptive suite, with a final repeat | Summing worst-case bounds and counting the explicit output words |
| Theorem 3, p. 5 | Interval weights and seed labels in check.py, including zero costs and unreachable vertices | The aggregate ratio bound and its role in the total cost |
| Lemma 4, p. 6 | Exact scoring and alternative hierarchy constructions in check.py | Averaging the scale shifts and building the histogram in linear time |
| Lemma 5, p. 9 | Activations, deadlines, settlements and the late predecessor in figure_check.py | The witness induction over all calls |
| Lemma 6, p. 11 | Mark counts, the split between persistent and transient frontier children and insertion order | Global ordered-set implementation and number of updates |
| Lemma 7, p. 13 | Partial runs, conversion to dense lists, packed merges and head selection in calendar_check.py and packing_check.py | Common-table construction, word operations and amortized work |
| Theorem 8, p. 15 | Class minima, collapsing equal labels and comparison with direct reconstruction in classes_check.py | General relabelling and the class-count dependence |

## Reproduction

The PDF was compiled with pdfLaTeX and shell escape disabled. From this directory the following commands check the archived files, rerun the tests and rebuild the PDF in a separate directory. Only the Python 3 standard library is required for the tests.

~~~sh
sha256sum --check SHA256SUMS
sh verification/run.sh > reproduced.log
diff -u verification/checks.log reproduced.log
mkdir -p build
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=build paper.tex
~~~

See [the verification notes](verification/README.md) for the exact scope and seeds. A different TeX installation can produce a different PDF encoding or pagination. Use the digest of paper.tex to identify the version. No independent peer review or proof-assistant verification is claimed.
