# Arquitectura propuesta para el agente IA inmobiliario

## Objetivos del producto
- **CRM asistido por IA**: concentrar leads, seguimiento de clientes y estado de cada oportunidad.
- **Chat multicanal**: responder en web/WhatsApp/Email con memoria de conversación y capacidad de ejecutar acciones en el CRM.
- **Llamadas recursivas**: robot de voz que verifique interés, agenda visitas y actualice estados.
- **RAG sobre pisos**: respuestas precisas basadas en fichas de propiedades, documentos legales y contexto de disponibilidad.
- **Panel interno tipo chat**: backoffice donde los agentes humanos revisan conversaciones, corrigen al bot y forzan acciones.

## Pila tecnológica recomendada
- **Backend**: FastAPI (Python) o NestJS (Node) con WebSocket para chat en tiempo real.
- **Orquestación de IA**: LangChain / LlamaIndex para RAG; modelos GPT-4o/Claude como proveedor de lenguaje.
- **Embeddings y búsqueda**: Qdrant como base vectorial (gRPC/REST) con filtros por metadata; opcionalmente réplicas o snapshots. Índices estructurados en PostgreSQL para filtros exactos.
- **Mensajería/eventos**: Redis Streams o Kafka para desacoplar llamadas, chat y CRM.
- **Telefonía**: Twilio/Agora para TTS+STT en llamadas.
- **Infra**: Docker + Compose para despliegue local; CI con lint/test.

## Componentes
1. **API Gateway / Auth**
   - JWT + roles. Para el MVP inicial se definen dos perfiles:
     - **comprador**: solo puede enviar/recibir mensajes de chat y ver sus propias recomendaciones.
     - **administrador**: gestiona leads/propiedades, ve historiales y fuerza acciones del bot.
   - Rate limiting por canal y cliente.
2. **CRM Service**
   - Entidades: Contacto, Propiedad, Lead, Tarea, Llamada, Mensaje, Visita.
   - CRUD + flujos de negocio (pipelines, recordatorios, SLA de respuesta).
3. **Conversation Orchestrator**
   - Router por canal (web, WhatsApp, email, voz).
   - Memoria de conversación y contexto de cliente (estado del lead, propiedades vistas).
   - Herramientas disponibles: buscar_propiedades, crear_lead, programar_visita, actualizar_estado.
4. **RAG Service**
   - Indexador de fichas: texto, fotos (captions) y PDFs (planos/contratos).
   - Vector store Qdrant + metadata (zona, precio, habitaciones, disponibilidad, agente asignado) con filtros y payload.
   - Re-ranking para priorizar disponibilidad y preferencias del cliente.
5. **Voice Bot**
   - Pipeline STT -> Policy -> TTS.
   - Llamadas recursivas: agenda de leads con tareas pendientes; reintentos configurables.
6. **Scoring & Insights**
   - Modelo ligero de propensión/engagement (features: origen, canal, respuestas RAG, aperturas/clicks, visitas agendadas).
   - Actualiza probabilidad de compra/interés por lead y escribe en BD; expone API para panel y orquestador.
7. **Monitoring & Feedback Loop**
   - Logging estructurado (OpenTelemetry), métricas de IA (tasa de éxito, escalados a humano).
   - Panel de revisión humana: marcar mensajes incorrectos, ajustar prompts y reglas.

## Flujos clave
### Chat + CRM
1. Usuario abre chat en web/WhatsApp.
2. Gateway valida canal y contexto.
3. Orchestrator pregunta al CRM por el contacto o crea uno nuevo.
4. Se consulta el vector store según intención (ej. "busco piso en Madrid centro") y se prepara contexto.
5. Modelo genera respuesta y, si aplica, ejecuta herramientas (crear lead, proponer visitas, enviar dossier).
6. Respuesta se guarda en el historial y se entrega al cliente.

### Llamada recursiva de estado
1. Tarea programada en CRM (ej. verificar interés tras visita).
2. Voice Bot realiza llamada vía proveedor.
3. Conversación guiada por prompt/maquina de estados; resultados (interesado, no responde, re-agendar) vuelven al CRM.
4. Si falla, se reintenta según política y se notifica al agente humano.

### RAG de propiedades
1. Ingesta de fichas, fotos y documentos a un bucket.
2. ETL que normaliza datos, extrae texto (OCR si aplica) y genera embeddings.
3. Vector store en Qdrant con metadata para filtrado por zona/precio/características y versionado de colecciones para reindexaciones seguras.
4. Durante chat/voz, la herramienta `buscar_propiedades` filtra y devuelve top-K.
5. Respuesta final cita las propiedades y enlaza al panel interno.

## Modelado de datos (borrador)
```text
Contacto(id, nombre, email, telefono, origen)
Propiedad(id, titulo, direccion, zona, precio, habitaciones, banos, metros, tags, disponibilidad, agente_id)
Lead(id, contacto_id, propiedad_id?, estado, canal, prioridad, notas, siguiente_accion_at)
LeadScore(id, lead_id, probabilidad_interes, modelo_version, fuente, actualizado_en)
Mensaje(id, lead_id, canal, autor, texto, payload, creado_en)
Tarea(id, lead_id, tipo, programada_para, estado, reintentos)
Llamada(id, lead_id, resultado, grabacion_url, duracion, transcript)
Visita(id, lead_id, propiedad_id, fecha, estado, notas)
```

## Endpoints iniciales (FastAPI ejemplo)
- `POST /auth/login` (JWT).
- `GET /me` para devolver rol y permisos activos.
- `GET /leads` con filtros por estado/agente (solo administrador).
- `POST /leads` crear lead desde chat (administrador o servicio interno).
- `POST /chat/events` (WebSocket) para mensajes cliente/bot/agente (comprador solo su sesión).
- `POST /voice/call` iniciar llamada; `POST /voice/webhook` recibir eventos (solo administrador/servicio).
- `POST /properties/search` filtra + RAG; `POST /properties/ingest` ingesta batch (ingesta solo admin).

## Roles y permisos (MVP)
- **Comprador** (cliente final del chat):
  - Autenticación básica (token por sesión o JWT temporal) ligada a su lead/contacto.
  - Puede enviar/recibir mensajes y recibir recomendaciones de propiedades.
  - No puede listar leads ni ver historiales de otros usuarios.
- **Administrador** (operador interno):
  - Acceso a CRUD de leads, propiedades y tareas.
  - Puede intervenir en chats, ver historiales completos y forzar acciones del bot (crear lead, programar visitas).
  - Ejecuta ingestas de propiedades y tareas de voice bot.

## Backlog sugerido (MVP)
1. Esqueleto de API (FastAPI + SQLAlchemy + JWT + Alembic).
2. Esquema de datos y migración inicial (incluye tabla de `lead_scores`).
3. Servicio de ingesta + RAG mínimo (indexar fichas demo en Qdrant).
4. Orquestador de chat con tool-calling (buscar_propiedades, crear_lead).
5. WebSocket + panel simple para operadores internos.
6. Integración con proveedor de telefonía para llamadas salientes + webhook de eventos.
7. Observabilidad (logging estructurado + métricas básicas).

## Consideraciones de cumplimiento y seguridad
- Anonimizar datos sensibles en logs y almacenar consentimientos.
- Limitar prompts para evitar fuga de datos entre clientes.
- Asegurar backups cifrados y rotación de claves/credenciales.

## Métricas clave
- SLA de primera respuesta y cierre.
- Conversión de lead a visita y a oferta.
- Tasa de escalado a humano y correcciones posteriores.
- Calidad de sugerencias RAG (recall@K, tiempo de respuesta).
