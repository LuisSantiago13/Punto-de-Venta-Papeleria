import json
import os
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from uuid import uuid4


def destino_venta():
    ruta = os.environ.get("TIGRE_PRINT_VENTAS_DIR")
    return Path(ruta) if ruta else None


def importe_venta(resultado):
    centavos = int((Decimal(str(resultado["precio_total"])) * 100).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP,
    ))
    if centavos <= 0:
        raise ValueError("El importe de la impresión debe ser mayor que cero.")
    return centavos


def enviar_impresion(destino, centavos, hojas, modo):
    identificador = uuid4().hex
    temporal = destino / f"{identificador}.tmp"
    trabajo = destino / f"{identificador}.json"
    datos = {"centavos": centavos, "hojas": hojas, "modo": modo}
    temporal.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    temporal.replace(trabajo)
