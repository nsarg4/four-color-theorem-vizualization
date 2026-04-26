import logic
import countries


res = []
with open("results_back.txt", "w", encoding="utf-8") as f:
    for name, file in countries.COUNTRIES_CONFIG.items():
        try:
            gdf, _ = logic.load_and_prepare_data(f"./maps/{file}")
            G = logic.build_graph(gdf)
            
            nodes, coloring = logic.get_coloring_backtracking(G)
            
            num_colors = len(set(coloring.values()))
            
            result_str = f"{name}: {num_colors}"
            res.append(num_colors)
            
            print(result_str)
            f.write(result_str + "\n")
            
        except Exception:
            continue

print("1: ", res.count(1),"2: ", res.count(2),"3: ", res.count(3),"4: ", res.count(4),"5: ", res.count(5),"6: ", res.count(6))