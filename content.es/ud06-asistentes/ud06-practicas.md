---
title: "UD06 · Prácticas"
weight: 2
bookToc: true
---

# UD06 · Prácticas

{{< ra "RA6:a,b,c,d,e" >}}

| Práctica | Tipo | Nivel | Horas | CE principales |
|---|---|---|--:|---|
| [6.1 Diseñar el flujo y enumerar las reglas](#práctica-61--diseñar-el-flujo-y-enumerar-las-reglas) | Guiada | ●○○ | 1 | RA6: a |
| [6.2 Configurar el motor de intenciones](#práctica-62--configurar-el-motor-de-intenciones) | Guiada | ●●○ | 1,5 | RA6: b |
| [6.3 Respuestas conectadas al back end](#práctica-63--respuestas-conectadas-al-back-end) | Guiada | ●●○ | 1,5 | RA6: c |
| [6.4 Canal web, preproducción e identificación](#práctica-64--canal-web-preproducción-e-identificación) | Guiada | ●●○ | 1,5 | RA6: d |
| [6.5 Monitorización, derivación y pruebas](#práctica-65--monitorización-derivación-y-pruebas) | Guiada | ●●○ | 1,5 | RA6: d, e |
| [Tarea del proyecto · El asistente de BiciTuria](#tarea-del-proyecto--el-asistente-de-bicituria) | Proyecto | ●●● | 1 | RA6: a, b, c, d, e |
| **Total** | | | **8 h** | |

---

## Práctica 6.1 · Diseñar el flujo y enumerar las reglas

{{< practica num="6.1" tipo="Guiada" duracion="1 h" nivel="1" ra="RA6: a" teo="6.1 6.2" entorno="Editor de texto · Mermaid" entrega="servicios/asistente/diseno.md" >}}

{{< teoria "6.1" >}}

#### Objetivo

Enumerar las reglas que hay que configurar a partir del flujo de conversación y de los parámetros que exigen los objetivos.

#### Desarrollo

{{% steps %}}

1. **Objetivos.** Copia los cuatro objetivos del asistente de la teoría y añade uno tuyo que tenga sentido para BiciTuria, por ejemplo «consultar el saldo del abono» o «avisar de que una estación está llena». Para cada objetivo, escribe qué datos necesita (los **parámetros**) y de dónde salen.
2. **Conversaciones reales.** Escribe diez conversaciones de ejemplo como las tendría una persona real: con prisa, con faltas, dando los datos en otro orden o todos de golpe («se me ha roto la bici en Ruzafa, abono BT123456»). Pide a dos compañeros que escriban cinco más cada uno sin ver las tuyas.
3. **Flujo.** Dibuja el flujo completo en Mermaid, incluido tu objetivo nuevo, con los caminos de error: dato que no existe, back end caído, mensaje que no se entiende.
4. **Reglas.** Completa la tabla de reglas (regla, cuándo, parámetros, qué hace) para todos los objetivos. Marca qué reglas activan un formulario y qué ranuras rellena cada uno.
5. **Repaso.** Recorre las conversaciones del paso 2 con la tabla: ¿hay alguna que ninguna regla atienda? Añade la regla que falte o anótala como «fuera de ámbito».

{{% /steps %}}

#### Lista de comprobación

- [ ] Objetivos con sus parámetros, incluido uno propio.
- [ ] Quince conversaciones de ejemplo de tres personas.
- [ ] Flujo en Mermaid con los caminos de error.
- [ ] Tabla de reglas revisada con las conversaciones.

---

## Práctica 6.2 · Configurar el motor de intenciones

{{< practica num="6.2" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: b" teo="6.3 6.4" entorno="Rasa 3.6 en Docker" entrega="servicios/asistente/ (data/nlu.yml, domain.yml, config.yml) + informes/motor-intenciones.md" >}}

{{< teoria "6.2" >}}

#### Objetivo

Configurar el motor de intenciones alimentando las reglas enumeradas y configurando las variables especificadas.

#### Desarrollo

{{% steps %}}

1. **Ficheros.** Descarga [asistente.zip](/recursos/asistente.zip) y descomprímelo en `servicios/asistente/`. Lee la configuración del motor y del dominio:
   {{< descarga "recursos/asistente/config.yml" >}}
   {{< descarga "recursos/asistente/domain.yml" >}}
   {{< descarga "recursos/asistente/data/nlu.yml" >}}
2. **Entrenar y consultar.** Entrena con `docker compose run --rm entrenar`, arranca con `docker compose up -d rasa` y prueba `/model/parse` con diez frases de tus conversaciones de la práctica 6.1. Anota la intención, la confianza y las entidades de cada una.
3. **Tu objetivo.** Añade la intención de tu objetivo nuevo con al menos doce ejemplos variados, la entidad y la ranura que necesite, su formulario si pide datos y sus reglas en `data/rules.yml`. Vuelve a entrenar.
4. **Umbral.** Prueba diez mensajes sin sentido o fuera del servicio con umbrales de 0,6, 0,75 y 0,9. ¿Con cuál se equivoca menos sin rechazar mensajes buenos? Añade a `fuera_de_ambito` los ejemplos que fallen.
5. **Faltas.** Prueba «kuantas vicis ay en rusafa». Quita el `CountVectorsFeaturizer` de trozos de letras, entrena y repite. Explica la diferencia en el informe y deja la configuración que funcione mejor.

{{% /steps %}}

#### Lista de comprobación

- [ ] Modelo entrenado y probado con frases reales.
- [ ] Intención, entidad, ranura y reglas del objetivo nuevo.
- [ ] Umbral elegido con pruebas.
- [ ] Efecto de los trozos de letras explicado.

---

## Práctica 6.3 · Respuestas conectadas al back end

{{< practica num="6.3" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: c" teo="6.5" entorno="Rasa SDK 3.6 · FastAPI" entrega="servicios/asistente/actions/ y backend/ + informes/api-asistente.md" >}}

{{< teoria "6.3" >}}

#### Objetivo

Configurar el generador de respuestas integrándolo con el back end de BiciTuria según la interfaz especificada.

#### Desarrollo

{{% steps %}}

1. **La interfaz.** Arranca el back end (`docker compose up -d backend`) y abre `http://servidor:8300/docs`. Documenta en `informes/api-asistente.md` cada operación: ruta, método, datos de entrada y respuesta, con un ejemplo con `curl`.
   {{< descarga "recursos/asistente/backend/app.py" >}}
2. **Acciones.** Lee las acciones y sigue con `docker compose logs -f acciones` qué ocurre al consultar una estación y al abrir una incidencia desde `/webhooks/rest/webhook`.
   {{< descarga "recursos/asistente/actions/actions.py" >}}
3. **Tu objetivo.** Añade al back end la operación que necesite tu objetivo nuevo (por ejemplo `GET /abonos/{abono}/saldo`) y la acción que la usa, con su validación. Regístrala en `domain.yml`.
4. **Botones.** Cambia la respuesta de tu objetivo para que ofrezca botones cuando haya pocas opciones.
5. **Fallos.** Para el back end con `docker compose stop backend` y prueba las tres acciones. Todas deben responder con un mensaje amable, y la incidencia, derivar. Comprueba en los registros que el error queda anotado.

{{% /steps %}}

#### Lista de comprobación

- [ ] API del back end documentada con ejemplos.
- [ ] Operación y acción nuevas con validación.
- [ ] Botones en las respuestas con pocas opciones.
- [ ] Comportamiento con el back end caído comprobado.

---

## Práctica 6.4 · Canal web, preproducción e identificación

{{< practica num="6.4" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: d" teo="6.6" entorno="Docker Compose · nginx · Rasa (canal REST)" entrega="servicios/asistente/compose.yaml y web/ + capturas" >}}

{{< teoria "6.4" >}}

#### Objetivo

Desplegar el asistente integrándolo con un canal web e incluyendo el cambio de entorno a preproducción y la identificación de la persona usuaria.

#### Desarrollo

{{% steps %}}

1. **Despliegue.** Lee la composición, levanta el sistema completo con `docker compose up -d` y conversa desde `http://servidor:8080`.
   {{< descarga "recursos/asistente/compose.yaml" >}}
   {{< descarga "recursos/asistente/endpoints.yml" >}}
2. **La página.** Lee `web/index.html`: cómo genera el identificador de la conversación, cómo envía los mensajes y cómo pinta los botones. Cambia los colores a los de BiciTuria y añade un mensaje de bienvenida que aparezca sin escribir nada.
   {{< descarga "recursos/asistente/web/index.html" >}}
3. **Preproducción.** Copia tu modelo con el objetivo nuevo como `models/preproduccion.tar.gz`, levanta el perfil `pre` y prueba desde `?entorno=pre`. Comprueba que producción sigue respondiendo con el modelo anterior y que cada entorno escribe en su propia base de datos.
4. **Paso a producción.** Escribe `promocionar.sh`, que copia el modelo de preproducción como `bicituria.tar.gz`, reinicia `rasa` y espera a que `/status` responda con el modelo nuevo.
5. **Identificación.** Prueba una incidencia con un abono inexistente, con uno inactivo (`BT000001`) y con uno válido. ¿Qué datos de la persona ve el asistente? Escribe qué cambiaría si la web tuviera inicio de sesión.

{{% /steps %}}

#### Lista de comprobación

- [ ] Sistema desplegado y chat funcionando en la web.
- [ ] Página adaptada con bienvenida.
- [ ] Preproducción separada de producción.
- [ ] Script de paso a producción e identificación probada.

---

## Práctica 6.5 · Monitorización, derivación y pruebas

{{< practica num="6.5" tipo="Guiada" duracion="1,5 h" nivel="2" ra="RA6: d, e" teo="6.7 6.8" entorno="Rasa (tracker store SQLite) · Python" entrega="servicios/asistente/tests/ + informes/monitorizacion.md + results/" >}}

{{< teoria "6.5" >}}

#### Objetivo

Incluir la monitorización y la derivación a una persona, y probar el asistente documentando los resultados.

#### Desarrollo

{{% steps %}}

1. **Tráfico.** Pide a tres compañeros que usen tu asistente en preproducción durante diez minutos con tareas reales: consultar, abrir incidencias, pedir una persona y preguntar cosas raras.
2. **Monitorizar.** Ejecuta el script con la base de preproducción y lee el informe. ¿Qué tasa de derivación hay? ¿Qué mensajes dudosos convendría convertir en ejemplos?
   {{< descarga "recursos/asistente/monitorizar.py" >}}
3. **Derivación.** Consulta `GET /derivaciones` en el back end. ¿Tiene la persona del equipo todo lo necesario para seguir la conversación sin preguntar? Añade al aviso la intención del último mensaje entendido.
4. **Pruebas de conversación.** Añade a `tests/test_stories.yml` una conversación de incidencia completa y otra de derivación por no entender. Ejecuta `rasa data validate` y `rasa test core --stories tests/` dentro del contenedor `entrenar`.
5. **Pruebas del motor.** Ejecuta `rasa test nlu --cross-validation --folds 3`, añade los ejemplos de la monitorización, repite y compara la exactitud y el F1 por intención antes y después.

{{% /steps %}}

#### Lista de comprobación

- [ ] Informe de monitorización con datos de uso real.
- [ ] Derivación con la información completa.
- [ ] Conversaciones de prueba nuevas superadas.
- [ ] Motor medido antes y después de mejorarlo.

---

## Tarea del proyecto · El asistente de BiciTuria

{{< practica etiqueta="Proyecto" num="UD06" tipo="Proyecto" duracion="1 h" nivel="3" ra="RA6: a, b, c, d, e" teo="6.8" entorno="Rasa en Docker · back end de BiciTuria · canal web" entrega="servicios/asistente/ e informes/pruebas-asistente.md" >}}

{{< teoria "6.P" >}}

Deja en `servicios/asistente/` el asistente completo de BiciTuria con tu objetivo nuevo: diseño, motor de intenciones, acciones conectadas al back end, canal web, preproducción, identificación, monitorización y derivación, todo arrancable con `docker compose up -d` y sin ninguna clave en el repositorio. En `informes/pruebas-asistente.md` documenta los pasos seguidos con la estructura de la teoría (objetivos y reglas, configuración, API, despliegue, pruebas y monitorización). Incluye los resultados de las pruebas: conversaciones superadas, exactitud del motor antes y después de mejorarlo, comportamiento con el back end caído y la primera monitorización con su tasa de derivación.

- [ ] Asistente completo y arrancable con Docker Compose.
- [ ] Objetivo nuevo integrado de extremo a extremo.
- [ ] Preproducción, identificación, monitorización y derivación funcionando.
- [ ] Informe con pasos y resultados de las pruebas.
