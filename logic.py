import geopandas as gpd
import networkx as nx

def load_and_prepare_data(path):
    gdf = gpd.read_file(path)
    gdf['NAME_1'] = gdf['NAME_1'].astype(str).str.strip()
    
    positions = {row['NAME_1']: (row.geometry.representative_point().x, 
                                 row.geometry.representative_point().y) 
                 for _, row in gdf.iterrows()}
    return gdf, positions

def build_graph(gdf):
    G = nx.Graph()
    G.add_nodes_from(gdf['NAME_1'])
    
    for _, row in gdf.iterrows():
        u = row['NAME_1']
        neighbors = gdf[gdf.geometry.intersects(row.geometry.buffer(0.00001))]['NAME_1']
        for v in neighbors:
            if u != v:
                G.add_edge(u, v)
    return G

def get_coloring(G):
    nodes = sorted(G.nodes(), key=lambda x: G.degree(x), reverse=True)
    coloring = {}
    for node in nodes:
        used_colors = {coloring[nb] for nb in G.neighbors(node) if nb in coloring}
        color = 0
        while color in used_colors:
            color += 1
        coloring[node] = color
    return nodes, coloring


def get_coloring_dsatur(G):
    coloring = {}
    ordered_nodes = []
    
    while len(coloring) < G.number_of_nodes():
        best_node = None
        max_sat = -1
        max_deg = -1
        
        for node in G.nodes():
            if node in coloring:
                continue
            
            neighbor_colors = {coloring[nb] for nb in G.neighbors(node) if nb in coloring}
            sat = len(neighbor_colors)
            
            deg = len([nb for nb in G.neighbors(node) if nb not in coloring])
            
            if sat > max_sat:
                max_sat, max_deg, best_node = sat, deg, node
            elif sat == max_sat:
                if deg > max_deg:
                    max_deg, best_node = deg, node
        
        used_colors = {coloring[nb] for nb in G.neighbors(best_node) if nb in coloring}
        color = 0
        while color in used_colors:
            color += 1
            
        coloring[best_node] = color
        ordered_nodes.append(best_node)
        
    return ordered_nodes, coloring


import sys

sys.setrecursionlimit(2000)

def get_coloring_backtracking(G, max_colors=4):
    
    nodes_sorted = sorted(G.nodes(), key=lambda x: G.degree(x), reverse=True)
    
    def is_safe(node, color, coloring):
        for neighbor in G.neighbors(node):
            if neighbor in coloring and coloring[neighbor] == color:
                return False
        return True

    def backtrack(node_idx, coloring, num_c):
        if node_idx == len(nodes_sorted):
            return True
        
        node = nodes_sorted[node_idx]
        for color in range(num_c):
            if is_safe(node, color, coloring):
                coloring[node] = color
                if backtrack(node_idx + 1, coloring, num_c):
                    return True
                del coloring[node]
        return False

    for attempt_colors in range(1, 10):
        final_coloring = {}
        if backtrack(0, final_coloring, attempt_colors):
            return nodes_sorted, final_coloring
    
    return nodes_sorted, {}