import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, PathPatch
from matplotlib.path import Path
import shapely.geometry

def update_animation(frame, ax, gdf, G, positions, ordered_nodes, node_colors_map, 
                     show_graph, colors, drawn_nodes, drawn_edges, drawn_labels, on_finish):
    n = len(ordered_nodes)
    
    ax.set_autoscale_on(False)

    def draw_region(name, color):
        geom = gdf[gdf['NAME_1'] == name].geometry.values[0]
        
        if isinstance(geom, shapely.geometry.Polygon):
            geoms = [geom]
        else:
            geoms = geom.geoms
            
        for g in geoms:
            patch = Polygon(list(g.exterior.coords), facecolor=color, 
                            edgecolor='#666666', linewidth=0.5, zorder=1)
            ax.add_patch(patch)

    if show_graph:
        if frame < n: 
            name = ordered_nodes[frame]
            p = positions[name]
            drawn_nodes[name] = ax.scatter(p[0], p[1], s=120, c='#FF5733', edgecolors='black', zorder=3)
            ax.set_title(f"Node Analysis: {name}")
            
        elif frame < 2 * n: 
            idx = frame - n
            name = ordered_nodes[idx]
            for nb in G.neighbors(name):
                if nb in ordered_nodes[:idx + 1]:
                    p1, p2 = positions[name], positions[nb]
                    line, = ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color='#444444', lw=0.8, zorder=2, alpha=0.4)
                    drawn_edges.append(line)
            ax.set_title("Building Graph Connections")
            
        elif frame < 3 * n: 
            idx = frame - 2 * n
            name = ordered_nodes[idx]
            p = positions[name]
            drawn_labels[name] = ax.text(p[0], p[1], str(idx+1), color='white', fontsize=7, 
                                        fontweight='bold', ha='center', va='center', zorder=4)
            ax.set_title("Determining Processing Order")
            
        elif frame < 4 * n: 
            name = ordered_nodes[frame - 3 * n]
            color = colors[node_colors_map[name] % len(colors)]
            draw_region(name, color)
            if name in drawn_nodes: 
                drawn_nodes[name].set_facecolor(color)
            ax.set_title(f"Final Coloring: {name}")
    else:
        if frame < n:
            name = ordered_nodes[frame]
            color = colors[node_colors_map[name] % len(colors)]
            draw_region(name, color)
            ax.set_title(f"Coloring: {name}")

    total_frames = 4 * n if show_graph else n
    if frame == total_frames - 1 and on_finish:
        ax.figure.canvas.get_tk_widget().after(200, on_finish)