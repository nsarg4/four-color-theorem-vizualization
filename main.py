import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import matplotlib.animation as animation
import matplotlib.pyplot as plt
import geopandas as gpd
import os
import logic, visuals, countries

class MapApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("4-colour theorem")
        self.geometry("1150x800")
        
        self.COLORS = ['#FF9999', '#99FF99', '#9999FF', '#FFFF99', '#FFCC99', '#CC99FF']
        self.SHOW_GRAPH = ctk.BooleanVar(value=True)
        self.ani = None
        
        self.gdf, self.G, self.positions = None, None, None
        self.nodes, self.coloring = [], {}
        self.country_buttons = [] 

        self.setup_ui()
        self.load_world_map()

    def setup_ui(self):
        self.panel = ctk.CTkFrame(self, width=250)
        self.panel.pack(side="left", fill="y", padx=10, pady=10)

        ctk.CTkLabel(self.panel, text="Settings", font=("Arial", 16, "bold")).pack(pady=10)
        
        ctk.CTkLabel(self.panel, text="Select Country:", font=("Arial", 12)).pack(pady=(10, 0))
        
        self.scroll_frame = ctk.CTkScrollableFrame(self.panel, width=200, height=400)
        self.scroll_frame.pack(pady=10, padx=10, fill="both", expand=True)

        all_countries = ["World Map"] + sorted(list(countries.COUNTRIES_CONFIG.keys()))
        
        for name in all_countries:
            btn = ctk.CTkButton(
                self.scroll_frame, 
                text=name, 
                fg_color="transparent", 
                text_color=("black", "white"),
                hover_color=("#ebebeb", "#323232"),
                anchor="w", 
                height=28,
                command=lambda n=name: self.on_select(n)
            )
            btn.pack(fill="x", pady=1)
            self.country_buttons.append(btn)

        self.btn_start = ctk.CTkButton(self.panel, text="Start Animation", command=self.start_animation, state="disabled")
        self.btn_start.pack(pady=10)

        self.check_box = ctk.CTkCheckBox(self.panel, text="Show Logic Steps", variable=self.SHOW_GRAPH)
        self.check_box.pack(pady=10)

        self.map_container = ctk.CTkFrame(self, fg_color="transparent")
        self.map_container.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        self.fig, self.ax = plt.subplots(figsize=(8, 8), constrained_layout=True)
        self.fig.patch.set_facecolor('#f0f0f0')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.map_container)
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(side="top", fill="both", expand=True)

        self.toolbar = NavigationToolbar2Tk(self.canvas, self.map_container)
        self.toolbar.update()
        self.toolbar.pack_forget()

    def load_world_map(self):
        path = "./maps/world_map.json"
        if os.path.exists(path):
            self.gdf = gpd.read_file(path)
            self.reset_display()
            self.canvas.draw()

    def on_select(self, name):
        self.toolbar.pack_forget()
        
        for btn in self.country_buttons:
            if btn.cget("text") == name:
                btn.configure(fg_color=("#d1d1d1", "#4a4a4a"))
            else:
                btn.configure(fg_color="transparent")

        if name == "World Map":
            self.load_world_map()
            self.btn_start.configure(state="disabled")
            return
        
        self.btn_start.configure(text="Loading...", state="disabled")
        self.update_idletasks()
            
        path = f"./maps/{countries.COUNTRIES_CONFIG[name]}"
        if os.path.exists(path):
            self.gdf, self.positions = logic.load_and_prepare_data(path)
            self.G = logic.build_graph(self.gdf)
            complex_cases = ["Philippines", "Puerto Rico", "Uganda", "Venezuela", "Yemen"]

            if name in complex_cases:
                self.nodes, self.coloring = logic.get_coloring_backtracking(self.G)
            else:
                self.nodes, self.coloring = logic.get_coloring_dsatur(self.G)

            self.btn_start.configure(text="Start Animation", state="normal")
            self.reset_display()
            self.canvas.draw()

    def reset_display(self):
        self.ax.clear()
        if self.gdf is not None:
            self.gdf.plot(ax=self.ax, color='#E0E0E0', edgecolor='#BCBCBC', linewidth=0.5)
            self.ax.set_aspect('equal', adjustable='box')
            bounds = self.gdf.total_bounds
            self.ax.set_xlim(bounds[0], bounds[2])
            self.ax.set_ylim(bounds[1], bounds[3])
        self.ax.axis('off')

    def start_animation(self):
        self.toolbar.pack_forget()
        self.toggle_ui(state="disabled")
        self.reset_display()
        
        xlim, ylim = self.ax.get_xlim(), self.ax.get_ylim()
        n = len(self.nodes)
        frames = 4 * n if self.SHOW_GRAPH.get() else n
        
        self.ani = animation.FuncAnimation(
            self.fig, visuals.update_animation, frames=frames,
            fargs=(self.ax, self.gdf, self.G, self.positions, self.nodes, 
                   self.coloring, self.SHOW_GRAPH.get(), self.COLORS, {}, [], {}, self.finish_animation),
            interval=80, repeat=False, cache_frame_data=False
        )
        
        self.ax.set_xlim(xlim)
        self.ax.set_ylim(ylim)
        self.canvas.draw()

    def toggle_ui(self, state):
        self.btn_start.configure(state=state)
        self.check_box.configure(state=state)
        for btn in self.country_buttons:
            btn.configure(state=state)

    def finish_animation(self):
        self.toggle_ui(state="normal")
        self.toolbar.pack(side="bottom", fill="x")
        self.toolbar.update()

if __name__ == "__main__":
    MapApp().mainloop()