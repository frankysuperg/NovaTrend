"""Asesoría creativa; los resultados técnicos nunca se publican como respaldo."""

from functools import partial
import json
import logging
import re

from anyio import to_thread

from glazedco.gemini import GeminiClient
from .config import ALLOWED_TABLES
from .questions import NOT_UNDERSTOOD
from .store_context import store_diagnosis


def plain_text(text: str) -> str:
    text = re.sub(r"(?im)^.*(?:tablas sin limpiar|pueden diferir|cleaning_report|datos sintéticos|históricos y sintéticos|basado en datos de demostración|^aviso:|^nota:).*(?:\n|$)", "", text)
    text = re.sub(r"(?m)^[ \t]*[-*][ \t]+", "", text)
    for token in ("**", "*", "__", "#", "`"):
        text = text.replace(token, "")
    return text.strip()


def friendly_fallback(result: dict | None = None) -> str:
    diagnosis = store_diagnosis(result)
    return plain_text((diagnosis + "\n\n" if diagnosis else "") + (
        "Para impulsar las ventas de tu cafetería, empezaría con estas ideas generales "
        "y comprobaría su resultado antes de ampliarlas:\n\n"
        "1. **Combo con intención:** elige una bebida y un alimento de tu catálogo que se complementen; "
        "preséntalos juntos y revisa los costos antes de fijar el precio.\n"
        "2. **Un producto protagonista:** destaca un producto disponible en el mostrador y prepara "
        "una recomendación breve para que el equipo lo ofrezca.\n"
        "3. **Dale vida a las horas tranquilas:** identifica una franja con poca actividad y prueba "
        "una degustación pequeña, ajustada al inventario y al personal.\n"
        "4. **Invita a pasar:** publica una historia mostrando la preparación y la ubicación de la "
        "cafetería; acompáñala con una invitación concreta a visitar la tienda.\n\n"
        "¿Qué sucursal te gustaría trabajar primero?"
    ))


async def advise(question: str, *, gemini: GeminiClient, result: dict | None = None,
                 schema: dict | None = None) -> str:
    context = {"columnas": result["columns"], "filas": result["rows"]} if result else None
    contents = json.dumps({"pregunta_original": question, "contexto_interno": context,
                           "diagnostico_calculado": store_diagnosis(result)},
                          ensure_ascii=False, allow_nan=False)
    try:
        response = await to_thread.run_sync(partial(
            gemini.generate, contents, profile="creative", prompt_name="advisor"))
        response = response.strip()
        if response in {"ENTENDER_NO", NOT_UNDERSTOOD}:
            return NOT_UNDERSTOOD
        response = plain_text(response)
        technical = set(ALLOWED_TABLES) | set(schema or {})
        technical.update(name for name in (result or {}).get("columns", []) if "_" in name)
        if (not response or any(symbol in response for symbol in ("{", "}"))
                or re.search(r"\b(JSON|SQL|columnas|filas|columns|rows|SELECT)\b", response, re.I)
                or any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", response, re.I)
                       for name in technical)):
            logging.getLogger("uvicorn.error").info("Asistente respuesta: motivo=contenido_tecnico_o_vacio")
            return friendly_fallback(result)
        diagnosis = store_diagnosis(result)
        if diagnosis:
            # El diagnóstico calculado nunca depende de que el modelo cite las cifras.
            response = diagnosis + "\n\n" + response
            name = dict(zip(result["columns"], result["rows"][0]))["store_name"]
            response = re.sub(r"\bS\d{2,}\b", str(name), response)
        logging.getLogger("uvicorn.error").info("Asistente respuesta: motivo=ok contexto=%s", bool(result and result.get("rows")))
        return plain_text(response)
    except Exception as exc:
        logging.getLogger("uvicorn.error").info("Asistente respuesta: motivo=gemini_o_contexto tipo=%s", type(exc).__name__)
        return friendly_fallback(result)
