import math
import heapq
import streamlit as st
import networkx as nx
import matplotlib.pyplot as plt


locations = {
    "Main Gate": (0, 0),
    "Bus Gate": (0, 100),
    "Block A": (100, 50),
    "Block B": (200, 50),
    "Block C": (300, 50),
    "Block W": (100, 150),
    "Block E (Library)": (250, 150),
    "K Canteen": (150, 100),
    "Law Canteen": (250, 100),
    "Canteen": (350, 100),
    "Hostel 1": (400, 200),
    "Hostel 2": (450, 200),
    "Hostel 3": (400, 250),
    "Hostel 4": (450, 250),
    "Hostel 5 (Under Construction)": (500, 250),
    "Back Gate": (500, 50)
}

# Walkable paths (Base Physical Distance)
connections = {
    "Main Gate": {"Block A": 110, "Bus Gate": 100},
    "Bus Gate": {"Main Gate": 100, "Block W": 110},
    "Block A": {"Main Gate": 110, "Block B": 100, "Block W": 100, "K Canteen": 70},
    "Block B": {"Block A": 100, "Block C": 100, "Law Canteen": 70, "Block E (Library)": 110},
    "Block C": {"Block B": 100, "Canteen": 70, "Back Gate": 200},
    "Block W": {"Bus Gate": 110, "Block A": 100, "Block E (Library)": 150},
    "Block E (Library)": {"Block W": 150, "Block B": 110, "Law Canteen": 50, "Hostel 1": 160},
    "K Canteen": {"Block A": 70, "Law Canteen": 100},
    "Law Canteen": {"K Canteen": 100, "Block B": 70, "Block E (Library)": 50, "Canteen": 100},
    "Canteen": {"Law Canteen": 100, "Block C": 70, "Hostel 1": 110},
    "Hostel 1": {"Block E (Library)": 160, "Canteen": 110, "Hostel 2": 50, "Hostel 3": 50},
    "Hostel 2": {"Hostel 1": 50, "Hostel 4": 50, "Back Gate": 150},
    "Hostel 3": {"Hostel 1": 50, "Hostel 4": 50, "Hostel 5 (Under Construction)": 100},
    "Hostel 4": {"Hostel 2": 50, "Hostel 3": 50, "Hostel 5 (Under Construction)": 50},
    "Hostel 5 (Under Construction)": {"Hostel 3": 100, "Hostel 4": 50, "Back Gate": 200},
    "Back Gate": {"Block C": 200, "Hostel 2": 150, "Hostel 5 (Under Construction)": 200}
}



def get_dynamic_cost(current_node, neighbor, distance, time_condition):
    if neighbor == "Hostel 5 (Under Construction)" or current_node == "Hostel 5 (Under Construction)":
        return float('inf') 
        
    if time_condition == "Lunch" and ("Canteen" in current_node or "Canteen" in neighbor):
        return distance * 1.5
        
    if time_condition == "Morning Rush" and ("Gate" in current_node or "Block" in neighbor):
        return distance * 1.5
        
    if time_condition == "Evening Rush" and ("Gate" in neighbor or "Gate" in current_node):
        return distance * 1.5
        
    return distance * 1.0

def heuristic(node, goal):
    x1, y1 = locations[node]
    x2, y2 = locations[goal]
    return math.sqrt((x1 - x2)**2 + (y1 - y2)**2)

def a_star_search(start, goal, time_condition="Normal"):
    open_set = []
    heapq.heappush(open_set, (0, start))
    came_from = {}
    
    g_score = {node: float('inf') for node in locations}
    g_score[start] = 0
    f_score = {node: float('inf') for node in locations}
    f_score[start] = heuristic(start, goal)
    
    while open_set:
        current_f, current_node = heapq.heappop(open_set)
        
        if current_node == goal:
            path = []
            while current_node in came_from:
                path.append(current_node)
                current_node = came_from[current_node]
            path.append(start)
            path.reverse() 
            return path, g_score[goal]
            
        for neighbor, base_distance in connections[current_node].items():
            dynamic_cost = get_dynamic_cost(current_node, neighbor, base_distance, time_condition)
            tentative_g_score = g_score[current_node] + dynamic_cost
            
            if tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current_node
                g_score[neighbor] = tentative_g_score
                f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score[neighbor], neighbor))
                
    return None, 0


def plot_campus_graph(path=None):
    """Draws the campus graph with offset labels to prevent clutter."""
    G = nx.Graph()
    
    for node, pos in locations.items():
        G.add_node(node, pos=pos)
        
    for node1, neighbors in connections.items():
        for node2, dist in neighbors.items():
            G.add_edge(node1, node2, weight=dist)
            
    pos = nx.get_node_attributes(G, 'pos')
    
    # 1. INCREASE CANVAS SIZE to spread things out
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # 2. DRAW EDGES first so they sit in the background
    nx.draw_networkx_edges(G, pos, edge_color='#B0B0B0', style='dashed', ax=ax)
    
    # 3. DRAW SMALL NODES (like map pins) - FIXED LINE
    nx.draw_networkx_nodes(G, pos, node_color='lightblue', node_size=300, ax=ax)
    
    # 4. OFFSET THE NODE LABELS (Move them slightly UP on the Y-axis)
    pos_labels = {node: (x, y + 12) for node, (x, y) in pos.items()}
    
    # Add a white background box to the text so lines don't cross through words
    bbox_style = dict(boxstyle="round,pad=0.2", ec="white", fc="white", alpha=0.8)
    nx.draw_networkx_labels(G, pos_labels, font_size=8, font_weight='bold', 
                            bbox=bbox_style, ax=ax)
    
    # 5. DRAW EDGE LABELS (Distances)
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7, 
                                 font_color='darkblue', ax=ax)
    
    # 6. HIGHLIGHT PATH (if one is provided)
    if path:
        path_edges = [(path[i], path[i+1]) for i in range(len(path)-1)]
        nx.draw_networkx_nodes(G, pos, nodelist=path, node_color='#32CD32', node_size=400, ax=ax) # Green pins
        nx.draw_networkx_edges(G, pos, edgelist=path_edges, edge_color='red', width=3.5, ax=ax)
        ax.set_title("Calculated A* Route", fontsize=16, fontweight='bold', color='red', pad=20)
    else:
        ax.set_title("Original Campus Graph (Distances in meters)", fontsize=16, fontweight='bold', pad=20)
        
    # Remove the standard matplotlib axes border for a cleaner look
    ax.axis('off')
    
    return fig
# ==========================================
# SECTION 3: STREAMLIT FRONTEND UI (Main Screen)
# ==========================================

st.title("📍 AI-Based Smart Campus Navigation System")
st.write("Find the optimal route across Nirma University using A* Search with Dynamic Cost calculation.")

st.markdown("---")
st.subheader("Navigation Settings")

# Place inputs side-by-side using columns
col1, col2 = st.columns(2)

location_names = list(locations.keys())
with col1:
    start_node = st.selectbox("Select Source Location:", location_names)
with col2:
    end_node = st.selectbox("Select Destination Location:", location_names, index=len(location_names)-1)

time_input = st.selectbox(
    "Select Current Time / Traffic:", 
    [
        "Normal (No crowds)", 
        "Morning Rush (08:30 - 09:30)", 
        "Lunch (12:30 - 13:30)", 
        "Evening Rush (16:00 - 17:00)"
    ]
)

condition_map = {
    "Normal (No crowds)": "Normal",
    "Morning Rush (08:30 - 09:30)": "Morning Rush",
    "Lunch (12:30 - 13:30)": "Lunch",
    "Evening Rush (16:00 - 17:00)": "Evening Rush"
}
selected_condition = condition_map[time_input]

st.markdown("---")

# SHOW ORIGINAL GRAPH (Always visible)
st.subheader("🗺️ Campus Layout")
original_fig = plot_campus_graph()
st.pyplot(original_fig)

st.markdown("---")

# ROUTE CALCULATION
if st.button("Find Best Route", type="primary"):
    if start_node == end_node:
        st.warning("⚠️ Source and Destination are the same. You are already there!")
    else:
        st.write(f"Calculating best route during **{selected_condition}**...")
        
        path, total_cost = a_star_search(start_node, end_node, selected_condition)
        
        if path:
            st.success("✅ Optimal Route Found!")
            
            path_string = " ➔ ".join(path)
            st.markdown(f"### 🚶‍♂️ Recommended Path:\n**{path_string}**")
            st.info(f"**Total Effective Cost:** {total_cost:.1f} units")
            
            if selected_condition != "Normal":
                st.caption(f"💡 *Notice: The AI automatically adjusted edge costs to avoid {selected_condition} traffic.*")
                
            if "Hostel 5 (Under Construction)" in location_names:
                st.caption("🚧 *Notice: Hostel 5 is under construction and was marked as an impassable node.*")
                
            # SHOW PATH GRAPH
            st.subheader("🎯 Route Visualization")
            path_fig = plot_campus_graph(path)
            st.pyplot(path_fig)
                
        else:
            st.error("❌ No valid route found! The path is completely blocked.")