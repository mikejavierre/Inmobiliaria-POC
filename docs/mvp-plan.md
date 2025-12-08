# Plan de desarrollo del MVP (FastAPI + Docker)

## Alcance del MVP
- API REST y WebSocket con FastAPI para chat interno y canales externos (placeholder de conectores).
- CRM básico: contactos, leads, propiedades, tareas y mensajes.
- Búsqueda RAG mínima sobre propiedades demo con Qdrant como base vectorial.
- Automatización de llamadas salientes simulada (webhooks) lista para conectar con proveedor.
- Scoring de interés/propensión a compra almacenado en base de datos para leads.
- Panel interno básico (endpoints + payloads) para que un frontend consuma.

## Pila con Docker
- **fastapi-app**: servicio principal (Uvicorn + Gunicorn), expone REST y WS.
- **db**: PostgreSQL 15 para datos transaccionales y métricas de scoring.
- **qdrant**: servicio de búsqueda vectorial para RAG (colección `propiedades`).
- **redis**: cola/eventos para trabajos asíncronos.
- **worker**: procesos de ingestión RAG y tareas programadas (celery/RQ o APScheduler).
- **vector-ingest**: script de seed de propiedades demo.
- Archivo `docker-compose.yml` para levantar todo localmente con redes y volúmenes definidos.

## Entregables por iteración
### Iteración 1: Esqueleto
1. Estructura FastAPI (routers para auth, leads, properties, chat) con `poetry`/`requirements`.
2. `docker-compose.yml` con servicios `fastapi-app`, `db`, `redis`.
3. Configuración base: `.env.example`, logging estructurado, CORS.
4. Autenticación JWT con dos roles iniciales: **comprador** (solo chat propio y búsqueda) y **administrador** (CRUD y supervisión).
5. Protección de endpoints/WS: comprador solo accede a `/chat` y `/properties/search`; administrador puede gestionar `/leads`, `/properties/ingest`.

### Iteración 2: Datos y migraciones
1. Modelos SQLAlchemy y migración inicial con Alembic incluyendo tablas: contactos, propiedades, leads, mensajes, tareas y `lead_scores`.
2. Seeds mínimos de usuarios demo y propiedades dummy.
3. Repositorios/servicios para CRUD de leads y propiedades con filtros básicos.

### Iteración 3: Chat + herramientas
1. Endpoint WebSocket `/chat` con manejo de sesiones en Redis (token JWT + contexto de lead).
2. Orquestador inicial con tool-calling mock: `buscar_propiedades` (filtros SQL + similitud), `crear_lead`.
3. Logs de conversación guardados en `mensajes` y link al lead.

### Iteración 4: RAG mínimo
1. Pipeline de ingesta (`vector-ingest`) que lee fichas YAML/JSON, genera embeddings (modelo local pequeño) y los guarda en Qdrant con metadata.
2. Endpoint `POST /properties/search` que combina filtrado estructurado + similitud vectorial.
3. Tests de integración sobre la búsqueda y la creación de leads desde chat.

### Iteración 5 bis: Scoring de interés
1. Servicio/worker que calcula probabilidad de interés por lead (features: canal, tiempo de respuesta, matches RAG, visitas agendadas).
2. Tabla `lead_scores` con historial de versiones de modelo y timestamp.
3. Endpoint `GET /leads/{id}/score` y exposición en payload de `/leads` para panel y orquestador.

### Iteración 6: Llamadas salientes simuladas
1. Endpoint `POST /voice/call` que encola una tarea de llamada (mock).
2. Webhook `/voice/events` que actualiza estado de tarea/lead según payload simulado.
3. Política de reintentos y expiración de tareas.

### Iteración 7: Observabilidad y seguridad
1. Métricas básicas (prometheus/otel) y health checks `/health`.
2. Roles en JWT (comprador, administrador; opcional servicio) y rate limiting por canal.
3. Limpieza/redacción de datos sensibles en logs.

## Definición de listo para MVP
- `docker-compose up` levanta API, DB, Redis y worker; seed inicial cargado.
- CRUD de leads/propiedades operativos; chat WS crea/actualiza leads con herramientas mock.
- Búsqueda RAG retorna propiedades demo relevantes usando Qdrant.
- Scoring de leads disponible vía API y almacenado para trazabilidad.
- Endpoints de llamadas mock funcionales con estados de tareas.
- Observabilidad mínima y documentación de endpoints (OpenAPI) disponible.

## Checklist previo a demo
- Scripts `make test` y `make lint` pasan en CI local.
- README con instrucciones de setup Docker y flujo de prueba manual (chat y búsqueda).
- Variables de entorno documentadas y plantillas `.env` generadas.
- Credenciales/secrets no versionados; uso de perfiles para despliegue cloud posterior.
