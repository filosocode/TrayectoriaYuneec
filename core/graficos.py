import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from mpl_toolkits.mplot3d import Axes3D

def graficar_trayectoria(latitudes, longitudes, alturas, etiquetas, velocidades_h, velocidades_v):
    """Genera tres subgráficas: trayectoria 2D, altitud por waypoint, velocidades."""
    fig, axs = plt.subplots(3, 1, figsize=(10, 15))
    fig.suptitle("Trayectoria del Dron")

    # Trayectoria 2D
    axs[0].plot(latitudes, longitudes, marker="o")
    for i, txt in enumerate(etiquetas):
        axs[0].annotate(txt, (latitudes[i], longitudes[i]))
    axs[0].set_title("Trayectoria (Latitud vs Longitud)")
    axs[0].set_xlabel("Latitud")
    axs[0].set_ylabel("Longitud")

    # Altura
    axs[1].plot(range(len(alturas)), alturas, marker="o")
    for i, txt in enumerate(etiquetas):
        axs[1].annotate(txt, (i, alturas[i]))
    axs[1].set_title("Altura en cada Waypoint")
    axs[1].set_xlabel("Waypoint")
    axs[1].set_ylabel("Altura (m)")

    # Velocidades
    axs[2].plot(range(len(velocidades_h)), velocidades_h, label="Velocidad Horizontal", marker="o")
    for i, txt in enumerate(etiquetas):
        axs[2].annotate(f"{velocidades_h[i]:.2f} m/s", (i, velocidades_h[i]))

    axs[2].plot(range(len(velocidades_v)), velocidades_v, label="Velocidad Vertical", marker="x")
    for i, txt in enumerate(etiquetas):
        axs[2].annotate(f"{velocidades_v[i]:.2f} m/s", (i, velocidades_v[i]))

    axs[2].set_title("Velocidades")
    axs[2].set_xlabel("Waypoint")
    axs[2].set_ylabel("Velocidad (m/s)")
    axs[2].legend()

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.show()

def animar_trayectoria_3d(latitudes, longitudes, alturas, etiquetas, velocidades_verticales):
    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")

    ax.plot(latitudes, longitudes, alturas, marker="o", color="b", label="Trayectoria")
    ax.plot(latitudes, longitudes, [0] * len(alturas), color="g", linestyle="--", label="Proyección en el suelo")

    for i, txt in enumerate(etiquetas):
        ax.text(latitudes[i], longitudes[i], alturas[i], txt, color="black")

    ax.set_xlabel("Latitud")
    ax.set_ylabel("Longitud")
    ax.set_zlabel("Altitud")
    ax.set_title("Animación de la Trayectoria del Dron")
    ax.legend()

    def update(num, latitudes, longitudes, alturas, line):
        line.set_data(latitudes[:num + 1], longitudes[:num + 1])
        line.set_3d_properties(alturas[:num + 1])
        return (line,)

    (line,) = ax.plot([], [], [], marker="o", color="r")
    ani = FuncAnimation(
        fig, update, frames=len(latitudes), fargs=(latitudes, longitudes, alturas, line), interval=200, blit=True
    )

    # Gráfico adicional: velocidad vertical
    fig2, ax2 = plt.subplots()
    ax2.plot(range(len(velocidades_verticales)), velocidades_verticales, marker="x", color="blue")
    ax2.set_title("Velocidad Vertical")
    ax2.set_xlabel("Waypoint")
    ax2.set_ylabel("Velocidad Vertical (m/s)")
    ax2.grid(True)

    plt.show()
