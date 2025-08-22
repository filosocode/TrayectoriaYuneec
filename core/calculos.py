from geopy.distance import distance

def calcular_distancia_horizontal(p1, p2):
    """Calcula la distancia horizontal en metros entre dos puntos (lat, lon)."""
    return distance(
        (p1["params"][4], p1["params"][5]),
        (p2["params"][4], p2["params"][5])
    ).meters

def calcular_distancia_vertical(p1, p2):
    """Calcula la diferencia de altitud entre dos puntos."""
    return p2["params"][6] - p1["params"][6]

def calcular_hipotenusa(dh, dv):
    """Calcula la distancia 3D entre dos puntos (teorema de Pitágoras)."""
    return (dh**2 + dv**2) ** 0.5

def calcular_tiempo_estimado(dh, v_horizontal):
    """Tiempo para recorrer la distancia horizontal a una velocidad dada."""
    return dh / v_horizontal if v_horizontal != 0 else float("inf")

def calcular_velocidad(distancia, tiempo):
    """Velocidad en m/s dados metros y segundos."""
    return distancia / tiempo if tiempo != 0 else 0

def ajustar_tiempo_por_velocidad_vertical(dv):
    """Calcula el tiempo vertical y la velocidad vertical según subida o bajada."""
    max_subida = 3.0
    max_bajada = 2.5

    if dv > 0:
        return dv / max_subida, max_subida
    elif dv < 0:
        return abs(dv) / max_bajada, max_bajada
    else:
        return 0, 0
