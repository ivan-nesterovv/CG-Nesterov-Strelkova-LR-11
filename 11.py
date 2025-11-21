import tkinter as tk
import math

class IcosahedronViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Проективные преобразования - икосаэдр")
        self.root.geometry("800x600")

        self.vertices = []
        self.edges = []

        self.rotation_x = 0
        self.rotation_y = 0
        self.rotation_z = 0

        self.center_x = 400
        self.center_y = 300
        self.scale = 150

        self.orthographic = True

        self.create_icosahedron()
        self.create_widgets()
        self.draw_icosahedron()

        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<Button-1>", self.on_mouse_click)

    def create_icosahedron(self):
        phi = (1 + math.sqrt(5)) / 2

        self.vertices = [
            (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
            (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
            (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)
        ]

        self.vertices = [self.normalize_vertex(v) for v in self.vertices]

        self.edges = []
        for i in range(len(self.vertices)):
            for j in range(i + 1, len(self.vertices)):
                if self.distance(self.vertices[i], self.vertices[j]) < 1.8:
                    self.edges.append((i, j))

    def normalize_vertex(self, vertex):
        x, y, z = vertex
        length = math.sqrt(x * x + y * y + z * z)
        return (x / length, y / length, z / length)

    def distance(self, v1, v2):
        x1, y1, z1 = v1
        x2, y2, z2 = v2
        return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)

    def rotate_vertex(self, vertex, rx, ry, rz):
        x, y, z = vertex

        y_rot = y * math.cos(rx) - z * math.sin(rx)
        z_rot = y * math.sin(rx) + z * math.cos(rx)
        y, z = y_rot, z_rot

        x_rot = x * math.cos(ry) + z * math.sin(ry)
        z_rot = -x * math.sin(ry) + z * math.cos(ry)
        x, z = x_rot, z_rot

        x_rot = x * math.cos(rz) - y * math.sin(rz)
        y_rot = x * math.sin(rz) + y * math.cos(rz)
        x, y = x_rot, y_rot

        return (x, y, z)

    def project_vertex(self, vertex):
        x, y, z = vertex

        if self.orthographic:
            x_proj = x
            y_proj = y
        else:
            distance = 3
            factor = distance / (distance - z)
            x_proj = x * factor
            y_proj = y * factor

        screen_x = self.center_x + x_proj * self.scale
        screen_y = self.center_y - y_proj * self.scale

        return (screen_x, screen_y)

    def create_widgets(self):
        control_frame = tk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        self.projection_var = tk.BooleanVar(value=self.orthographic)

        tk.Radiobutton(control_frame, text="Ортогональная проекция", variable=self.projection_var,
                       value=True, command=self.toggle_projection).pack(side=tk.LEFT, padx=10)
        tk.Radiobutton(control_frame, text="Центральная проекция", variable=self.projection_var,
                       value=False, command=self.toggle_projection).pack(side=tk.LEFT, padx=10)

        self.canvas = tk.Canvas(self.root, width=800, height=500, bg="white")
        self.canvas.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)


    def toggle_projection(self):
        self.orthographic = self.projection_var.get()
        self.draw_icosahedron()

    def on_mouse_click(self, event):
        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

    def on_mouse_drag(self, event):
        dx = event.x - self.last_mouse_x
        dy = event.y - self.last_mouse_y

        self.rotation_y += dx * 0.01
        self.rotation_x += dy * 0.01

        self.last_mouse_x = event.x
        self.last_mouse_y = event.y

        self.draw_icosahedron()

    def draw_icosahedron(self):
        self.canvas.delete("all")

        rotated_vertices = []
        projected_vertices = []

        for vertex in self.vertices:
            rotated = self.rotate_vertex(vertex, self.rotation_x, self.rotation_y, self.rotation_z)
            projected = self.project_vertex(rotated)
            rotated_vertices.append(rotated)
            projected_vertices.append(projected)

        for edge in self.edges:
            i, j = edge
            x1, y1 = projected_vertices[i]
            x2, y2 = projected_vertices[j]

            self.canvas.create_line(x1, y1, x2, y2, fill="blue", width=2)

        for x, y in projected_vertices:
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="red", outline="red")

        proj_type = "Ортогональная" if self.orthographic else "Центральная"
        info_text = f"Проекция: {proj_type}. Используйте мышь для вращения"
        self.canvas.create_text(10, 10, text=info_text, anchor=tk.NW, fill="black", font=("Arial", 10))


def main():
    root = tk.Tk()
    app = IcosahedronViewer(root)
    root.mainloop()


if __name__ == "__main__":
    main()