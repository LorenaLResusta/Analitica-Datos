---
title: "UD06 · Teoría"
weight: 1
bookToc: true
---

# UD06 · Asistentes virtuales

## Resumen del tema

BiciTuria quiere atender a las personas usuarias a cualquier hora sin que nadie del equipo tenga que estar delante: cuántas bicis hay en una estación, abrir una incidencia o hablar con una persona. En esta unidad construyes un **asistente virtual basado en reglas**. Primero diseñas el flujo de conversación y enumeras las reglas. Después configuras el motor de intenciones, conectas las respuestas con el sistema de BiciTuria (el *back end*) y lo despliegas en una página web con preproducción, identificación, monitorización y derivación a una persona. Por último documentas las pruebas.

{{< ra "RA6:a,b,c,d,e" >}}

> [!TIP]
> **Desde cero.** Un asistente basado en reglas hace dos cosas con cada mensaje. Primero **entiende** qué quiere la persona: la intención («consultar bicis») y los datos que da («Ruzafa»). Después **decide** qué hacer siguiendo reglas escritas por ti: «si quiere consultar bicis y no ha dicho la estación, pregúntasela; cuando la tengas, consulta el sistema y responde». Solo el primer paso usa aprendizaje automático. Lo que el asistente hace y dice lo controlas tú.

### Objetivos de aprendizaje

- Enumerar las reglas que hay que configurar a partir del flujo de conversación y de los objetivos.
- Configurar el motor de intenciones con sus ejemplos, entidades y variables.
- Configurar respuestas conectadas con el back end de BiciTuria.
- Desplegar el asistente en un canal web con pruebas, preproducción, identificación, monitorización y derivación a una persona.
- Documentar los pasos y los resultados de las pruebas.

---

## 1. Asistentes conversacionales

Un asistente conversacional (*chatbot*) atiende a personas por texto o por voz en una web, una aplicación de mensajería o el teléfono. Hay dos grandes familias:

| | Basado en reglas | Generativo (modelo de lenguaje grande) |
|---|---|---|
| Cómo responde | Elige entre respuestas y acciones que tú has escrito | Redacta cada respuesta |
| Lo que aprende | Solo a reconocer intenciones y datos | Casi todo |
| Ventajas | Previsible, auditable, barato, funciona sin conexión | Natural, entiende casi cualquier pregunta |
| Riesgos | Se queda corto ante lo imprevisto | Puede inventar información; hay que acotarlo y vigilarlo |
| Uso típico | Trámites con pasos claros: consultas, altas, incidencias | Preguntas abiertas sobre documentación |

Para un servicio público con trámites concretos, como BiciTuria, el asistente basado en reglas es la opción segura: nunca promete lo que la empresa no ofrece. La empresa responde de lo que diga su asistente (lo verás en el caso real de esta unidad).

Las grandes plataformas ofrecen su herramienta conversacional: **Amazon Lex**, **Google Dialogflow CX** y **Microsoft Copilot Studio**. En el aula usamos **Rasa Open Source**, una herramienta libre que funciona en tu propia plataforma y usa los mismos conceptos: intenciones, entidades, ranuras, formularios, reglas, acciones y canales.

> [!NOTE]
> La versión libre de Rasa está en **modo mantenimiento**: la empresa centra el desarrollo en su producto comercial. La última versión libre (3.6) solo funciona con Python 3.8 a 3.10, por eso la ejecutamos con las **imágenes Docker oficiales** (`rasa/rasa:3.6.21-full` y `rasa/rasa-sdk:3.6.2`), que fijan todas las dependencias. Lo que aprendas se traslada a Lex, Dialogflow o Copilot Studio: cambian los nombres de los menús, no las ideas.

| Concepto | Rasa | Amazon Lex | Dialogflow CX |
|---|---|---|---|
| Lo que quiere la persona | Intención (*intent*) | Intent | Intent |
| Dato del mensaje | Entidad | Slot type | Entity type |
| Variable de la conversación | Ranura (*slot*) | Slot | Parameter |
| Pedir datos hasta tenerlos | Formulario (*form*) | Slot elicitation | Form de una página |
| Lógica propia y back end | Acción personalizada | Lambda | Webhook |

{{< practicas "6.1" >}}

## 2. Diseñar el flujo de conversación

Antes de configurar nada se dibuja el **flujo de conversación**: qué puede pedir la persona, qué datos hacen falta para atenderla y qué se le responde en cada caso. Se parte de los **objetivos** del plan de trabajo:

1. Decir cuántas bicis y anclajes libres hay en una estación.
2. Abrir una incidencia de una bici o un anclaje, **identificando** a la persona por su número de abono.
3. Pasar la conversación a una persona del equipo cuando la persona usuaria lo pida o cuando el asistente no entienda.
4. Responder con amabilidad a saludos, despedidas, agradecimientos y preguntas que no son del servicio.

```mermaid
flowchart TD
    M([Mensaje]) --> I{¿Intención?}
    I -->|consultar_bicis| E{¿Estación?}
    E -->|no| PE[Preguntar estación] --> E
    E -->|sí| C[Consultar back end] --> R[Responder bicis y anclajes]
    I -->|abrir_incidencia| A{¿Abono válido?}
    A -->|no| PA[Pedir abono] --> A
    A -->|sí| E2[Pedir estación y avería] --> N[Crear incidencia] --> R2[Dar número de incidencia]
    I -->|hablar_persona| D[Derivar a persona]
    I -->|no se entiende| F{¿Dos seguidas?}
    F -->|no| NE[Pedir que lo reformule]
    F -->|sí| D
```

Del flujo se **enumeran las reglas** que hay que configurar, con sus **parámetros**: los datos que necesita cada objetivo y la acción que lo atiende.

| Regla | Cuando | Parámetros | Hace |
|---|---|---|---|
| Saludo, despedida, agradecimiento | La intención es `saludar`, `despedir`, `agradecer` | — | Responde con un texto fijo |
| Empezar la consulta | `consultar_bicis` | `estacion` | Activa el formulario de consulta |
| Terminar la consulta | El formulario tiene la estación | `estacion` | Consulta el back end, responde y pregunta si quiere algo más |
| Empezar una incidencia | `abrir_incidencia` | `abono`, `estacion`, `tipo_averia` | Activa el formulario de incidencia |
| Terminar una incidencia | El formulario está completo | los tres | Crea la incidencia y da su número |
| Pedir una persona | `hablar_persona` | — | Deriva con el historial |
| No entiendo | `nlu_fallback` | mensajes seguidos sin entender | Pide reformular; a la segunda, deriva |
| Fuera de ámbito | `fuera_de_ambito` | — | Explica qué sabe hacer |
| Algo más, sí / no | Tras «¿Te ayudo en algo más?» | — | Ofrece las opciones o se despide |

Esta tabla es la **especificación** del asistente: cada fila será una regla en `data/rules.yml` y cada parámetro, una ranura en `domain.yml`.

> [!TIP]
> **Ensaya la conversación con otra persona.** Una hace de asistente y otra de cliente, sin ordenador. En cinco minutos salen las preguntas que no habías previsto.

{{< practicas "6.2" >}}

## 3. Intenciones, entidades y ranuras

Rasa guarda el asistente en ficheros YAML. Descarga la carpeta completa, [asistente.zip](/recursos/asistente.zip), y descomprímela en `servicios/asistente/` de tu proyecto. Cada fichero puede leerse también por separado en las prácticas.

| Fichero | Contiene |
|---|---|
| `data/nlu.yml` | Ejemplos de cada **intención**, expresiones regulares, tablas de búsqueda y sinónimos |
| `domain.yml` | Lo que el asistente conoce: intenciones, entidades, **ranuras**, formularios, respuestas y acciones |
| `data/rules.yml` | Las **reglas** del flujo |
| `config.yml` | El motor de intenciones (*pipeline*) y la política del diálogo |
| `actions/actions.py` | Las acciones personalizadas que hablan con el back end |
| `endpoints.yml`, `credentials.yml` | Dónde está el servidor de acciones, dónde se guardan las conversaciones y qué canales se abren |
| `tests/test_stories.yml` | Conversaciones de prueba |

Una **{{< g "intencion" "intención" >}}** es lo que la persona quiere conseguir. Se define con ejemplos variados, escritos como los escribiría una persona real, con faltas y sin tildes incluidas:

```yaml
- intent: consultar_bicis
  examples: |
    - ¿cuántas bicis hay en [Ruzafa](estacion)?
    - ¿hay bicis en [Colón](estacion)?
    - quiero saber si quedan bicis en [Benimaclet](estacion)
    - ¿hay sitio para dejar la bici en [Malvarrosa](estacion)?
```

Una **{{< g "entidad" "entidad" >}}** es un dato concreto dentro del mensaje. BiciTuria tiene tres: `estacion`, `abono` y `tipo_averia`. Como son datos con forma conocida, se extraen sin aprendizaje, lo que es más fiable:

```yaml
- regex: abono                 # BT y seis cifras
  examples: |
    - \bBT\d{6}\b
- lookup: estacion             # tabla de búsqueda con los nombres de las estaciones
  examples: |
    - Ruzafa
    - Benimaclet
- synonym: sillin              # «sillín» se guarda como «sillin», el valor de la ranura
  examples: |
    - sillín
```

Una **{{< g "ranura" "ranura" >}}** (*slot*) es una variable de la conversación: guarda lo que ya se sabe. Cada ranura dice de dónde toma su valor (`from_entity`, o `custom` si la rellena una acción) y si influye en el diálogo. Un **formulario** agrupa las ranuras que hacen falta para un objetivo y las pide una a una con las respuestas `utter_ask_<ranura>`:

```yaml
forms:
  incidencia_form:
    required_slots: [abono, estacion, tipo_averia]
```

Las ranuras `identificado` (si el abono es válido) y `derivada` (si se pasó a una persona, y por qué) las rellenan las acciones: son las **variables** que sirven para identificar y para monitorizar.

{{< ilustra id="ud06-ranuras" alt="La frase hay bicis en el Puerto a las ocho se divide: la intención es consultar bicis; las ranuras son la estación, Puerto, y la hora, 8:00." pie="Intención: qué quiere. Ranuras: los datos que hacen falta." >}}

{{< practicas "6.3" >}}

## 4. El motor de intenciones

El **motor de intenciones** convierte cada mensaje en una intención con su confianza y en una lista de entidades. En Rasa es una cadena de componentes en `config.yml`:

| Componente | Función |
|---|---|
| `WhitespaceTokenizer` | Parte el texto en palabras |
| `RegexFeaturizer`, `RegexEntityExtractor` | Aplica las expresiones regulares y las tablas de búsqueda |
| `CountVectorsFeaturizer` (palabras y trozos de 2 a 4 letras) | Representa el mensaje con números; los trozos de letras toleran faltas («vici», «incidensia») |
| `DIETClassifier` | Red neuronal que aprende a reconocer la intención a partir de los ejemplos |
| `EntitySynonymMapper` | Sustituye los sinónimos por su valor normalizado |
| `FallbackClassifier` | Si la confianza no llega al **umbral**, la intención pasa a ser `nlu_fallback` |

La **política** del diálogo es solo `RulePolicy`: el asistente hace únicamente lo que dicen las reglas, sin aprender caminos nuevos de las conversaciones. Es lo que pide un asistente basado en reglas.

```bash
docker compose run --rm entrenar            # rasa train: unos 40 s en CPU → models/bicituria.tar.gz
curl -s localhost:5005/model/parse -d '{"text": "cuántas bicis hay en Benimaclet"}'
# {"intent": {"name": "consultar_bicis", "confidence": 0.998}, "entities": [{"entity": "estacion", "value": "Benimaclet", ...}]}
```

El **umbral** decide entre contestar algo equivocado y decir «no te he entendido». En las pruebas del aula, con un umbral de 0,6, «asdfgh qwerty» se reconocía como `saludar` con 0,70 y «qué tiempo hace» también como `saludar` con 0,99. Hubo dos arreglos: subir el umbral a 0,75 y crear la intención `fuera_de_ambito` con ejemplos de cosas que el asistente **no** hace. Una intención de «lo que no es nuestro» suele funcionar mejor que fiarlo todo al umbral.

> [!WARNING]
> Al entrenar, Rasa avisa de que `informar`, las respuestas `utter_ask_…` y `utter_no_entiendo` «no se usan en ninguna regla». Es normal: las usan los formularios y la acción `action_no_entiendo`. Lee los avisos de todas formas, porque cualquier otra intención sin regla sí sería un hueco del flujo.

{{< practicas "6.4" >}}

## 5. Respuestas conectadas al back end

Las respuestas fijas (`utter_…`) están en `domain.yml`, y pueden llevar **botones** para no tener que escribir:

```yaml
utter_ask_tipo_averia:
  - text: "¿Qué le pasa a la bici o al anclaje?"
    buttons:
      - {title: "Frenos", payload: '/informar{"tipo_averia": "frenos"}'}
```

Lo que depende de datos reales lo generan las **acciones personalizadas**, que se ejecutan en un servidor aparte (`rasa-sdk`) y llaman a la API del back end de BiciTuria:

| Acción | Llama a | Responde |
|---|---|---|
| `validate_consulta_form` | `GET /estaciones/{nombre}` | Rechaza estaciones que no existen |
| `validate_incidencia_form` | `GET /abonos/{abono}` | Identifica a la persona o rechaza el abono |
| `action_consultar_bicis` | `GET /estaciones/{nombre}` | «En Ruzafa hay 3 bicis y 19 anclajes libres.» |
| `action_crear_incidencia` | `POST /incidencias` | El número de incidencia |
| `action_derivar_persona` | `POST /derivaciones` | El número de aviso |

```python
def backend(metodo: str, ruta: str, json_cuerpo: dict | None = None) -> dict | None:
    """Llama al back end; devuelve None si no responde, para dar un mensaje amable."""
    ...

class ValidarIncidencia(ValidarConsulta):
    def validate_abono(self, valor, dispatcher, tracker, domain):
        datos = backend("GET", f"/abonos/{valor}")
        if not datos:
            dispatcher.utter_message(text="Ese abono no existe o no está activo. Revísalo, por favor.")
            return {"abono": None, "identificado": False}
        dispatcher.utter_message(text=f"Gracias, {datos['nombre']}.")
        return {"abono": valor, "identificado": True}
```

Tres reglas de oficio:

- **Interfaz acordada.** La acción solo conoce la API del back end, documentada (FastAPI la publica en `/docs`). Si el sistema cambia por dentro, el asistente no se entera.
- **Fallos previstos.** Si el back end no responde, el asistente lo dice con amabilidad y, en las incidencias, deriva a una persona. Nunca muestra un error técnico.
- **Sin dependencias de más.** La imagen `rasa-sdk` no trae `requests`, así que las acciones usan `urllib` de la biblioteca estándar. Si añadieras librerías, tendrías que construir una imagen propia.

{{< practicas "6.5" >}}

## 6. Despliegue: canal, preproducción e identificación

El fichero `compose.yaml` levanta todo el sistema:

| Servicio | Puerto | Qué es |
|---|---|---|
| `rasa` | 5005 | El asistente de **producción**, con la API REST |
| `rasa-pre` | 5006 | El de **preproducción** (perfil `pre`), con su propio modelo |
| `acciones` | — | Servidor de acciones personalizadas |
| `backend` | 8300 | Back end simulado de BiciTuria |
| `web` | 8080 | Página con el chat (nginx) |

El **canal** es la vía por la que llegan los mensajes. `credentials.yml` activa el canal `rest`: la página web envía `{"sender": "...", "message": "..."}` a `/webhooks/rest/webhook` y pinta las respuestas y los botones. Rasa trae canales para Telegram, Slack, Facebook Messenger y otros: cada uno se activa en `credentials.yml` con las claves que da la red social, que van en variables de entorno y nunca en el repositorio.

**Preproducción.** Un modelo nuevo se prueba antes de que lo vea el público:

```bash
cp models/bicituria.tar.gz models/preproduccion.tar.gz   # candidato
docker compose --profile pre up -d                       # Rasa de preproducción en :5006
# La web en http://servidor:8080/?entorno=pre habla con preproducción
```

Cada entorno guarda sus conversaciones en una base de datos distinta (`conversaciones/produccion.db` y `conversaciones/preproduccion.db`): las pruebas no ensucian los datos reales. Cuando el candidato pasa las pruebas, se copia como `bicituria.tar.gz` y se reinicia `rasa`.

> [!NOTE]
> En `endpoints.yml` la ruta lleva la variable `${ENTORNO}` **sin comillas**. Con comillas, Rasa no la sustituye y crea un fichero que se llama literalmente `${ENTORNO}.db` (nos pasó al probarlo).

**Identificación.** La página guarda un identificador anónimo por navegador (`sender`), para que Rasa reconozca la conversación. Para los trámites con datos personales, como una incidencia, el asistente pide además el **número de abono** y lo comprueba en el back end. En un servicio real se usaría el inicio de sesión de la web, que pasaría al asistente un token firmado en lugar de un número que cualquiera puede escribir.

{{< practicas "6.6" >}}

## 7. Monitorización y derivación a una persona

Cada mensaje, intención, acción y ranura se guarda en el **almacén de conversaciones** (*tracker store*), aquí SQLite. Con él se **monitoriza** el asistente. El script `monitorizar.py` lee la base de datos en modo solo lectura y calcula:

- Conversaciones y mensajes.
- Confianza media del motor de intenciones.
- Cómo terminó cada conversación (consulta, incidencia, derivada, sin cierre).
- **Tasa de derivación** a persona.
- Mensajes dudosos (por debajo del umbral), que son la lista de ejemplos que hay que añadir.

{{< ilustra id="ud06-derivar" alt="El asistente contesta si está seguro. Si duda, pregunta otra vez. Si falla dos veces o la persona lo pide, pasa la conversación a alguien del equipo, con lo que ya se ha hablado." pie="Pasar a una persona a tiempo es parte de un buen asistente." >}}

```bash
python monitorizar.py conversaciones/produccion.db      # → informes/monitorizacion.md
```

La **{{< g "derivacion" "derivación" >}}** pasa la conversación a una persona del equipo. Ocurre cuando la persona usuaria lo pide, cuando el asistente no entiende dos mensajes seguidos o cuando el back end falla en un trámite. La acción envía al back end el motivo, el abono si lo hay y el **historial**, para que la persona que atiende no tenga que volver a preguntar nada, y guarda el motivo en la ranura `derivada`.

{{< animacion titulo="Un mensaje dentro del asistente" alto="300" >}}
nodos:
  - {id: u, x: 70, y: 70, t: "Persona", sub: "chat web", forma: caja, w: 110, h: 54, c: 3}
  - {id: n, x: 250, y: 70, t: "Motor de intenciones", sub: "intención + entidades", forma: caja, w: 180, h: 54, c: 1}
  - {id: r, x: 460, y: 70, t: "Reglas", sub: "RulePolicy", forma: caja, w: 140, h: 54, c: 1}
  - {id: a, x: 460, y: 180, t: "Acción", sub: "rasa-sdk", forma: caja, w: 140, h: 54, c: 2}
  - {id: b, x: 250, y: 180, t: "Back end", sub: "API de BiciTuria", forma: cilindro, w: 120, h: 60, c: 3}
  - {id: h, x: 70, y: 180, t: "Equipo", sub: "derivaciones", forma: caja, w: 120, h: 54, c: 2}
  - {id: m, x: 280, y: 270, t: "", forma: texto, w: 520, h: 20}
flechas:
  - {id: f1, de: u, a: n}
  - {id: f2, de: n, a: r}
  - {id: f3, de: r, a: a}
  - {id: f4, de: a, a: b}
  - {id: f5, de: b, a: h}
pasos:
  - texto: "La persona escribe «se me ha roto la bici» en el chat de la web."
    mostrar: [u, m]
    cambiar: {m: "Canal web → API REST de Rasa"}
  - texto: "El **motor de intenciones** reconoce `abrir_incidencia` con confianza 1,00. Por debajo de 0,75 sería `nlu_fallback`."
    mostrar: [n, f1]
    resaltar: [n]
    cambiar: {m: "Intención y entidades"}
  - texto: "Una **regla** activa el formulario de incidencia, que pide el abono, la estación y la avería."
    mostrar: [r, f2]
    resaltar: [r]
    cambiar: {m: "La regla decide el siguiente paso"}
  - texto: "Las **acciones** validan el abono y crean la incidencia llamando al **back end**."
    mostrar: [a, b, f3, f4]
    resaltar: [a, b]
    cambiar: {m: "Respuesta con datos reales: INC-0001"}
  - texto: "Si pide una persona o no se le entiende dos veces, la conversación se **deriva** al equipo con todo el historial."
    mostrar: [h, f5]
    resaltar: [h]
    cambiar: {m: "Derivación con historial"}
{{< /animacion >}}

{{< practicas "6.7" >}}

## 8. Pruebas y documentación

Un asistente se prueba en tres niveles:

| Prueba | Cómo | Qué mide |
|---|---|---|
| **Coherencia de los datos** | `rasa data validate` | Intenciones sin ejemplos, respuestas que faltan, reglas que se contradicen |
| **Conversaciones** | `rasa test --stories tests/` | Que cada conversación de prueba siga el camino previsto, acción por acción |
| **Motor de intenciones** | `rasa test nlu --cross-validation --folds 3` | Exactitud y F1 por intención con ejemplos que el modelo no ha visto |
| **Extremo a extremo** | Script que conversa por la API REST, o la web de preproducción | Que todo el sistema responda, back end incluido |

En el aula, las 4 conversaciones de prueba pasaron enteras (12 de 12 acciones correctas) y `rasa data validate` no encontró conflictos entre reglas. La validación cruzada del motor, en cambio, dio solo 0,55 de exactitud: con 5 a 11 ejemplos por intención, al apartar un tercio para probar quedan muy pocos para aprender. Las intenciones que más fallaron fueron `informar` y `afirmar`, cuyos ejemplos son palabras sueltas («Ruzafa», «vale»). Los resultados dicen dónde **añadir ejemplos**, sobre todo los mensajes reales que recoge la monitorización.

La **documentación** recoge, por el medio que acuerde el equipo (un Markdown en el repositorio, una wiki):

1. Objetivos, flujo y tabla de reglas.
2. Configuración: intenciones con su número de ejemplos, entidades, ranuras, umbral y versión del modelo.
3. API del back end que usan las acciones.
4. Despliegue: entornos, puertos, cómo se pasa de preproducción a producción.
5. **Pruebas**: plan, resultados (tablas y matrices de `results/`), errores encontrados y cambios hechos.
6. Monitorización: indicadores, frecuencia de revisión y quién atiende las derivaciones.

{{< practicas "6.8" >}}

## Autoevaluación

{{< quiz >}}
- q: "¿Qué parte de un asistente basado en reglas usa aprendizaje automático?"
  options: ["Todas", "Solo el reconocimiento de la intención (y de algunas entidades)", "Solo las respuestas", "Ninguna"]
  answer: 1
  explain: "Lo que el asistente hace y dice lo deciden las reglas que escribes."
- q: "En el asistente, ¿qué es una ranura?"
  options: ["Un canal", "Una variable de la conversación que guarda lo que ya se sabe, como la estación o el abono", "Un ejemplo de intención", "Un puerto del servidor"]
  answer: 1
  explain: "Los formularios piden las ranuras que faltan."
- q: "Un mensaje sin sentido se reconoce como «saludar» con confianza 0,70. ¿Qué haces?"
  options: ["Nada", "Subir el umbral del FallbackClassifier y añadir una intención para lo que no es del servicio", "Borrar la intención saludar", "Quitar el umbral"]
  answer: 1
  explain: "Así el asistente dice que no ha entendido en lugar de responder cualquier cosa."
- q: "¿Para qué sirven las acciones personalizadas?"
  options: ["Para cambiar el color de la web", "Para generar respuestas con datos del back end y validar lo que escribe la persona", "Para entrenar más rápido", "Para traducir"]
  answer: 1
  explain: "Conectan el asistente con los sistemas operacionales."
- q: "¿Por qué hay un Rasa de preproducción con su propia base de conversaciones?"
  options: ["Por si se cae producción", "Para probar un modelo nuevo antes de publicarlo sin mezclar las pruebas con las conversaciones reales", "Para tener el doble de capacidad", "Lo exige Docker"]
  answer: 1
  explain: "El modelo pasa a producción cuando supera las pruebas."
- q: "¿Qué envía la derivación al equipo de atención, además del motivo?"
  options: ["Nada más", "El historial de la conversación y el abono si lo hay, para no volver a preguntar", "La contraseña de la persona", "El modelo"]
  answer: 1
  explain: "La persona que atiende continúa donde lo dejó el asistente."
{{< /quiz >}}

> [!TIP]
> **Ponte a prueba.** ¿Has terminado la unidad? Intenta ganar la medalla en el [juego](/ud06-asistentes/ud06-juego/): quiz, parejas y caza de errores.
