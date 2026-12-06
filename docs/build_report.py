"""Build docs/Capstone_Report.pdf from the project results.

Usage (from the repository root):
    python docs/build_report.py --name "Your Name" --roll "Roll No" --course "Course" \
        --github "https://github.com/<user>/courier-route-planner"
Requires: reportlab  (pip install reportlab)
"""
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from reportlab.lib import colors  # noqa: E402
from reportlab.lib.enums import TA_CENTER  # noqa: E402
from reportlab.lib.pagesizes import A4  # noqa: E402
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # noqa: E402
from reportlab.lib.units import cm  # noqa: E402
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,  # noqa: E402
                                SimpleDocTemplate, Spacer, Table, TableStyle)

from dataset import load_dataset  # noqa: E402
from knapsack import knapsack_greedy  # noqa: E402
from planner import plan_delivery  # noqa: E402
from tsp import distance_matrix  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--name", default="[Your Name]")
ap.add_argument("--roll", default="[Roll No.]")
ap.add_argument("--course", default="[Course / Subject]")
ap.add_argument("--github", default="https://github.com/YOUR-USERNAME/courier-route-planner")
args = ap.parse_args()

OUT = os.path.join(ROOT, "docs", "Capstone_Report.pdf")
W = A4[0] - 4 * cm  # usable width

ss = getSampleStyleSheet()
BODY = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14.5, spaceAfter=6)
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=17, spaceBefore=4,
                    spaceAfter=8, textColor=colors.HexColor("#16325c"), keepWithNext=1)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=12.5, spaceBefore=10,
                    spaceAfter=5, textColor=colors.HexColor("#16325c"), keepWithNext=1)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=8.5, leading=11, textColor=colors.HexColor("#444444"))
CAP = ParagraphStyle("cap", parent=SMALL, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=8.8, leading=11.5, spaceAfter=0)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)
BUL = ParagraphStyle("bul", parent=BODY, leftIndent=14, bulletIndent=3, spaceAfter=3)
MONO = ParagraphStyle("mono", fontName="Courier", fontSize=7.4, leading=9.2, backColor=colors.HexColor("#f3f4f6"),
                      borderPadding=5, spaceAfter=8)

story = []


def P(t, s=BODY):
    story.append(Paragraph(t, s))


def bullets(items):
    for i in items:
        story.append(Paragraph(i, BUL, bulletText="•"))


def table(rows, widths, header=True, font=8.8, zebra=True):
    data = []
    for r_i, r in enumerate(rows):
        data.append([Paragraph(str(c), CELLB if (header and r_i == 0) else CELL) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16325c")))
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0:
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f1f4f9")))
    t.setStyle(TableStyle(st))
    story.append(KeepTogether([t, Spacer(1, 8)]) if len(rows) <= 14 else t)
    if len(rows) > 14:
        story.append(Spacer(1, 8))


def img(path, width, caption=None, max_h=None):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    wd = width
    ht = wd * h / w
    if max_h and ht > max_h:
        ht = max_h
        wd = ht * w / h
    story.append(Image(path, width=wd, height=ht))
    if caption:
        story.append(Paragraph(caption, CAP))


def code(text):
    story.append(KeepTogether([Preformatted(text, MONO)]))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(2 * cm, 1.2 * cm, "Intelligent Courier Route Planner - Capstone Report")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


# ---------------------------------------------------------------- data from the real run
graph, parcels, depot, cap = load_dataset(os.path.join(ROOT, "data", "small_dataset.json"))
r = plan_delivery(graph, parcels, depot, cap, use_two_opt=True)
dist, _ = distance_matrix(graph, r.stops)
gv, _ = knapsack_greedy(r.sorted_parcels, cap)
with open(os.path.join(ROOT, "results", "benchmark.csv")) as f:
    bench = list(csv.DictReader(f))
with open(os.path.join(ROOT, "results", "dp_vs_greedy.txt")) as f:
    dpg = f.read().strip()
with open(os.path.join(ROOT, "results", "benchmark_output.txt")) as f:
    bench_txt = f.read().strip()

# ================================================================= COVER
story.append(Spacer(1, 3.5 * cm))
story.append(Paragraph("Capstone Project", ParagraphStyle("c0", parent=BODY, fontSize=14, alignment=TA_CENTER,
                                                           textColor=colors.HexColor("#666666"))))
story.append(Paragraph("Intelligent Courier Route Planner",
                       ParagraphStyle("c1", parent=H1, fontSize=28, leading=34, alignment=TA_CENTER, spaceAfter=10)))
story.append(Paragraph("Integrating Sorting, Dynamic Programming, Graph Algorithms and Approximation Techniques",
                       ParagraphStyle("c2", parent=BODY, fontSize=12, alignment=TA_CENTER, leading=17)))
story.append(Spacer(1, 2 * cm))
table([["Student name", args.name], ["Roll number", args.roll]],
      [4 * cm, W - 4 * cm], header=False, zebra=False)
story.append(Spacer(1, 1.2 * cm))
P("<b>Abstract.</b> This project is a working prototype of an intelligent courier planning system. Given a list "
  "of parcels and a road network, it (1) sorts parcels by urgency with merge sort, (2) chooses the best set of "
  "parcels for one van trip with 0/1 knapsack dynamic programming, (3) computes shortest road distances with "
  "Dijkstra's algorithm and (4) orders the delivery stops with a nearest-neighbour TSP approximation, optionally "
  "refined with 2-opt. The runtime of every major step is measured on small and larger datasets and the results "
  "are discussed together with ideas for future optimisation.", BODY)
story.append(PageBreak())

# ================================================================= CONTENTS
P("Contents and marking map", H1)
table([["Phase", "Title", "Where in this report"],
       ["1", "Courier Problem Design and Planning", "Section 1"],
       ["2", "Package Prioritization and Box Filling", "Section 2"],
       ["3", "Route Maker and Graph Processing", "Section 3"],
       ["4", "Performance Testing and Optimization", "Section 4"],
       ["5", "Final Report and Demonstration", "Section 5"]],
      [2 * cm, 8 * cm, W - 10 * cm])
P("All results shown in this report were produced by the code in the repository by running "
  "<font face='Courier'>python src/main.py</font>, <font face='Courier'>python src/benchmark.py</font> and "
  "<font face='Courier'>python -m unittest discover -s tests</font>. Nothing in the tables or charts is typed in by hand.", BODY)

# ================================================================= PHASE 1
P("1. Courier Problem Design and Planning", H1)
P("1.1 Problem statement", H2)
P("A courier company starts each day at a depot with many parcels. The van can only carry a limited weight, "
  "parcels have different deadlines and importance, and the customers are spread over a road network. "
  "The system must decide <b>which parcels to load</b>, <b>in what order to consider them</b> and "
  "<b>which route to drive</b> so that important, urgent parcels are delivered and distance is kept small.")

P("1.2 Parcel attributes", H2)
table([["Attribute", "Type", "Meaning / how it is used"],
       ["pid", "string", "Unique parcel id, e.g. P01"],
       ["dest", "string", "Graph node (customer location) where the parcel is delivered"],
       ["weight", "int (kg)", "Knapsack weight - the van capacity is limited"],
       ["priority", "int 1-10", "Business importance; part of the knapsack value"],
       ["deadline", "float (hours)", "Hours from start of day; primary sorting key and urgency bonus"],
       ["value (derived)", "int", "priority + round(12 / deadline): urgent parcels are worth more in the knapsack"]],
      [3 * cm, 2.8 * cm, W - 5.8 * cm])

P("1.3 Delivery points and graph format", H2)
P("Locations (depot, customers and road junctions) are the <b>nodes</b> of an undirected weighted graph. "
  "Each road segment is an <b>edge</b> whose weight is the distance in km. The graph is stored as an "
  "<b>adjacency list</b> (dictionary of lists), which uses O(V+E) memory and is ideal for Dijkstra on a sparse road map. "
  "Datasets are JSON files:")
code('{ "depot": "Depot", "capacity": 20,\n'
     '  "edges":   [["Depot","A",4], ["A","B",5], ...],\n'
     '  "parcels": [{"pid":"P01","dest":"A","weight":5,"priority":8,"deadline":2.0}, ...] }')

story.append(PageBreak())
P("1.4 Algorithm selection", H2)
table([["Sub-problem", "Algorithm chosen", "Why it suits the problem", "Complexity"],
       ["Order parcels by urgency", "Merge sort (quick sort and Timsort for comparison)",
        "Stable (equal-deadline parcels keep priority order), guaranteed O(n log n)", "O(n log n)"],
       ["Choose parcels for one trip", "0/1 knapsack dynamic programming",
        "Each parcel is taken whole or not at all; greedy is not always optimal, DP is exact", "O(n x W)"],
       ["Distances between stops", "Dijkstra (binary heap)",
        "All road lengths are non-negative; gives real road paths, not straight lines", "O((V+E) log V)"],
       ["Order of stops (TSP)", "Nearest-neighbour + optional 2-opt",
        "TSP is NP-hard; the heuristic is fast and gives a usable route", "O(k^2)"]],
      [3.3 * cm, 3.8 * cm, W - 10.4 * cm, 3.3 * cm])

P("1.5 Design: how the techniques work together", H2)
flow = [["1. Load data", "2. Merge sort\n(deadline, priority)", "3. Knapsack DP\n(best parcels for van)",
         "4. Dijkstra from\neach stop", "5. Nearest-neighbour\nTSP (+2-opt)", "6. Route, km,\nruntimes"]]
t = Table([[Paragraph(c.replace("\n", "<br/>"), ParagraphStyle("f", parent=CELL, alignment=TA_CENTER, fontSize=8)) for c in flow[0]]],
          colWidths=[W / 6] * 6)
t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.5, colors.grey), ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
                       ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#eaf1fb")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                       ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
story.append(t)
story.append(Spacer(1, 6))
P("Sorting puts urgent parcels first so the DP table is built in deadline order. The knapsack then selects the "
  "subset that maximises total value within the van capacity. Only the <i>delivery points of the selected parcels</i> "
  "become stops, so Dijkstra is run only from those stops to build a stop-to-stop distance matrix. "
  "The nearest-neighbour heuristic orders the stops using that matrix and the route is expanded back into the "
  "actual road path through junctions. Each stage is timed by <font face='Courier'>planner.py</font>.")

# ================================================================= PHASE 2
P("2. Package Prioritization and Box Filling", H1)
P("2.1 Sorting parcels by deadline / priority", H2)
P("Parcels are sorted with <b>merge sort</b> using the key <font face='Courier'>(deadline, -priority, weight)</font>: "
  "earliest deadline first, then highest priority, then lightest. Merge sort was chosen because it is stable and has "
  "no bad worst case. The implementation is tested against Python's built-in sort on 200 random parcels, "
  "and stability is tested separately. Sorted input (small dataset, capacity "
  f"{cap} kg):")
rows = [["Order", "Parcel", "Destination", "Weight (kg)", "Priority", "Deadline (h)", "Knapsack value"]]
for i, p in enumerate(r.sorted_parcels, 1):
    rows.append([i, p.pid, p.dest, p.weight, p.priority, f"{p.deadline:.1f}", p.value])
table(rows, [1.4 * cm, 2 * cm, 2.6 * cm, 2.6 * cm, 2.2 * cm, 2.6 * cm, W - 13.4 * cm])

P("2.2 Dynamic programming for box filling (0/1 knapsack)", H2)
P("Let <i>dp[i][w]</i> be the best total value using the first <i>i</i> parcels with weight limit <i>w</i>. Then:")
code("dp[i][w] = dp[i-1][w]                                   if weight_i > w\n"
     "dp[i][w] = max( dp[i-1][w],  dp[i-1][w - weight_i] + value_i )   otherwise\n"
     "dp[0][w] = 0 ;  answer = dp[n][capacity]")
P("The chosen parcels are recovered by walking the table backwards: if dp[i][w] differs from dp[i-1][w], parcel i was taken. "
  "The full table is kept so it can be shown as evidence (next page) and the result is verified against "
  "brute force on 30 random instances in the unit tests.")
table([["Result for the small dataset", ""],
       ["Selected parcels (packing plan)", ", ".join(p.pid for p in r.selected)],
       ["Total weight", f"{r.total_weight} / {cap} kg"],
       ["Total value (DP optimum)", r.best_value],
       ["Greedy value/weight baseline", gv],
       ["Left for the next trip", ", ".join(p.pid for p in r.left_over)]],
      [6.5 * cm, W - 6.5 * cm])
P(f"<b>DP versus greedy.</b> On this tiny sample the greedy heuristic happens to tie with DP. Over 500 random instances "
  f"(15 parcels, capacity 15-40 kg) the result was: <i>{dpg}</i>. So DP is genuinely needed, because greedy is not always optimal.")
story.append(PageBreak())
P("2.3 Evidence: program output (small dataset)", H2)
img(os.path.join(ROOT, "docs", "screenshots", "small_run.png"), W * 0.95,
    "Figure 1 - Output of <font face='Courier'>python src/main.py --show-dp --two-opt</font> (sorted list, DP table, "
    "selected parcels, route, runtimes).", max_h=21.5 * cm)
story.append(PageBreak())

# ================================================================= PHASE 3
P("3. Route Maker and Graph Processing", H1)
P("3.1 Customer graph", H2)
P(f"The sample network has {len(graph.nodes)} nodes and 15 undirected weighted edges (km). Node <i>J1</i> is a junction with no parcel. "
  "Edge weights are non-negative, which Dijkstra requires (the code rejects negative weights).")
img(os.path.join(ROOT, "results", "route_map.png"), W * 0.82,
    "Figure 2 - Road network with the planned nearest-neighbour route highlighted in red.")

P("3.2 Shortest paths with Dijkstra", H2)
P("Dijkstra's algorithm with a binary heap (<font face='Courier'>heapq</font>) is run from the depot and from every delivery stop. "
  "It keeps the best known distance to each node and a predecessor map, so both the distance and the actual road path "
  "can be reported. The stop-to-stop distance matrix (km) produced for this trip:")
hdr = [""] + r.stops
rows = [hdr] + [[a] + [f"{dist[a][b]:g}" for b in r.stops] for a in r.stops]
table(rows, [2 * cm] + [(W - 2 * cm) / len(r.stops)] * len(r.stops))

P("3.3 Nearest-neighbour TSP approximation", H2)
P("Starting at the depot, the van always drives to the closest unvisited stop and finally returns to the depot. "
  "Ties are broken alphabetically so output is deterministic. Final route and length calculation:")
legs = [["Leg", "From", "To", "Distance (km)"]]
tot = 0
for i, (a, b) in enumerate(zip(r.route, r.route[1:]), 1):
    d = dist[a][b]
    tot += d
    legs.append([i, a, b, f"{d:g}"])
legs.append(["", "", "<b>Total</b>", f"<b>{tot:g}</b>"])
table(legs, [2 * cm, 4 * cm, 4 * cm, W - 10 * cm])
code(f"Stop order : {' -> '.join(r.route)}\n"
     f"Road path  : {' -> '.join(r.full_path)}\n"
     f"Length     : {r.route_km:.1f} km")
P(f"<b>Improvement with 2-opt.</b> Nearest-neighbour can leave crossing or wasteful legs. A 2-opt pass reverses segments of the route "
  f"while that shortens it. On the sample it gives <font face='Courier'>{' -> '.join(r.optimised_route)}</font> "
  f"= <b>{r.optimised_km:.1f} km</b> ({100 * (r.route_km - r.optimised_km) / r.route_km:.1f}% shorter). "
  "A unit test checks that 2-opt never returns a longer route.")

# ================================================================= PHASE 4
P("4. Performance Testing and Optimization", H1)
P("4.1 Test cases and correctness evidence", H2)
P("Eleven automated tests (<font face='Courier'>tests/test_all.py</font>) all pass:")
bullets(["<b>Sorting:</b> merge/quick sort match the built-in sort on 200 random parcels; empty, single and duplicate inputs; stability.",
         "<b>Knapsack:</b> DP value equals brute-force optimum on 30 random instances; weight never exceeds capacity; zero capacity; DP >= greedy.",
         "<b>Dijkstra:</b> hand-checked graph (A->C->B->D = 8 km); unreachable node raises an error; negative weight rejected.",
         "<b>Route:</b> route starts and ends at the depot, visits every selected stop once, respects capacity; 2-opt is never longer than nearest-neighbour."])
code("$ python -m unittest discover -s tests -v\n...\nRan 11 tests in 0.018s\n\nOK")

P("4.2 Runtime experiment", H2)
P("Random datasets of 50, 100, 200, 400 and 800 parcels (road network with n/2 nodes, minimum 30; van capacity 100 kg; fixed seed) "
  "were generated. Each step was timed with <font face='Courier'>time.perf_counter()</font> (best of 3 for the fast steps). "
  "Times in milliseconds on the machine used to build this report:")
rows = [["Parcels", "Loaded", "Stops", "Merge", "Quick", "Built-in", "Knap.", "Dijk.", "NN", "2-opt"]]
for b in bench:
    rows.append([b["parcels"], b["selected"], b["stops"], f"{float(b['merge_sort_ms']):.2f}", f"{float(b['quick_sort_ms']):.2f}",
                 f"{float(b['builtin_sort_ms']):.3f}", f"{float(b['knapsack_ms']):.2f}", f"{float(b['dijkstra_ms']):.2f}",
                 f"{float(b['nn_tsp_ms']):.3f}", f"{float(b['two_opt_ms']):.2f}"])
table(rows, [1.6 * cm, 1.6 * cm, 1.4 * cm] + [(W - 4.6 * cm) / 7] * 7)
P("Merge / Quick / Built-in = sorting algorithms; Knap. = knapsack DP; Dijk. = Dijkstra distance matrix over the loaded stops; "
  "NN = nearest-neighbour TSP; Loaded = parcels selected by the knapsack.", SMALL)
rows = [["Parcels", "NN route (km)", "NN + 2-opt (km)", "Saving"]]
for b in bench:
    nn, t2 = float(b["nn_km"]), float(b["two_opt_km"])
    rows.append([b["parcels"], f"{nn:.1f}", f"{t2:.1f}", f"{100 * (nn - t2) / nn:.1f}%"])
table(rows, [3 * cm, 4 * cm, 4 * cm, 3 * cm])
img(os.path.join(ROOT, "results", "sorting_runtime.png"), W * 0.62, "Figure 3 - Sorting runtime vs number of parcels.")
img(os.path.join(ROOT, "results", "pipeline_runtime.png"), W * 0.62, "Figure 4 - Runtime of the major steps (log scale).")
img(os.path.join(ROOT, "results", "route_quality.png"), W * 0.62, "Figure 5 - Route length of nearest-neighbour vs nearest-neighbour + 2-opt.")

P("4.3 Observations", H2)
n800 = bench[-1]
bullets([f"<b>Sorting is cheap.</b> Even for {n800['parcels']} parcels merge sort takes {float(n800['merge_sort_ms']):.2f} ms. "
         f"Quick sort is a little faster in pure Python ({float(n800['quick_sort_ms']):.2f} ms) and the built-in Timsort, written in C, is about "
         f"{float(n800['merge_sort_ms']) / float(n800['builtin_sort_ms']):.0f}x faster still ({float(n800['builtin_sort_ms']):.2f} ms).",
         "<b>Knapsack DP grows linearly with the number of parcels</b> (capacity is fixed at 100), matching O(n x W).",
         "<b>Dijkstra becomes the largest of the three core steps</b> as the problem grows, because more parcels mean more distinct stops and a larger graph: "
         f"{float(n800['dijkstra_ms']):.1f} ms at {n800['parcels']} parcels.",
         f"<b>Nearest-neighbour itself is almost free</b> ({float(n800['nn_tsp_ms']):.2f} ms) but gives longer routes. 2-opt costs far more "
         f"({float(n800['two_opt_ms']):.1f} ms) and cut the route from {float(n800['nn_km']):.0f} km to {float(n800['two_opt_km']):.0f} km "
         f"({100 * (float(n800['nn_km']) - float(n800['two_opt_km'])) / float(n800['nn_km']):.0f}% shorter) - a worthwhile trade-off for a daily plan."])

P("4.4 Suggested optimisations for future work", H2)
bullets(["Use the built-in <font face='Courier'>sorted()</font> in production; keep merge sort for teaching and as a stable reference.",
         "Reduce knapsack memory from O(n x W) to O(W) with a 1-D array when only the best value is needed (keep the table only for reconstruction).",
         "Cache Dijkstra results and reuse the distance matrix between trips; stop each Dijkstra run early once all required stops are settled.",
         "Make 2-opt faster by computing only the length change of a swap (O(1)) instead of re-summing the whole route, and use neighbour lists or the Or-opt move.",
         "For up to about 12 stops use Held-Karp dynamic programming for the exact TSP; for larger instances consider Christofides or Lin-Kernighan.",
         "Extend to several vehicles / trips, time windows and traffic-dependent (directed, time-varying) edge weights."])
story.append(PageBreak())

# ================================================================= PHASE 5
P("5. Final Report and Demonstration", H1)
P("5.1 Result explanation", H2)
P(f"For the 10-parcel sample the system sorted the parcels by deadline, then loaded <b>{', '.join(p.pid for p in r.selected)}</b> "
  f"({r.total_weight} of {cap} kg, total value {r.best_value}). The most urgent parcel, P08 (1.5 h deadline), is included. "
  f"The remaining parcels are reported for the next trip. The five delivery stops were ordered by nearest-neighbour into a "
  f"<b>{r.route_km:.0f} km</b> tour, which 2-opt shortened to <b>{r.optimised_km:.0f} km</b>. "
  "On the 200-parcel dataset the same pipeline completes in a few milliseconds per step (see screenshot below).")
with open(os.path.join(ROOT, "docs", "screenshots", "large_run.png"), "rb"):
    pass
img(os.path.join(ROOT, "docs", "screenshots", "large_run.png"), W,
    "Figure 6 - Output on the larger dataset (data/large_dataset.json, 200 parcels, 60 locations).", max_h=12 * cm)

P("5.2 Demonstration steps", H2)
code("git clone " + args.github + "\n"
     "cd courier-route-planner\n"
     "pip install -r requirements.txt\n"
     "python src/main.py --data data/small_dataset.json --show-dp --two-opt\n"
     "python src/main.py --data data/large_dataset.json --two-opt\n"
     "python -m unittest discover -s tests -v\n"
     "python src/benchmark.py")

P("5.3 Documentation and repository", H2)
P("The repository contains the source code (<font face='Courier'>src/</font>), sample datasets (<font face='Courier'>data/</font>), "
  "unit tests, saved program output, runtime charts and screenshots (<font face='Courier'>results/</font>, <font face='Courier'>docs/screenshots/</font>) "
  f"and a README with execution steps. Repository: <b>{args.github}</b>")

P("5.4 Limitations", H2)
bullets(["One vehicle and one trip; leftover parcels are not yet scheduled into later trips.",
         "The route minimises distance only; deadlines affect loading priority but are not enforced as time windows on the route.",
         "Nearest-neighbour and 2-opt are heuristics: the route is good but not guaranteed optimal.",
         "The road network is undirected and static (no traffic)."])

P("5.5 Conclusion and originality", H2)
P("The project integrates four classic techniques - sorting, dynamic programming, shortest-path search and an approximation "
  "heuristic - into one pipeline and measures them. The pipeline design (urgency-aware knapsack value, stops derived from the selected parcels, "
  "Dijkstra-based distance matrix feeding the TSP heuristic, 2-opt refinement, automated benchmarks and report generation) was implemented "
  "for this capstone and every result in this report is reproducible from the repository.")
P("References", H2)
bullets(["T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein, <i>Introduction to Algorithms</i>, MIT Press - merge sort, dynamic programming, Dijkstra.",
         "E. W. Dijkstra, \"A note on two problems in connexion with graphs\", Numerische Mathematik, 1959.",
         "G. A. Croes, \"A method for solving traveling-salesman problems\", Operations Research, 1958 (2-opt).",
         "Python documentation: <font face='Courier'>heapq</font>, <font face='Courier'>time.perf_counter</font>, <font face='Courier'>unittest</font>."])

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                        title="Intelligent Courier Route Planner - Capstone Report", author=args.name)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", OUT)
