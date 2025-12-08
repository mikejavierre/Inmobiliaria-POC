# Inmobiliaria-POC
Plan de arquitectura para un backend de chat/voz con IA enfocado en inmobiliarias. Consulta `docs/architecture.md` para el diseño completo de CRM, chat multicanal, llamadas recursivas y RAG de propiedades.
Para construir el MVP con FastAPI y Docker, sigue el plan por iteraciones descrito en `docs/mvp-plan.md`.

## Arrancar el esqueleto (Iteración 1)
1. Copia `.env.example` a `.env` y ajusta `SECRET_KEY` (obligatorio) y `DATABASE_URL` si no usas los valores por defecto del `docker-compose`.
2. Construye y levanta los servicios base:
   ```bash
   docker-compose up --build
   ```
3. Ejecuta la migración inicial y el seed de datos demo (usuarios comprador/administrador y propiedades de ejemplo):
   ```bash
   docker-compose exec fastapi-app alembic upgrade head
   docker-compose exec fastapi-app python scripts/seed_demo.py
   ```
4. Obtén un token JWT con los usuarios demo:
   ```bash
   curl -X POST -d "username=buyer1&password=buyer123" http://localhost:8000/auth/token
   # o para administrador
   curl -X POST -d "username=admin1&password=admin123" http://localhost:8000/auth/token
   ```
5. Llama a los endpoints protegidos con `Authorization: Bearer <token>`:
   - `/chat/messages` y `/properties/search`: comprador o administrador.
   - `/leads` y `/properties/ingest`: solo administrador.

### Scopes y seguridad en OpenAPI
- El esquema OAuth2 password en `/docs` expone dos scopes: `comprador` y `administrador`.
- Los tokens incluyen el scope del rol del usuario y los routers validan los scopes para retornar errores 401/403 consistentes.

Endpoints de salud y documentación: `GET /health` y `/docs`.

## Siguientes pasos
Consulta `docs/next-steps.md` para el checklist inmediato de desarrollo (roles, persistencia con Postgres/Alembic, seed de datos y preparación de RAG con Qdrant).
