import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import glob

from core.archivo import cargar_plan_desde_archivo, guardar_plan
from core.procesador import procesar_plan
from core.graficos import animar_trayectoria_3d

anim_latitudes = []
anim_longitudes = []
anim_alturas = []
anim_etiquetas = []
anim_velocidades_verticales = []

velocidad_crucero_var = None
entry_velocidad_crucero = None
btn_cargar = None
btn_iniciar_animacion = None
text_output = None

def cargar_plan():
    filename = filedialog.askopenfilename(filetypes=[("Plan files", "*.plan")])
    if not filename:
        return
    try:
        plan = cargar_plan_desde_archivo(filename)
        velocidad = int(velocidad_crucero_var.get())
        plan_actualizado, resumen_datos = procesar_plan(plan, velocidad)
        nuevo_path = guardar_plan(plan_actualizado, filename)

        global anim_latitudes, anim_longitudes, anim_alturas, anim_etiquetas, anim_velocidades_verticales
        anim_latitudes = [wp["params"][4] for wp in plan_actualizado["mission"]["items"] if wp["command"] == 16]
        anim_longitudes = [wp["params"][5] for wp in plan_actualizado["mission"]["items"] if wp["command"] == 16]
        anim_alturas = [wp["params"][6] for wp in plan_actualizado["mission"]["items"] if wp["command"] == 16]
        anim_velocidades_verticales = [wp["params"][6] for wp in plan_actualizado["mission"]["items"] if wp["command"] == 178]
        anim_etiquetas = [str(i+1) for i in range(len(anim_latitudes))]

        text_output.delete(1.0, tk.END)
        text_output.insert(tk.END, f"Archivo guardado: {nuevo_path}\n\n")
        for i, resumen in enumerate(resumen_datos):
            text_output.insert(tk.END, f"Waypoint {i+1}:\n")
            text_output.insert(tk.END, f"  - Distancia horizontal: {resumen['distancia_horizontal']:.2f} metros\n")
            text_output.insert(tk.END, f"  - Distancia vertical: {resumen['distancia_vertical']:.2f} metros\n")
            text_output.insert(tk.END, f"  - Altitud: {resumen['altitud']:.2f} metros\n")
            text_output.insert(tk.END, f"  - Hipotenusa: {resumen['hipotenusa']:.2f} metros\n")
            text_output.insert(tk.END, f"  - Tiempo estimado: {resumen['tiempo_estimado']:.2f} segundos\n")
            text_output.insert(tk.END, f"  - Velocidad horizontal: {resumen['velocidad_horizontal']:.2f} m/s\n")
            text_output.insert(tk.END, f"  - Velocidad vertical: {resumen['velocidad_vertical']:.2f} m/s\n\n")

        btn_iniciar_animacion.config(state="normal")

    except Exception as e:
        messagebox.showerror("Error", str(e))

def iniciar_animacion():
    animar_trayectoria_3d(anim_latitudes, anim_longitudes, anim_alturas, anim_etiquetas, anim_velocidades_verticales)

def reiniciar():
    velocidad_crucero_var.set("10")
    entry_velocidad_crucero.config(state="normal")
    btn_cargar.config(state="disabled")
    btn_iniciar_animacion.config(state="disabled")
    text_output.delete(1.0, tk.END)

def on_enter(event):
    if event.widget["state"] == "normal":
        event.widget["bg"] = "#ed6223"
        event.widget["fg"] = "black"

def on_leave(event):
    if event.widget["state"] == "normal":
        event.widget["bg"] = "#FFFFFF"
        event.widget["fg"] = "#0E4D92"

def iniciar_app():
    global velocidad_crucero_var, entry_velocidad_crucero, btn_cargar, btn_iniciar_animacion, text_output

    root = tk.Tk()
    root.title("Cálculo de Velocidades")
    root.configure(bg="#0E4D92")

    def buscar_logo():
        posibles = glob.glob("**/anka.png", recursive=True)
        return posibles[0] if posibles else None

    logo_path = buscar_logo()
    if logo_path:
        logo_img = Image.open(logo_path).resize((150, 80), Image.Resampling.LANCZOS)
        logo_photo = ImageTk.PhotoImage(logo_img)
        logo_label = tk.Label(root, image=logo_photo, bg="#0E4D92")
        logo_label.image = logo_photo
        logo_label.pack(pady=10)

    frame = tk.Frame(root, bg="#0E4D92")
    frame.pack(padx=10, pady=10)

    def validar_num(valor):
        return valor.isdigit() or valor == ""

    velocidad_crucero_var = tk.StringVar(value="10")
    entry_velocidad_crucero = tk.Entry(frame, textvariable=velocidad_crucero_var, validate="key",
                                       validatecommand=(root.register(validar_num), "%P"))
    entry_velocidad_crucero.pack(side=tk.LEFT, padx=5)

    label = tk.Label(frame, text="Velocidad Crucero (m/s):", bg="#0E4D92", fg="#FFFFFF")
    label.pack(side=tk.LEFT)

    def guardar_velocidad():
        try:
            val = int(velocidad_crucero_var.get())
            if val > 15:
                messagebox.showwarning("Advertencia", "La velocidad no puede ser mayor a 15 m/s")
                return
            entry_velocidad_crucero.config(state="disabled")
            btn_cargar.config(state="normal")
        except ValueError:
            messagebox.showerror("Error", "Debe ser un número entero")

    btn_guardar = tk.Button(frame, text="Guardar Velocidad", command=guardar_velocidad,
                            bg="#FFFFFF", fg="#0E4D92")
    btn_guardar.pack(side=tk.LEFT, padx=5)
    btn_guardar.bind("<Enter>", on_enter)
    btn_guardar.bind("<Leave>", on_leave)

    btn_cargar = tk.Button(frame, text="Cargar Plan", command=cargar_plan, state="disabled",
                           bg="#FFFFFF", fg="#0E4D92")
    btn_cargar.pack(side=tk.LEFT, padx=5)
    btn_cargar.bind("<Enter>", on_enter)
    btn_cargar.bind("<Leave>", on_leave)

    btn_iniciar_animacion = tk.Button(frame, text="Iniciar Animación", command=iniciar_animacion,
                                      state="disabled", bg="#FFFFFF", fg="#0E4D92")
    btn_iniciar_animacion.pack(side=tk.LEFT, padx=5)
    btn_iniciar_animacion.bind("<Enter>", on_enter)
    btn_iniciar_animacion.bind("<Leave>", on_leave)

    btn_reset = tk.Button(frame, text="Reiniciar", command=reiniciar, bg="#FFFFFF", fg="#0E4D92")
    btn_reset.pack(side=tk.LEFT, padx=5)
    btn_reset.bind("<Enter>", on_enter)
    btn_reset.bind("<Leave>", on_leave)

    text_output = tk.Text(root, height=20, width=100)
    text_output.pack(padx=10, pady=10)

    tk.Label(root, text="© 2024 GRUPO ANKA SAS", bg="#0E4D92", fg="white").pack(pady=10)
    root.mainloop()
