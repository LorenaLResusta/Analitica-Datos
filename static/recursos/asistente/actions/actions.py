"""Acciones personalizadas del asistente: conectan con el back end de BiciTuria."""
import json
import logging
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from rasa_sdk import Action, FormValidationAction, Tracker
from rasa_sdk.events import SlotSet
from rasa_sdk.executor import CollectingDispatcher

BACKEND = os.environ.get("BACKEND_URL", "http://backend:8300")
registro = logging.getLogger(__name__)


def backend(metodo: str, ruta: str, json_cuerpo: dict | None = None) -> dict[str, Any] | None:
    """Llama al back end (solo biblioteca estándar: la imagen rasa-sdk no trae requests).

    Devuelve None si no responde o contesta con error, para dar un mensaje amable.
    """
    datos = None if json_cuerpo is None else json.dumps(json_cuerpo).encode()
    peticion = urllib.request.Request(f"{BACKEND}{urllib.parse.quote(ruta)}", data=datos, method=metodo,
                                      headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(peticion, timeout=5) as r:
            return json.load(r)
    except (urllib.error.URLError, TimeoutError, ValueError) as err:
        registro.warning("back end no disponible en %s %s: %s", metodo, ruta, err)
        return None


class ValidarConsulta(FormValidationAction):
    def name(self) -> str:
        return "validate_consulta_form"

    def validate_estacion(self, valor, dispatcher, tracker, domain):
        if backend("GET", f"/estaciones/{valor}") is None:
            dispatcher.utter_message(text=f"No encuentro la estación «{valor}». Prueba con otro nombre.")
            return {"estacion": None}
        return {"estacion": valor}


class ValidarIncidencia(ValidarConsulta):
    def name(self) -> str:
        return "validate_incidencia_form"

    def validate_abono(self, valor, dispatcher, tracker, domain):
        datos = backend("GET", f"/abonos/{valor}")
        if not datos:
            dispatcher.utter_message(text="Ese abono no existe o no está activo. Revísalo, por favor.")
            return {"abono": None, "identificado": False}
        dispatcher.utter_message(text=f"Gracias, {datos['nombre']}.")
        return {"abono": valor, "identificado": True}


class ConsultarBicis(Action):
    def name(self) -> str:
        return "action_consultar_bicis"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain):
        estacion = tracker.get_slot("estacion")
        datos = backend("GET", f"/estaciones/{estacion}")
        if datos is None:
            dispatcher.utter_message(text="Ahora mismo no puedo consultar las estaciones. Inténtalo en unos minutos.")
        else:
            dispatcher.utter_message(
                text=f"En {datos['nombre']} hay {datos['bicis']} bicis y {datos['libres']} anclajes libres.")
        return [SlotSet("estacion", None)]


class CrearIncidencia(Action):
    def name(self) -> str:
        return "action_crear_incidencia"

    def run(self, dispatcher, tracker, domain):
        cuerpo = {"abono": tracker.get_slot("abono"), "estacion": tracker.get_slot("estacion"),
                  "tipo": tracker.get_slot("tipo_averia"), "conversacion": tracker.sender_id}
        datos = backend("POST", "/incidencias", json_cuerpo=cuerpo)
        if datos is None:
            dispatcher.utter_message(text="No he podido registrar la incidencia. Te paso con una persona.")
            return [SlotSet("estacion", None), SlotSet("tipo_averia", None)] + derivar(dispatcher, tracker, "fallo del back end")
        dispatcher.utter_message(text=f"Incidencia {datos['id']} registrada. El taller la revisará hoy.")
        return [SlotSet("estacion", None), SlotSet("tipo_averia", None)]


def derivar(dispatcher, tracker, motivo: str) -> list:
    historial = [{"quien": e["event"], "texto": e.get("text")} for e in tracker.events
                 if e["event"] in ("user", "bot") and e.get("text")]
    datos = backend("POST", "/derivaciones", json_cuerpo={"conversacion": tracker.sender_id, "motivo": motivo,
                                                   "abono": tracker.get_slot("abono"), "historial": historial})
    if datos is None:
        dispatcher.utter_message(text="Ahora no hay nadie disponible. Llama al 900 000 000 de 8 a 20 h.")
    else:
        dispatcher.utter_message(text=f"Te paso con una persona del equipo de atención (aviso {datos['id']}). "
                                      "Te escribirá por aquí en unos minutos.")
    # derivada: queda en el almacén de conversaciones y permite medir la tasa de derivación
    return [SlotSet("derivada", motivo)]


class DerivarPersona(Action):
    def name(self) -> str:
        return "action_derivar_persona"

    def run(self, dispatcher, tracker, domain):
        return derivar(dispatcher, tracker, "la persona lo ha pedido")


class NoEntiendo(Action):
    """Tras dos mensajes seguidos sin entender, deriva a una persona."""

    def name(self) -> str:
        return "action_no_entiendo"

    def run(self, dispatcher, tracker, domain):
        fallos = 0          # mensajes seguidos sin entender, contando desde el último
        for evento in reversed(tracker.events):
            if evento["event"] != "user":
                continue
            if evento.get("parse_data", {}).get("intent", {}).get("name") != "nlu_fallback":
                break
            fallos += 1
        if fallos >= 2:
            return derivar(dispatcher, tracker, "el asistente no entiende")
        dispatcher.utter_message(response="utter_no_entiendo")
        return []
