"""Filtro de entrada previo a cualquier conexión de datos."""

from functools import partial
import re
import logging
import unicodedata
from anyio import to_thread

NOT_UNDERSTOOD = "No entiendo tu pregunta, ¿me podrías decir de nuevo?"


def invalid_question(question: str) -> bool:
    text = "".join(c for c in unicodedata.normalize("NFKD", question.lower()) if not unicodedata.combining(c))
    words = re.findall(r"[a-z]+", text)
    return (len("".join(words)) < 4 or not words
            or bool(re.search(r"\b(idiota|imbecil|pendejo|pendeja|estupido|estupida|mierda|puto|puta|cabron)\b", text))
            or (len(words) == 1 and bool(re.search(r"[bcdfghjklmnpqrstvwxyz]{4,}", words[0]))))


async def understands(question: str, gemini) -> bool:
    if invalid_question(question):
        return False
    try:
        response = await to_thread.run_sync(partial(gemini.generate, question,
                                                   profile="analysis", prompt_name="intent"))
        understood = response.strip() == "ENTENDER_SI"
        logging.getLogger("uvicorn.error").info("Asistente entrada: motivo=%s", "negocio" if understood else "no_entendible_o_ajena")
        return understood
    except Exception as exc:
        logging.getLogger("uvicorn.error").info("Asistente entrada: motivo=clasificacion_fallida tipo=%s", type(exc).__name__)
        # Una caída del proveedor no convierte una pregunta comercial en ininteligible.
        return len(question.split()) >= 2 and bool(re.search(
            r"\b(ventas?|sucursal(?:es)?|cafeter[ií]a|promoci[oó]n|inventario|costos?|productos?|clientes?|margen|negocio)\b",
            question, re.I))
