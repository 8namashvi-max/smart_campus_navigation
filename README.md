# 📍 AI-Based Smart Campus Navigation System

An intelligent campus route-finding web application for **Nirma University** powered by the **A\* (A-Star) Search algorithm**. Unlike standard shortest-path tools that only consider physical distance, this system dynamically adjusts path costs based on time-of-day crowd conditions and automatically avoids areas under construction.

---

## ✨ Key Features

- **A\* Search Pathfinding:** Uses an informed search strategy ($f(n) = g(n) + h(n)$) with a Euclidean distance heuristic and a min-heap priority queue (`heapq`) for fast, optimal route calculation.
- **Dynamic Crowd-Aware Costing:** Adjusts edge weights in real time based on selected campus traffic conditions (Normal, Morning Rush, Lunch, Evening Rush).
- **Construction / Obstacle Avoidance:** Automatically marks impassable areas (e.g., *Hostel 5 (Under Construction)*) with infinite cost ($\infty$) so the algorithm routes around them.
- **Interactive Web Interface:** Built with Streamlit for easy selection of source, destination, and time/traffic conditions.
- **Visual Route Mapping:** Renders the 16-node campus graph using NetworkX and Matplotlib, highlighting the recommended route with green nodes and red edges.

---

## 🧠 How It Works

### 1. A\* Search Algorithm
For each campus location (node $n$), the algorithm evaluates:

$$f(n) = g(n) + h(n)$$

- **$g(n)$:** Actual accumulated cost from the start node to node $n$ (incorporating dynamic traffic multipliers).
- **$h(n)$:** Straight-line (Euclidean) distance from node $n$ to the goal, computed from $(x, y)$ coordinates:
  $$h(n) = \sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2}$$

> **Design Note:** Dynamic multipliers are applied *only* to the edge cost $g(n)$ and never to the heuristic $h(n)$, keeping the straight-line heuristic admissible.

### 2. Dynamic Cost Rules
The `get_dynamic_cost()` function modifies edge weights based on the selected condition:

| Condition | Time Window | Affected Paths | Cost Multiplier |
| :--- | :--- | :--- | :--- |
| **Normal** | Off-peak | All walkable paths | `1.0x` |
| **Morning Rush** | 08:30 – 09:30 | Paths connected to Gates & Academic Blocks | `1.5x` |
| **Lunch** | 12:30 – 13:30 | Paths touching any Canteen (`K Canteen`, `Law Canteen`, `Canteen`) | `1.5x` |
| **Evening Rush** | 16:00 – 17:00 | Paths connected to Gates | `1.5x` |
| **Under Construction** | Always | Any path touching `Hostel 5 (Under Construction)` | `∞` (Blocked) |

---

## 🏗️ System Architecture

1. **User Input Layer (`Streamlit`):** Collects source, destination, and time/traffic condition.
2. **Data Layer (`Python Dicts` + `NetworkX`):** Stores 16 campus locations with $(x, y)$ coordinates and weighted walkable connections.
3. **Processing Layer (`heapq` + `math`):** Runs `a_star_search()` using a priority queue and Euclidean heuristic.
4. **Novelty Layer (`get_dynamic_cost()`):** Evaluates real-world crowd multipliers and construction blocks on every edge check.
5. **Output Layer (`Matplotlib` + `Streamlit`):** Displays the optimal path, total effective cost, notices, and the highlighted campus map.

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Frontend UI:** [Streamlit](https://streamlit.io/)
- **Graph Modeling:** [NetworkX](https://networkx.org/)
- **Visualization:** [Matplotlib](https://matplotlib.org/)
- **Core Standard Libraries:** `heapq` (priority queue), `math` (Euclidean heuristic)

---

## 🚀 Getting Started

### Prerequisites
Make sure you have Python 3.8+ installed. Install the required packages:

```bash
pip install streamlit networkx matplotlib
