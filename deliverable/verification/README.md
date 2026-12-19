# How to reproduce the checks

These scripts use the Python 3 standard library and require assertions to be enabled. Run the complete suite from this directory with `sh run.sh`. The individual invocations are below.

```sh
python3 -B check.py --trials 20000 --seed 123820
python3 -B calendar_check.py
python3 -B classes_check.py --trials 10000 --seed 179283
python3 -B adaptive_check.py --trials 5000 --seed 126150
python3 -B figure_check.py
python3 -B packing_check.py
```

The first script compares two ways of constructing the component hierarchy. It then runs an executable specification of the search. Every answer is compared with a separate binary-heap Dijkstra implementation. That reference vector is used only in assertions. The checks include availability of initial candidates, exact first activations, coverage at every deadline, counts of marks while inactive, handling of zero-cost arcs, registration of within-slot arrivals, and merging of the two frontier lists.

The exhaustive part enumerates the five choices absent, [1,1], [1,4], [3,7], and [32,2048] for each of six directed non-loop arcs on three labelled vertices. It evaluates four specified combinations of weights and initial labels for each graph. This is 15,625 interval graphs and 62,500 queries. The random part constructs another 20,000 indexes and uses three draws of weights and seed labels for each. It covers loops, parallel arcs, unreachable vertices, changing lengths, and several parameter choices, including non-minimizing scale residues. The small test parameters are chosen to exercise the scheduling rules, with no inference about asymptotic constants.

The second script checks the small-key calendar, including partial runs, interleaved insertions and removals, and conversion to dense lists. It uses direct computation in place of precomputed word tables. It covers 324,487 submissions and 55,098 drains in 1,080 epochs, including 899 conversions.

The third script checks Theorem 8. It tests 4,096 encodings of three-vertex graphs with up to three edge classes, with five weight and seed assignments each. It builds another 10,000 random indexes and tests three assignments apiece. For all 50,480 queries it computes the suffix minima, collapses the stored hierarchy, and compares it with independent threshold reconstruction. It also runs the search on the reconstructed hierarchy and checks every answer against Dijkstra. The exhaustive and random tests respectively omitted 4,290 and 111,793 redundant internal nodes across all queries. This tests the relabelling rule even when many levels merge at once.

The fourth script checks the lead result with fixed weights. It uses 16 instances of the broom graph and 5,000 randomly generated directed graphs. It keeps each index for eight queries, starting at source zero, choosing the next six sources from the preceding answers, and returning to the first source. It uses the epoch implementation as the actual search calendar. It compares every complete vector with Dijkstra and follows every reachable predecessor chain, checking arc costs, the root, the absence of cycles and every edge inequality. The test covers 40,128 queries and traces 745,705 paths including zero-length paths. It also encounters 120,393 activations earlier than a prior appointment and 32,564 deadline stops with records still queued.

This revision explicitly clears a child’s old appointment when it activates ahead of schedule. If the now-active child is due again in the same future slot, a fresh record is issued. The original record is harmless since the first live extraction clears the appointment. This can increase the number of records relative to reusing the earlier booking.

Together the first, third and fourth scripts compare 213,108 distance vectors. The test suite uses fixed seeds. The 324,487 submissions in the independent calendar test are a separate count.

The fifth script replays the two worked examples separately. In Figure 1 the reverse link at f ensures that z is visited before f. This gives distance 18 instead of 30. The three-vertex cycle shows why the last slot can include a tentative key of 22 even when the distance bound is 21. Both examples use illustrative slot parameters. The total of 213,108 counts the main suites only.

The sixth script checks the packed field layout in Lemma 7. It enumerates all 23,434 ordered pairs of sorted live blocks and all 4,938 canonical head states for one-bit and two-bit offsets, with equal widths for serial numbers. It also tests 5,500 random merges of runs with partial heads for widths 3 through 13. The table functions are evaluated directly. Python integers simulate the bit operations, so these counts give no timings for a word RAM.

These are **correctness tests of an executable specification**. The programs use ordinary Python containers and some deliberately slow direct scans. They do not implement or benchmark a linear-time word RAM. Tests cannot prove the running time, algorithmic correctness on every input, or priority over unpublished work.

The file `checks.log` records the suite output. An earlier version discarded some tentative keys in the final partial slot, even though the ready-list assertion expected the whole slot. The paper and the checked implementation now both keep that slot in full.
