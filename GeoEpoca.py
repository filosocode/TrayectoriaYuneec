import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import json
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D
from geopy.distance import distance
from datetime import datetime
import os
import glob

# Variables globales para los datos de la animación
anim_latitudes = []
anim_longitudes = []
anim_alturas = []
anim_etiquetas = []
anim_velocidades_verticales = []


# Funciones para los cálculos
def calcular_distancia_horizontal(punto1, punto2):
    return distance(
        (punto1["params"][4], punto1["params"][5]),
        (punto2["params"][4], punto2["params"][5]),
    ).meters


def calcular_distancia_vertical(punto1, punto2):
    return punto2["params"][6] - punto1["params"][6]


def calcular_hipotenusa(distancia_horizontal, distancia_vertical):
    return (distancia_horizontal**2 + distancia_vertical**2) ** 0.5


def calcular_tiempo_estimado(distancia_horizontal, velocidad_crucero):
    return (
        distancia_horizontal / velocidad_crucero
        if velocidad_crucero != 0
        else float("inf")
    )


def calcular_velocidad(metros, tiempo):
    return metros / tiempo if tiempo != 0 else 0


def ajustar_tiempo_por_velocidad_vertical(distancia_vertical):
    max_velocidad_subida = 2.7
    max_velocidad_bajada = 2.3

    if distancia_vertical > 0:  # Subida
        tiempo_vertical = distancia_vertical / max_velocidad_subida
        velocidad_vertical = max_velocidad_subida
    elif distancia_vertical < 0:  # Bajada
        tiempo_vertical = abs(distancia_vertical) / max_velocidad_bajada
        velocidad_vertical = max_velocidad_bajada
    else:  # Sin cambio en la altitud
        tiempo_vertical = 0
        velocidad_vertical = 0

    return tiempo_vertical, velocidad_vertical


def guardar_archivo_plan(plan_vuelo, original_filename):
    import os

    # Extraer el nombre del archivo sin la extensión
    base_filename = os.path.splitext(original_filename)[0]

    # Añadir _Vel al nombre del archivo y agregar fecha y hora
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_filename = f"{base_filename}_Vel_{now}.plan"

    try:
        with open(new_filename, "w") as file:
            json.dump(plan_vuelo, file, indent=4)
        messagebox.showinfo(
            "Archivo guardado", f"Se ha guardado el archivo en: {new_filename}"
        )
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo guardar el archivo: {str(e)}")


def procesar_plan(plan_vuelo, original_filename):
    global anim_latitudes, anim_longitudes, anim_alturas, anim_etiquetas, anim_velocidades_verticales
    try:
        velocidad_crucero = int(
            velocidad_crucero_var.get()
        )  # Obtener la velocidad de crucero del campo de entrada

        # Actualizar el valor de cruiseSpeed en el plan de vuelo
        plan_vuelo["mission"]["cruiseSpeed"] = velocidad_crucero

        waypoints = plan_vuelo["mission"]["items"]
        text_output.delete(1.0, tk.END)
        new_waypoints = []

        # Listas para los gráficos
        latitudes = []
        longitudes = []
        alturas = []
        velocidades_horizontales = []
        velocidades_verticales = []
        etiquetas = []

        for i in range(len(waypoints) - 1):
            punto1 = waypoints[i]
            punto2 = waypoints[i + 1]

            if len(punto1["params"]) < 7 or len(punto2["params"]) < 7:
                text_output.insert(
                    tk.END, f"Waypoint {i+1} o {i+2} no tiene suficientes parámetros.\n"
                )
                continue

            # Ajustar el campo 3 de params a None si el comando es 16
            if punto1["command"] == 16:
                punto1["params"][1] = 12
                punto1["params"][2] = -1
                punto1["params"][3] = None

            new_waypoints.append(punto1)

            distancia_horizontal = calcular_distancia_horizontal(punto1, punto2)
            distancia_vertical = calcular_distancia_vertical(punto1, punto2)
            hipotenusa = calcular_hipotenusa(distancia_horizontal, distancia_vertical)
            tiempo_estimado_horizontal = calcular_tiempo_estimado(
                distancia_horizontal, velocidad_crucero
            )

            tiempo_vertical, velocidad_vertical = ajustar_tiempo_por_velocidad_vertical(
                distancia_vertical
            )

            tiempo_estimado_total = max(tiempo_estimado_horizontal, tiempo_vertical)

            velocidad_horizontal = calcular_velocidad(
                distancia_horizontal, tiempo_estimado_total
            )

            comando_velocidad = {
                "autoContinue": True,
                "command": 178,
                "doJumpId": punto2["doJumpId"],
                "frame": 2,
                "params": [1, velocidad_horizontal, -1, None, 0, 0, velocidad_vertical],
                "type": "SimpleItem",
            }

            new_waypoints.append(comando_velocidad)

            # Agregar datos para los gráficos
            latitudes.append(punto1["params"][4])
            longitudes.append(punto1["params"][5])
            alturas.append(punto1["params"][6])
            velocidades_horizontales.append(velocidad_horizontal)
            velocidades_verticales.append(velocidad_vertical)
            etiquetas.append(f"{i+1}")

            # Mostrar información en el text_output
            text_output.insert(tk.END, f"Waypoint {i+1}:\n")
            text_output.insert(
                tk.END, f"  - Distancia horizontal: {distancia_horizontal:.2f} metros\n"
            )
            text_output.insert(
                tk.END, f"  - Distancia vertical: {distancia_vertical:.2f} metros\n"
            )
            text_output.insert(
                tk.END, f"  - Altitud: {punto1['params'][6]:.2f} metros\n"
            )
            text_output.insert(tk.END, f"  - Hipotenusa: {hipotenusa:.2f} metros\n")
            text_output.insert(
                tk.END, f"  - Tiempo estimado: {tiempo_estimado_total:.2f} segundos\n"
            )
            text_output.insert(
                tk.END, f"  - Velocidad horizontal: {velocidad_horizontal:.2f} m/s\n"
            )
            text_output.insert(
                tk.END, f"  - Velocidad vertical: {velocidad_vertical:.2f} m/s\n\n"
            )

        # Ajf waypoints[-1]["command"] == 16:
            waypoints[-1]["params"][1] = 12
            waypoints[-1]["params"][2] = -1
            waypoints[-1]["params"][3] = None

        while len(velocidades_horizontales) < len(latitudes):
            velocidades_horizontales.append(0)
        while len(velocidades_verticales) < len(latitudes):
            velocidades_verticales.append(0)

        new_waypoints.append(waypoints[-1])
        plan_vuelo["mission"]["items"] = new_waypoints
        guardar_archivo_plan(plan_vuelo, original_filename)

        anim_latitudes = latitudes
        anim_longitudes = longitudes
        anim_alturas = alturas
        anim_etiquetas = etiquetas
        anim_velocidades_verticales = velocidades_verticales

        fig, axs = plt.subplots(3, 1, figsize=(10, 15))
        fig.suptitle("Trayectoria del Dron")

        axs[0].plot(latitudes, longitudes, marker="o")
        for i, txt in enumerate(etiquetas):
            axs[0].annotate(txt, (latitudes[i], longitudes[i]))
        axs[0].set_title("Trayectoria (Latitud vs Longitud)")
        axs[0].set_xlabel("Latitud")
        axs[0].set_ylabel("Longitud")

        axs[1].plot(range(len(alturas)), alturas, marker="o")
        for i, txt in enumerate(etiquetas):
            axs[1].annotate(txt, (i, alturas[i]))
        axs[1].set_title("Altura en cada Waypoint")
        axs[1].set_xlabel("Waypoint")
        axs[1].set_ylabel("Altura (m)")

        axs[2].plot(
            range(len(velocidades_horizontales)),
            velocidades_horizontales,
            label="Velocidad Horizontal",
            marker="o",
        )
        for i, txt in enumerate(etiquetas):
            axs[2].annotate(
                f"{velocidades_horizontales[i]: .2f} m/s",
                (i, velocidades_horizontales[i]),
            )
        axs[2].plot(
            range(len(velocidades_verticales)),
            velocidades_verticales,
            label="Velocidad Vertical",
            marker="x",
        )
        for i, txt in enumerate(etiquetas):
            axs[2].annotate(
                f"{velocidades_verticales[i]: .2f} m/s", (i, velocidades_verticales[i])
            )
        axs[2].set_title("Velocidades")
        axs[2].set_xlabel("Waypoint")
        axs[2].set_ylabel("Velocidad (m/s)")
        axs[2].legend()

        plt.tight_layout(rect=[0, 0, 1, 0.96])
        plt.show()

    except Exception as e:
        messagebox.showerror("Error", f"Error al procesar el plan de vuelo: {str(e)}")


def cargar_archivo_plan():
    filename = filedialog.askopenfilename(
        filetypes=[("Plan files", "*.plan"), ("All files", "*.*")]
    )
    if filename:
        try:
            with open(filename, "r") as file:
                plan_vuelo = json.load(file)
            procesar_plan(plan_vuelo, filename)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo: {str(e)}")


def iniciar_animacion():
    try:
        fig = plt.figure()
        ax = fig.add_subplot(111, projection="3d")

        ax.plot(
            anim_latitudes,
            anim_longitudes,
            anim_alturas,
            marker="o",
            color="b",
            label="Trayectoria",
        )
        ax.plot(
            anim_latitudes,
            anim_longitudes,
            [0] * len(anim_alturas),
            color="g",
            linestyle="--",
            label="Proyección en el suelo",
        )

        for i, txt in enumerate(anim_etiquetas):
            ax.text(
                anim_latitudes[i],
                anim_longitudes[i],
                anim_alturas[i],
                txt,
                color="black",
            )

        ax.set_xlabel("Latitud")
        ax.set_ylabel("Longitud")
        ax.set_zlabel("Altitud")
        ax.set_title("Animación de la Trayectoria del Dron")
        ax.legend()

        def update(num, latitudes, longitudes, alturas, line):
            line.set_data(latitudes[: num + 1], longitudes[: num + 1])
            line.set_3d_properties(alturas[: num + 1])
            return (line,)

        (line,) = ax.plot([], [], [], marker="o", color="r")
        ani = FuncAnimation(
            fig,
            update,
            frames=len(anim_latitudes),
            fargs=(anim_latitudes, anim_longitudes, anim_alturas, line),
            interval=200,
            blit=True,
        )

        fig2, ax2 = plt.subplots()
        ax2.plot(
            range(len(anim_velocidades_verticales)),
            anim_velocidades_verticales,
            marker="x",
            color="blue",
        )
        ax2.set_title("Velocidad Vertical")
        ax2.set_xlabel("Waypoint")
        ax2.set_ylabel("Velocidad Vertical (m/s)")
        ax2.grid(True)

        plt.show()

    except Exception as e:
        messagebox.showerror("Error", f"Error al iniciar la animación: {str(e)}")


# Función para reiniciar la aplicación
def reiniciar_aplicacion():
    velocidad_crucero_var.set("10")  # Restablecer el valor por defecto
    entry_velocidad_crucero.config(state="normal")
    btn_cargar.config(state="disabled")
    btn_iniciar_animacion.config(state="disabled")
    text_output.delete(1.0, tk.END)


# Centrar la ventana
def centrar_ventana(root):
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")


def on_enter(event):
    if event.widget["state"] == "normal":
        event.widget["bg"] = "#ed6223"
        event.widget["fg"] = "black"


def on_leave(event):
    if event.widget["state"] == "normal":
        event.widget["bg"] = "#FFFFFF"
        event.widget["fg"] = "#0E4D92"


# Crear la interfaz gráfica
root = tk.Tk()
root.title("Calculo de Velocidades")
root.configure(bg="#0E4D92")


def buscar_logo():
    posibles_rutas = glob.glob("**/anka.png", recursive=True)
    if posibles_rutas:
        return posibles_rutas[0]
    else:
        messagebox.showerror(
            "Error", "No se encontró la imagen del logo en el directorio."
        )
        return None


# Añadir logo
logo_path = buscar_logo()
if logo_path:
    logo_img = Image.open(logo_path)
    logo_img = logo_img.resize(
        (150, 80), Image.Resampling.LANCZOS
    )  # Ajusta el tamaño si es necesario
    logo_photo = ImageTk.PhotoImage(logo_img)
    logo_label = tk.Label(root, image=logo_photo, bg="#0E4D92")
    logo_label.pack(pady=10)

frame = tk.Frame(root, bg="#0E4D92")
frame.pack(padx=10, pady=10)

btn_cargar = tk.Button(
    frame,
    text="Cargar Plan de Vuelo",
    command=cargar_archivo_plan,
    state="disabled",
    bg="#FFFFFF",
    fg="#0E4D92",
)
btn_cargar.pack(side=tk.LEFT, padx=5)
btn_cargar.bind("<Enter>", on_enter)
btn_cargar.bind("<Leave>", on_leave)

btn_iniciar_animacion = tk.Button(
    frame,
    text="Iniciar Animación",
    command=iniciar_animacion,
    state="disabled",
    bg="#FFFFFF",
    fg="#0E4D92",
)
btn_iniciar_animacion.pack(side=tk.LEFT, padx=5)
btn_iniciar_animacion.bind("<Enter>", on_enter)
btn_iniciar_animacion.bind("<Leave>", on_leave)

btn_reiniciar = tk.Button(
    frame,
    text="Reiniciar Aplicación",
    command=reiniciar_aplicacion,
    bg="#FFFFFF",
    fg="#0E4D92",
)
btn_reiniciar.pack(side=tk.LEFT, padx=5)
btn_reiniciar.bind("<Enter>", on_enter)
btn_reiniciar.bind("<Leave>", on_leave)


# Entry para la velocidad de crucero con validación
def validate_integer(value):
    return value.isdigit() or value == ""


def guardar_velocidad_crucero():
    try:
        velocidad_crucero = int(velocidad_crucero_var.get())
        if velocidad_crucero > 15:
            messagebox.showwarning(
                "Advertencia", "La velocidad de crucero no puede ser mayor a 15 m/s"
            )
            return
        entry_velocidad_crucero.config(state="disabled")
        btn_cargar.config(state="normal")
        btn_iniciar_animacion.config(state="normal")
    except ValueError:
        messagebox.showerror(
            "Error", "La velocidad de crucero debe ser un número entero"
        )


velocidad_crucero_var = tk.StringVar()
velocidad_crucero_var.set("10")  # Valor por defecto
vc_validation = root.register(validate_integer)
entry_velocidad_crucero = tk.Entry(
    frame,
    textvariable=velocidad_crucero_var,
    validate="key",
    validatecommand=(vc_validation, "%P"),
)
entry_velocidad_crucero.pack(side=tk.LEFT, padx=5)

label_velocidad_crucero = tk.Label(
    frame, text="Velocidad Crucero (m/s):", bg="#0E4D92", fg="#FFFFFF"
)
label_velocidad_crucero.pack(side=tk.LEFT)

btn_guardar_velocidad = tk.Button(
    frame,
    text="Guardar Velocidad Crucero",
    command=guardar_velocidad_crucero,
    bg="#FFFFFF",
    fg="#0E4D92",
)
btn_guardar_velocidad.pack(side=tk.LEFT, padx=5)
btn_guardar_velocidad.bind("<Enter>", on_enter)
btn_guardar_velocidad.bind("<Leave>", on_leave)

text_output = tk.Text(root, height=20, width=100)
text_output.pack(padx=10, pady=10)

# Etiqueta de derechos reservados sin borde blanco
etiqueta_derechos = tk.Label(
    root,
    text="© 2024 GRUPO ANKA SAS Todos los derechos reservados.",
    font=("Arial", 10),
    bg="#0E4D92",
    fg="white",
)
etiqueta_derechos.pack(pady=10)
# Centrar la ventana
centrar_ventana(root)

root.mainloop()
