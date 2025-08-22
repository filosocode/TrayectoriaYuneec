import json
from core.calculos import (
    calcular_distancia_horizontal,
    calcular_distancia_vertical,
    calcular_hipotenusa,
    calcular_tiempo_estimado,
    calcular_velocidad,
    ajustar_tiempo_por_velocidad_vertical
)

def procesar_plan(plan_vuelo: dict, velocidad_crucero: float) -> tuple:
    """
    Procesa un plan de vuelo JSON, calcula velocidades, inserta comandos 178 correctamente
    con coordenadas del waypoint destino, y actualiza el plan.
    Retorna el plan modificado y un resumen de los cálculos por waypoint.
    """
    waypoints = plan_vuelo["mission"]["items"]
    nuevos_waypoints = []
    resumen_datos = []

    for i in range(len(waypoints) - 1):
        p1 = waypoints[i]
        p2 = waypoints[i + 1]

        if len(p1["params"]) < 7 or len(p2["params"]) < 7:
            continue

        if p1["command"] == 16:
            p1["params"][3] = None

        nuevos_waypoints.append(p1)

        dh = calcular_distancia_horizontal(p1, p2)
        dv = calcular_distancia_vertical(p1, p2)
        hip = calcular_hipotenusa(dh, dv)
        tiempo_h = calcular_tiempo_estimado(dh, velocidad_crucero)
        tiempo_v, v_vertical = ajustar_tiempo_por_velocidad_vertical(dv)
        tiempo_total = max(tiempo_h, tiempo_v)
        v_horizontal = calcular_velocidad(dh, tiempo_total)

        comando_178 = {
            "autoContinue": True,
            "command": 178,
            "doJumpId": p2["doJumpId"],
            "frame": p2["frame"],
            "params": [
                1,
                v_horizontal,
                -1,
                None,
                p2["params"][4],  # lat destino
                p2["params"][5],  # lon destino
                v_vertical
            ],
            "type": "SimpleItem"
        }

        nuevos_waypoints.append(comando_178)

        resumen_datos.append({
            "distancia_horizontal": dh,
            "distancia_vertical": dv,
            "altitud": p1["params"][6],
            "hipotenusa": hip,
            "tiempo_estimado": tiempo_total,
            "velocidad_horizontal": v_horizontal,
            "velocidad_vertical": v_vertical
        })

    if waypoints[-1]["command"] == 16:
        waypoints[-1]["params"][3] = None

    nuevos_waypoints.append(waypoints[-1])
    plan_vuelo["mission"]["items"] = nuevos_waypoints

    return plan_vuelo, resumen_datos
