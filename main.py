import numpy as np
from shapely.geometry import Polygon, Point, LineString
from scipy.spatial import Voronoi
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random
import tkinter as tk
import matplotlib.cm as cm

def largest_empty_circle(points, boundary_coords):
    points = np.array(points)
    boundary_poly = Polygon(boundary_coords)
    
    vor = Voronoi(points)
    candidates = []
    
    for v in vor.vertices:
        if boundary_poly.contains(Point(v)):
            candidates.append((v[0], v[1]))
    
    for ridge_vertices in vor.ridge_vertices:
        if -1 in ridge_vertices:
            continue
        p1, p2 = vor.vertices[ridge_vertices]
        inter = LineString([p1, p2]).intersection(boundary_poly.boundary)
        if not inter.is_empty:
            if inter.geom_type == "Point":
                candidates.append((inter.x, inter.y))
            elif inter.geom_type == "MultiPoint":
                for pt in inter:
                    candidates.append((pt.x, pt.y))
    
    candidates.extend(boundary_coords)
    
    best_point, best_radius = None, -1
    for cx, cy in candidates:
        min_dist = np.min(np.linalg.norm(points - np.array([cx, cy]), axis=1))
        if boundary_poly.contains(Point(cx, cy)) and min_dist > best_radius:
            best_radius = min_dist
            best_point = (cx, cy)
    
    return best_point[0], best_point[1], best_radius

def run(points):
    size = 4
    if len(points) < 4:
        points.append((random.uniform(0, size), random.uniform(0, size)))
        return run(points)
    obstacle_points = points.copy()
    boundary_polygon = [(0, 0), (size, 0), (size, size), (0, size), (0, 0)]

    for _ in range(10):
        cx, cy, r = largest_empty_circle(obstacle_points, boundary_polygon)
        obstacle_points.append((cx, cy))
    
    return obstacle_points, boundary_polygon, points

def plot(points, boundary_polygon, frame, original_points):
    fig, ax = plt.subplots(figsize=(5,5))
    boundary_poly = Polygon(boundary_polygon)
    bx, by = boundary_poly.exterior.xy
    ax.plot(bx, by, 'k-', lw=2, label='Boundary')
    
    points_arr = np.array(points)
    original_arr = np.array(original_points)
    
    # Plot original points in green
    ax.plot(original_arr[:, 0], original_arr[:, 1], 'o', color='lime', label='Original Points')
    
    # Plot added points in red
    added_points = [p for p in points if p not in original_points]
    if added_points:
        cmap = cm.get_cmap('Reds', len(added_points))
        for i, p in enumerate(added_points):
            ax.plot(p[0], p[1], 'o', color=cmap(i), label='New Points' if i==0 else "")
        
    # Largest empty circle based on current points
    cx, cy, r = largest_empty_circle(points, boundary_polygon)
    circle = plt.Circle((cx, cy), r, color='blue', fill=False, lw=2, label='Largest Empty Circle')
    ax.add_artist(circle)
    ax.plot(cx, cy, 'bo')
    
    ax.set_aspect('equal', 'box')
    ax.legend()

    for widget in frame.winfo_children():
        widget.destroy()

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

def main():
    root = tk.Tk()
    root.title("Largest Empty Circle")
    
    frame = tk.Frame(root)
    frame.pack(fill="both", expand=True)
    
    def rerun():
        # points = [(1, 1), (2, 1)]
        points = []

        new_points, boundary, original_points = run(points)
        plot(new_points, boundary, frame, original_points)
    
    button = tk.Button(root, text="Run Again", command=rerun)
    button.pack(side="bottom")
    
    rerun()  # initial run
    root.mainloop()

if __name__ == "__main__":
    main()
