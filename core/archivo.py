import os
import json
from datetime import datetime

def cargar_plan_desde_archivo(path: str) -> dict:
    """Carga un archivo .plan y devuelve el diccionario JSON."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar_plan(plan: dict, original_path: str) -> str:
    """Guarda el plan modificado con sufijo de timestamp."""
    base = os.path.splitext(original_path)[0]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    new_path = f"{base}_Vel_{timestamp}.plan"

    with open(new_path, "w", encoding="utf-8") as f:
        json.dump(plan, f, indent=4)

    return new_path
