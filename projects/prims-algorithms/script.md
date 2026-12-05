---
title: Prims algorithms
topic: minimum spanning trees, greedy strategy, cut property, priority queues, adjacency lists, graph traversal, O(E log V) complexity
audience: undergraduate computer science
aspect: 16:9
language: en
---

<!-- HOW THIS FILE WORKS
     Each "## N - Title" block is one section.
     The "> ANIM:" line is the brief `prompt2render scenes` storyboards against scenekit.
     Everything else is what YOU say. Write it in your own voice.

     Aim ~140 spoken words per minute; ~17 min total = ~2380 words
     across 10 section(s). This outline was AI-suggested -- add, remove or rename sections freely,
     and every section still needs real narration before you build.
-->

## 1 - Connecting a Network at Minimum Cost
> ANIM: Show a cluttered map of five cities connected by roads of various costs, highlighting the challenge of connecting all cities with the minimum total pavement.

Imagine you are tasked with designing a brand new regional infrastructure project. You have a sprawling map featuring five major cities spread across difficult terrain, and every single pair of cities has a potential road that could be built between them. However, construction budgets are strictly limited, and every mile of asphalt carries a heavy financial price. Your objective is to find a way to link every single city together so that a vehicle can travel between any pair, while keeping the absolute sum of all road construction costs as low as possible. If you build too many roads, you waste precious capital on redundant pathways. If you build too few, some cities remain isolated and unreachable. You need a systematic method to select just enough roads to guarantee total connectivity without spending a single extra dollar. This fundamental challenge is the exact problem that minimum spanning trees are designed to solve.

## 2 - Defining the Minimum Spanning Tree
> ANIM: Introduce the concrete graph G with vertices A, B, C, D, E and weighted edges AB:4, AC:2, BC:1, BD:5, CD:8, CE:10, DE:2, showing an overlay defining a spanning tree.

To formalize this engineering problem, we model our infrastructure network as a connected undirected graph. Let us call our graph G, and define its set of vertices as the five cities A, B, C, D, and E. Between these vertices, we have a set of weighted edges representing the direct roads and their associated construction costs. Specifically, the edge connecting A to B has a weight of four. The edge connecting A to C has a weight of two. The edge between B and C has a weight of one. The edge between B and D has a weight of five. The edge between C and D has a weight of eight. The edge between C and E has a weight of ten. Finally, the edge connecting D to E has a weight of two. A spanning tree for this graph is any subset of these edges that forms a tree containing all five vertices without creating any closed loops or cycles. Because a tree with five vertices must contain exactly four edges, our goal is to find the specific spanning tree whose edge weights sum to the absolute minimum possible value.

## 3 - The Greedy Strategy and Cut Property
> ANIM: Visualize a dashed cut dividing the graph G into two vertex sets, highlighting that the lightest crossing edge must belong to the MST.

Solving this optimization problem efficiently requires a powerful algorithmic strategy known as the greedy approach, where we make the locally optimal choice at every single step with the hope of finding the global optimum. To prove that a greedy strategy works for minimum spanning trees, we rely on a fundamental graph theory principle called the cut property. Imagine drawing an imaginary boundary, or a cut, anywhere across our graph that divides our set of vertices into two distinct groups. Any edge that has one endpoint in the first group and its other endpoint in the second group is called a crossing edge. The cut property states that for any cut in a graph, if the edge weights are all distinct, the single minimum weight edge crossing that cut is guaranteed to belong to every minimum spanning tree of the graph. Prim's algorithm systematically exploits this exact property by growing a single connected tree outward, one vertex at a time, always selecting the lightest available edge that crosses the boundary between the tree we have built so far and the rest of the graph.

## 4 - Initialization and Starting Vertex A
> ANIM: Initialize Prim's algorithm on graph G by highlighting vertex A as the start, setting distance values to infinity for other nodes, and displaying the priority queue.

Let us trace the execution of Prim's algorithm step by step on our concrete graph G. We begin by choosing an arbitrary starting vertex, and for this example, we will select vertex A as the root of our growing tree. At the very beginning of the algorithm, vertex A is the only node included in our growing minimum spanning tree. All other vertices in the graph, namely B, C, D, and E, currently sit outside the tree and are considered unvisited. To keep track of how close these outside vertices are to our growing tree, we maintain a distance value for every single vertex. We initialize the distance for our starting vertex A to zero, because it is already part of the tree. For every other vertex in the graph, we initialize their tentative distance values to infinity, reflecting the fact that we have not yet discovered a valid path connecting them to our tree. We also maintain a priority queue data structure to efficiently manage these outside vertices based on their current tentative distances, allowing us to rapidly extract the closest unvisited node at every iteration.

## 5 - First Expansion: Exploring from Vertex A
> ANIM: Trace Prim's algorithm on graph G by inspecting edges leaving A to B with weight 4 and C with weight 2, updating priority queue entries.

With vertex A now marked as visited and included in our tree, the algorithm proceeds to examine all the direct edges leaving vertex A to find potential pathways to the unvisited part of the graph. Looking at our adjacency list for vertex A, we find two outgoing edges. The first edge leads to vertex B with a weight of four. The second edge leads to vertex C with a weight of two. Because vertices B and C are currently marked with a tentative distance of infinity, these discovered edges offer our first valid routes to reach them. The algorithm updates the tentative distance for vertex B to four, and records that this path came from vertex A. Similarly, it updates the tentative distance for vertex C to two, and records that this path also originated from vertex A. Both of these newly evaluated edges and their destination vertices are inserted into our priority queue, making them candidates for the next expansion step.

## 6 - Extracting the Minimum: Adding Vertex C
> ANIM: Trace Prim's algorithm on graph G by extracting minimum edge AC with weight 2, adding C to the tree, and updating distances for B to 1, D to 8, and E to 10.

The priority queue now holds our candidate edges, and the algorithm queries it to extract the minimum weight edge. Comparing our current options, the edge connecting vertex A to vertex C has a weight of two, while the edge connecting vertex A to vertex B has a weight of four. Since two is smaller, the priority queue extracts the edge AC. We officially add vertex C and the edge AC to our growing minimum spanning tree, marking vertex C as visited. Now that vertex C is part of the tree, we inspect all of its outgoing edges to see if it offers shorter paths to any remaining unvisited vertices. Vertex C has an edge to vertex B with a weight of one, an edge to vertex D with a weight of eight, and an edge to vertex E with a weight of ten. We check vertex B first. Vertex B already has a tentative distance of four from vertex A. However, the path through vertex C offers a distance of one, which is strictly smaller than four. Therefore, we update vertex B's tentative distance to one and update its parent pointer to point to vertex C. Next, we examine the edge from C to D, updating vertex D's tentative distance from infinity to eight. Finally, we examine the edge from C to E, updating vertex E's tentative distance from infinity to ten. All of these updated distances are properly adjusted inside our priority queue.

## 7 - Iterative Growth: Adding Vertices B and D
> ANIM: Trace Prim's algorithm on graph G by extracting edge BC with weight 1 to add vertex B, relaxing edge BD with weight 5 to update D's distance to 5, extracting edge BD to add vertex D, and inspecting edge DE with weight 2 to update E's distance to 2.

With our data structures updated, the algorithm returns to the priority queue to extract the next minimum weight edge. Among the current fringe options, the edge connecting vertex B to vertex C has a weight of one, which is the smallest available value. We extract this edge, add vertex B to our growing minimum spanning tree, and mark vertex B as visited. Next, we examine the unvisited neighbors of vertex B. Vertex B has an edge connected to vertex D with a weight of five. Because vertex D currently has a tentative distance of eight through vertex C, the edge through vertex B offers a shorter path of five. We update vertex D's tentative distance to five and set its parent pointer to vertex B. The priority queue then yields this edge BD with weight five, allowing us to add vertex D to our minimum spanning tree and mark it as visited. Now we examine the outgoing edges from vertex D, notably the edge connecting D to vertex E with a weight of two. Since vertex E currently has a tentative distance of ten through vertex C, this new path through vertex D offers a much shorter distance of two. We update vertex E's tentative distance to two and update its parent pointer to vertex D, preparing vertex E for extraction in the next step.

## 8 - Finalizing the MST and Total Cost
> ANIM: Trace Prim's algorithm on graph G by extracting edge DE with weight 2 to add vertex E, highlighting all final tree edges, and displaying the summed total cost of 10.

Every single vertex in our graph has now been successfully visited and incorporated into our growing network. The algorithm has traversed the graph using adjacency lists, evaluated edge weights, and maintained our priority queue without violating any structural constraints. Let us review the final collection of edges that comprise our completed minimum spanning tree. We selected the edge connecting A to C with a weight of two. We selected the edge connecting B to C with a weight of one. We selected the edge connecting B to D with a weight of five. We selected the edge connecting D to E with a weight of two. Let us sum the exact weights of the final chosen spanning tree edges: two for edge AC, plus one for edge BC, plus five for edge BD, plus two for edge DE. Adding these values together gives a grand total construction cost of ten. This exact collection of four edges connects all five cities with zero cycles and the absolute minimum possible expenditure.

## 9 - Data Structures and Complexity Analysis
> ANIM: Display a complexity breakdown table comparing adjacency matrix, binary heap, and Fibonacci heap implementations for Prim's algorithm on graph G.

The overall computational efficiency of Prim's algorithm depends heavily on the specific data structures we choose to implement it. If we represent our graph using a traditional adjacency matrix, finding the minimum weight crossing edge at each step requires scanning through every vertex row, taking linear time proportional to the number of vertices squared. For a graph with V vertices, this results in a total time complexity of order V squared. However, if we use an adjacency list representation combined with a binary heap as our priority queue, the performance profile improves dramatically. Each vertex is inserted and extracted from the binary heap in logarithmic time relative to the number of vertices, and every edge is examined once during graph traversal. This brings the total time complexity down to order E log V, where E represents the number of edges and V represents the number of vertices. For even greater theoretical efficiency, replacing the binary heap with a specialized Fibonacci heap amortizes the decrease key operation down to constant time, yielding an improved time complexity of order E plus V log V. Choosing the right data structure allows computer scientists to scale Prim's algorithm to massive networks containing millions of nodes and edges without running into computational bottlenecks.

## 10 - Recap and Edge-Centric Alternatives
> ANIM: Recap Prim's vertex-centric growing tree approach on graph G and pose the question of how an edge-centric approach like Kruskal's compares.

Prim's algorithm provides an elegant, vertex centric solution for finding minimum spanning trees by systematically growing a single connected component outward from an initial starting node using greedy choices governed by the cut property. By maintaining tentative distances and leveraging efficient priority queues over adjacency lists, we achieve an optimal running time of order E log V. Yet, growing a tree outward from a single starting vertex is not the only way to tackle this problem. What happens if we abandon the idea of growing a single tree entirely, and instead consider an edge centric strategy that sorts every single edge in the graph by weight and builds the forest from the bottom up?

