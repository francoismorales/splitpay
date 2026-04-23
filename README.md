# SplitPay

Sistema para mover plata entre personas con contexto: no solo transferencias, también **splits** (dividir una cuenta entre varios y que cada quien acepte o rechace su parte).

Esto es una prueba técnica. Lo escribí pensando en las personas que tienen que cuadrar el arriendo, dividir la cena del cumpleaños, cobrarle a los amigos sin abrir el Excel.

## Demo rápida

```bash
# Requisitos: Docker Desktop corriendo

cp backend/.env.example backend/.env
docker compose up --build
```

- API: http://localhost:8000 (Swagger en /docs)
- Frontend: http://localhost:3000
- Postgres: puerto interno únicamente (uso `docker compose exec db psql ...` para inspeccionar)

La primera vez tarda porque instala dependencias y corre las migraciones. Después arranca en segundos.

## Stack

**Backend**
- Python 3.11 + FastAPI
- SQLAlchemy 2 + Alembic (migraciones)
- PostgreSQL 16
- JWT para auth, bcrypt para passwords
- Pydantic v2 para validación

**Frontend**
- React 18 + TypeScript + Vite
- TanStack Query v5 (estado servidor)
- React Router v6
- React Hook Form + Zod (formularios y validación)
- Tailwind CSS
- Decimal.js (manejo de montos sin pérdida de precisión)

**Infra**
- Docker Compose: 3 servicios (db, backend, frontend)

### Por qué este stack

Elegí FastAPI porque venía con fecha de entrega corta y no podía perder tiempo escribiendo boilerplate de validación. Pydantic me resuelve los DTOs, los docs en `/docs` salen gratis, el tipado me atrapa errores en tiempo de desarrollo. Para mover plata, menos superficie de error = mejor.

React + TypeScript porque es lo que mejor conozco y porque el tipado fuerte del extremo a extremo (backend Pydantic ↔ frontend TypeScript) me daba confianza al refactorizar.

Postgres por una razón concreta: los tipos decimales y las restricciones a nivel DB son una red de seguridad que no se puede dar con SQLite.

## Cómo está estructurado

Arquitectura en capas espejada entre backend y frontend:

```
Backend                    Frontend
─────────────              ─────────────
Controller (router)    ↔   Page (ruta)
Service (lógica)       ↔   Hook de dominio
Repository (DB)        ↔   API client
Model / Schema         ↔   Type / Zod schema
```

## Cómo lo protegí contra perder un peso

Este fue el punto que más tiempo me tomó pensar. Lo que hice:

**1. Tipos decimales, nunca floats.**
Tipos decimales en la base de datos, en el backend y en el frontend. En ningún punto del flujo un monto vive como `float`. Los floats pierden precisión en sumas (`0.1 + 0.2 !== 0.3`), y eso en plata real es perder plata.

**2. Restricciones a nivel de base de datos como última línea de defensa.**
- La DB rechaza saldos negativos aunque haya un bug en el código.
- La DB rechaza montos menores o iguales a cero en transacciones.
- La DB garantiza que nunca haya dos operaciones con la misma clave de idempotencia.
- Estados definidos como enums, no strings libres, para evitar valores inválidos.

**3. Bloqueos pesimistas en transferencias.**
Bloqueo las cuentas involucradas en una transferencia con un orden estable (por id ascendente). El orden estable es crítico: evita bloqueos mutuos cuando dos transferencias cruzadas se ejecutan a la vez (A→B y B→A simultáneamente).

**4. Redondeo controlado en splits.**
Al dividir $100 entre 3: cada uno pagaría $33.3333... Yo cobro $33.33 a los primeros N-1 participantes y el **último asume la diferencia** ($33.34). Así el creador recibe exactamente el total, sin centavos fantasma. Esto lo expongo en el frontend como "vista previa" antes de crear el split, para que nadie se lleve una sorpresa.

## La feature diferenciadora: splits

Es el escenario mencionado en el reto: la cena del cumpleaños, el arriendo entre roommates, los hermanos mandándole plata a la mamá. El problema común no es mover la plata — es **el contexto** y la **coordinación**.

Flujo:
1. Ana crea un split: total, descripción, participantes (por número de cuenta).
2. Cada participante recibe una notificación.
3. Cada uno acepta (se dispara la transferencia automáticamente a la cuenta de Ana) o rechaza (no se mueve nada).
4. Cuando todos responden, el split se resuelve: `COMPLETED` si todos aceptaron, `PARTIAL` si alguien rechazó.

Por qué esto aporta sobre una transferencia simple: **el contexto queda guardado**. El banco solo sabe "$15.000 de Beto a Ana". SplitPay sabe "parte del split 'Cena cumpleaños' de $90.000 dividida entre 3".

## Qué dejé fuera y por qué

- **Refresh token automático en el frontend.** El access token expira a los 30 min y el usuario tiene que volver a entrar. Lo tengo emitido pero no lo roto automáticamente. No es crítico para demostrar el core.
- **Cancelación de splits por el creador.** Útil pero no indispensable para el MVP. Requeriría manejar estados intermedios (qué pasa con los que ya aceptaron).
- **Splits con montos distintos por participante.** Solo implementé división en partes iguales. Mencionable como extensión natural.
- **Expiración automática de splits pendientes.** Un split creado hace un mes sigue pendiente para siempre. Con más tiempo, un job que los expire después de N días.
- **Tests automatizados.** No alcancé a escribir una suite. Probé manualmente con Postman y con la UI. Este es el principal hueco del entregable; lo detallo abajo.

## Qué haría distinto con más tiempo

En orden de prioridad real:

1. **Tests.** Es el gap más grande. Escribiría al menos:
   - Un test de transferencia feliz (balances correctos pre/post).
   - Un test de saldo insuficiente (transacción rechazada, balances intactos).
   - Un test de idempotencia (misma clave no duplica).
   - Un test de concurrencia básica disparando dos transferencias simultáneas sobre la misma cuenta y verificando que el bloqueo se cumple.
   - Tests del flujo de splits: crear, aceptar, rechazar, caso parcial.

2. **Splits con división personalizada.** Hoy solo divide en partes iguales. Me gustaría permitir que el creador defina montos distintos por participante (ej: "Beto paga $20.000, Carlos $30.000, Diana $40.000"), o división por porcentajes. Es la extensión más pedida de apps tipo Splitwise y encaja natural con el modelo actual.

3. **Mejor UX.** Skeleton loaders, mensajes de error más amables, confirmaciones antes de rechazar un split grande.

## Qué NO sé

Esta sección me costó más que las demás. Trato de ser honesto:

- **No sé qué tan robustos son mis bloqueos bajo carga alta real.** Los probé manualmente con dos tabs de Postman, lo cual no es una prueba de concurrencia seria. Con 100 transferencias por segundo sobre la misma cuenta, no sé exactamente cómo se comportaría el sistema. Sé que el diseño es correcto; no sé los límites empíricos.

- **No tengo experiencia previa con sistemas de pagos reales.** Todo lo que leí sobre idempotencia, contabilidad de doble entrada, reversiones y disputas, es de este fin de semana. Sé que lo que implementé es una versión simplificada; no sé cuáles son los patrones estándar en bancos reales.

- **No estoy 100% seguro de si mi manejo de decimales en el frontend es óptimo.** Uso una librería de decimales para validar y calcular previews, pero al formatear para mostrar en pantalla hay un momento donde el dato pasa por un tipo numérico estándar. En teoría eso puede perder precisión con números muy grandes, aunque para los rangos realistas no debería. No investigué a fondo si hay una mejor forma.

## Supuestos que hice

- **Un usuario = una cuenta bancaria.** Simplifica el modelo enormemente. En la realidad una persona puede tener varias cuentas; aquí no.
- **Una sola moneda (COP).** El campo de moneda está en el modelo pero no hay conversión.
- **El creador del split no participa en él.** Si fue quien pagó, no se cobra a sí mismo. Lo valido en la lógica de negocio.
- **Saldo del participante al momento de aceptar, no al crear.** No hay "reserva" de fondos. Esto significa que alguien puede aceptar un split y fallar por saldo insuficiente, y eso es un estado válido (queda pendiente y puede recargar).
- **Depósitos son simulados.** No hay pasarela real. El endpoint de depósito aumenta el saldo directo. Asumí que el reto no pedía integración real con pasarelas de pago.
- **No hay roles/permisos.** Todos los usuarios son iguales. No hay admin.
- **Los IDs de splits y transacciones son secuenciales y visibles en URLs.** En producción usaría UUIDs para no filtrar volumetría. Asumí que esta prueba no lo requería.

## Cómo usé IA

Usé **Claude (Anthropic)** como compañero de trabajo durante todo el reto. Mi dinámica fue más o menos esta:

- **Planificación inicial.** Le expliqué el reto, mi stack tentativo y la feature que quería construir (splits). Le pedí que cuestionara mi arquitectura, que me propusiera alternativas, y que me ayudara a armar un plan por fases con tiempos realistas.

- **Implementación fase por fase.** Avanzamos por fases: auth + cuentas, depósitos, transferencias, splits, frontend. Yo guiaba qué construir y en qué orden. Claude generaba código que yo leía y analizaba antes de integrarlo. Lo corría, lo probaba, y cuando algo fallaba (errores de compilación, Docker, migraciones) lo resolvíamos juntos iterando sobre los errores reales.

- **Discusiones de diseño.** En momentos clave le pregunté directamente "¿esto respeta buenas prácticas?", "¿qué problema podría tener este enfoque?", "¿por qué uno y no el otro?". Por ejemplo, la decisión de dónde hacer el commit de base de datos salió de una discusión así. Él me señaló que había un trade-off; yo decidí dejarlo simple y documentarlo en este README en lugar de sobre-ingeniar.

- **Qué decidí yo:** la feature (splits), la regla de redondeo (último paga la diferencia), las prioridades de qué dejar fuera, qué documentar aquí, el scope de cada fase, y cuándo parar de pulir para pasar a la siguiente etapa. Varias veces Claude me propuso refactorizaciones que rechacé por tiempo — y él estuvo de acuerdo en que era el trade-off correcto.

Mi relación con Claude en este reto fue parecida a tener un senior al lado con paciencia infinita. Yo era el que decidía y él el que proponía y explicaba. Cuando veo el código final sé qué hace cada archivo y por qué.

## Endpoints principales

Ver Swagger en http://localhost:8000/docs para la lista completa. Los más relevantes:

- `POST /auth/register` — crea usuario + cuenta, devuelve tokens
- `POST /auth/login` — devuelve tokens
- `GET /accounts/me` — mi cuenta y saldo
- `POST /accounts/me/deposit` — carga saldo (idempotente)
- `POST /transactions/transfer` — transferencia entre cuentas (idempotente)
- `GET /transactions` — historial paginado
- `POST /splits` — crear split
- `GET /splits` — mis splits
- `POST /splits/{id}/respond` — aceptar o rechazar
- `GET /notifications` — notificaciones del usuario

## Estructura del repo

```
splitpay/
├── backend/
│   ├── app/
│   │   ├── controllers/     # routers FastAPI
│   │   ├── services/        # lógica de negocio
│   │   ├── repositories/    # acceso a DB
│   │   ├── models/          # SQLAlchemy
│   │   ├── schemas/         # Pydantic
│   │   ├── core/            # security, exceptions
│   │   └── main.py
│   ├── alembic/             # migraciones
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/             # axios clients
│   │   ├── hooks/           # React Query + lógica dominio
│   │   ├── pages/           # rutas
│   │   ├── components/      # UI
│   │   ├── context/         # AuthContext
│   │   ├── types/           # espejo del backend
│   │   └── utils/
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```