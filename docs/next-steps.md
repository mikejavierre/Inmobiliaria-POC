# Siguientes pasos inmediatos

## Objetivo
Completar Iteración 1 y preparar la base para Iteración 2 (datos persistentes y migraciones).

## Prioridades de desarrollo
1. **Autenticación y seguridad**
   - Mover secretos a variables de entorno (`SECRET_KEY`, expiración de tokens).
   - Añadir verificación de scopes en los routers actuales y devolver errores consistentes.
   - Documentar los permisos en OpenAPI con `securitySchemes` y ejemplos de roles.

2. **Persistencia (inicio de Iteración 2)**
   - Introducir SQLAlchemy y Alembic.
   - Modelar tablas iniciales: `users`, `properties`, `leads`, `messages`, `lead_scores` (con timestamp y versión de modelo).
   - Crear migración inicial y script de seed de usuarios demo (buyer/admin) y propiedades dummy.

3. **Servicios y repositorios**
   - Implementar servicios CRUD para leads y propiedades con filtros básicos (precio, ubicación, superficie).
   - Guardar mensajes de chat vinculados a leads cuando lleguen al router de chat (aunque sea stub sin orquestador real).

4. **RAG mínimo con Qdrant (preparación)**
   - Crear cliente/configuración para Qdrant y dejar un comando de seed (`vector-ingest`) que cargue propiedades de ejemplo con embeddings dummy.
   - Definir esquema de payload para `/properties/search` combinando filtros estructurados + similitud.

5. **Observabilidad y DX**
   - Añadir endpoint `/health` real y logging estructurado.
   - Incorporar `make lint`/`make test` (pueden ser placeholders) y ajustarlos en CI local.

## Ready to ship (Iteración 1)
- Endpoints actuales protegidos por JWT y roles funcionan con tokens demo.
- Docker Compose levanta API, Postgres, Redis y Qdrant sin errores.
- README actualizado con flujo de obtención de tokens y rutas permitidas por rol.

## Entregables esperados
- Migración inicial y modelos SQLAlchemy.
- Seeds de usuarios y propiedades dummy.
- Primer borrador de servicio CRUD de leads/properties y guardado de mensajes.
- Cliente Qdrant configurado + comando de seed (embeddings dummy).
