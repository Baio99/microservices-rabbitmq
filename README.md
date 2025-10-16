
## 📦 Versión y Autor
- **Versión:** 1.0.0  
- **Autor:** Adrián Iza 
- **Rol:** Desarrollador Backend  
- **Stack:** FastAPI · MongoDB · RabbitMQ · Docker · Railway  

# Reto 2: Comunicación entre Microservicios con RabbitMQ

Sistema de microservicios desacoplados que utiliza RabbitMQ para la comunicación asíncrona entre servicios.

## Arquitectura

```
┌─────────────────┐      ┌──────────────┐      ┌─────────────────────┐
│  Orders Service │ ───> │   RabbitMQ   │ ───> │ Notifications       │
│    (FastAPI)    │      │ (orders_queue)│      │ Service (Consumer)  │
└─────────────────┘      └──────────────┘      └─────────────────────┘
        │
        ▼
   ┌──────────┐
   │ MongoDB  │
   └──────────┘
```

## Servicios

### 1. Orders Service
- **Puerto:** 8001 (local) / 8080 (Railway)
- **Función:** Crear y gestionar pedidos
- **Tecnologías:** FastAPI, MongoDB, RabbitMQ (Producer)

### 2. Notifications Service
- **Función:** Escuchar mensajes de RabbitMQ y mostrar notificaciones
- **Tecnologías:** Python, RabbitMQ (Consumer)

## Tecnologías

- Python 3.11
- FastAPI
- MongoDB (Motor)
- RabbitMQ
- aio-pika
- Docker & Docker Compose

---

## Instalación y Ejecución Local

### Opción 1: Con Docker Compose (Recomendado)

#### Paso 1: Verificar Docker

```bash
docker --version
docker-compose --version
```

#### Paso 2: Crear archivo .env

En la raíz del proyecto `reto2/`, crea un archivo `.env`:

```env
MONGODB_URI=mongodb+srv://bayini99_db_user:prueba01@cluster0.e0yzybl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
```

#### Paso 3: Levantar todos los servicios

```bash
docker-compose up --build
```

Este comando levantará:
- RabbitMQ (puertos 5672 y 15672)
- Orders Service (puerto 8001)
- Notifications Service (escuchando la cola)

#### Paso 4: Verificar servicios

- **Orders API:** http://localhost:8001/docs
- **RabbitMQ Management:** http://localhost:15672 (usuario: `guest`, contraseña: `guest`)

#### Paso 5: Detener servicios

```bash
# Detener y eliminar contenedores
docker-compose down

# Detener y eliminar contenedores + volúmenes
docker-compose down -v
```

---

### Opción 2: Ejecución Manual (Sin Docker)

#### Paso 1: Levantar RabbitMQ

Si ya se tiene RabbitMQ en Docker:

```bash
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:4-management
```

O si lo tiene instalado localmente, iníciar según el sistema operativo del usuario.

#### Paso 2: Configurar Orders Service

```bash
cd orders_service

# Crear entorno virtual (opcional)
python -m venv venv
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Crear archivo .env
# Contenido:
# MONGODB_URI=mongodb+srv://bayini99_db_user:prueba01@cluster0.e0yzybl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
# DATABASE_NAME=orders_db
# RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# Ejecutar
python main.py
```

#### Paso 3: Configurar Notifications Service (en otra terminal)

```bash
cd notifications_service

# Crear entorno virtual (opcional)
python -m venv venv
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Crear archivo .env
# Contenido:
# RABBITMQ_URL=amqp://guest:guest@localhost:5672/

# Ejecutar
python consumer.py
```

---

## Pruebas del Flujo Completo

### Escenario: Crear un pedido y recibir notificación

#### Paso 1: Verificar que los servicios están corriendo

**Orders Service:**
```bash
curl http://localhost:8001/
```

Respuesta esperada:
```json
{
  "status": "ok",
  "message": "Orders Service API is running",
  "version": "1.0.0"
}
```

**Notifications Service:**
Deberías ver en la consola:
```
============================================================
🚀 Notifications Service - RabbitMQ Consumer
============================================================
✅ Conectado a RabbitMQ
👂 Esperando mensajes en la cola 'orders_queue'...
📝 Para salir presiona CTRL+C
```

#### Paso 2: Crear un pedido

**Con curl (Windows CMD/PowerShell):**

```bash
curl -X POST "http://localhost:8001/orders/" -H "Content-Type: application/json" -d "{\"customer_name\":\"Juan Perez\",\"customer_email\":\"juan@example.com\",\"items\":[{\"product_name\":\"Laptop\",\"quantity\":1,\"price\":999.99},{\"product_name\":\"Mouse\",\"quantity\":2,\"price\":25.50}]}"
```

**Con Postman:**

- **Método:** POST
- **URL:** `http://localhost:8001/orders/`
- **Headers:** `Content-Type: application/json`
- **Body (raw JSON):**

```json
{
  "customer_name": "Juan Perez",
  "customer_email": "juan@example.com",
  "items": [
    {
      "product_name": "Laptop",
      "quantity": 1,
      "price": 999.99
    },
    {
      "product_name": "Mouse",
      "quantity": 2,
      "price": 25.50
    }
  ]
}
```

#### Paso 3: Verificar la respuesta del Orders Service

Respuesta esperada (201 Created):
```json
{
  "_id": "65f8a1b2c3d4e5f6g7h8i9j0",
  "customer_name": "Juan Perez",
  "customer_email": "juan@example.com",
  "items": [
    {
      "product_name": "Laptop",
      "quantity": 1,
      "price": 999.99
    },
    {
      "product_name": "Mouse",
      "quantity": 2,
      "price": 25.5
    }
  ],
  "total": 1050.99,
  "status": "pending",
  "created_at": "2024-01-15T10:30:45.123456"
}
```

#### Paso 4: Verificar la notificación en Notifications Service

En la consola del Notifications Service deberías ver:

```
🔔 New order received: 65f8a1b2c3d4e5f6g7h8i9j0
   📦 Customer: Juan Perez
   💰 Total: $1050.99
   📧 Email: juan@example.com
   ⏰ Created: 2024-01-15T10:30:45.123456
```

#### Paso 5: Verificar en RabbitMQ Management

1. Abre http://localhost:15672
2. Usuario: `guest`, Contraseña: `guest`
3. Ve a la pestaña **"Queues"**
4. Deberías ver la cola `orders_queue`
5. Puedes ver las estadísticas de mensajes publicados y consumidos

---

## Endpoints de Orders Service

### 1. Crear Pedido
- **POST** `/orders/`
- **Body:**
```json
{
  "customer_name": "María García",
  "customer_email": "maria@example.com",
  "items": [
    {
      "product_name": "Teclado Mecánico",
      "quantity": 1,
      "price": 150.00
    }
  ]
}
```

### 2. Obtener Pedido por ID
- **GET** `/orders/{id}`

### 3. Obtener Todos los Pedidos
- **GET** `/orders/`

---

## Logs y Monitoreo

### Orders Service
```
2024-01-15 10:30:45 - INFO - 📨 Request: POST /orders/
✅ Conectado a MongoDB
✅ Conectado a RabbitMQ
📤 Mensaje publicado en 'orders_queue': {'order_id': '...', ...}
2024-01-15 10:30:45 - INFO - ⏱️  Response time: 0.2341s | Status: 201
```

### Notifications Service
```
🔔 New order received: 65f8a1b2c3d4e5f6g7h8i9j0
   📦 Customer: Juan Perez
   💰 Total: $1050.99
   📧 Email: juan@example.com
   ⏰ Created: 2024-01-15T10:30:45.123456
```

---

## Despliegue en Railway

### Preparación

1. **Crear repositorio en GitHub** con la estructura:
```
reto2/
├── orders_service/
├── notifications_service/
├── docker-compose.yml
└── README.md
```

2. **Subir código a GitHub:**
```bash
git init
echo .env > .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo venv/ >> .gitignore
git add .
git commit -m "Initial commit - Microservices with RabbitMQ"
git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git
git branch -M main
git push -u origin main
```

### Paso 1: Crear Proyecto en Railway

1. Ve a [Railway.app](https://railway.app)
2. Inicia sesión con tu cuenta de GitHub
3. Click en **"New Project"**
4. Selecciona **"Empty Project"**
5. Dale un nombre al proyecto (ej: `microservices-rabbitmq`)

---

### Paso 2: Desplegar RabbitMQ

1. Dentro del proyecto creado, click en **"+ New"**
2. Selecciona **"Template"**
3. Busca y selecciona **"RabbitMQ Starter Package"**
4. Click en **"Deploy Template"**

Railway desplegará automáticamente RabbitMQ con las siguientes variables pre-configuradas:
- `RABBITMQ_URL`: URL pública del broker
- `RABBITMQ_PRIVATE_URL`: URL privada del broker
- `RABBITMQ_DEFAULT_USER`: Usuario generado automáticamente
- `RABBITMQ_DEFAULT_PASS`: Contraseña generada automáticamente

5. **Copiar la URL de RabbitMQ:**
   - Ve al servicio **"RabbitMQ"**
   - Ve a la pestaña **"Variables"**
   - Copia el valor de `RABBITMQ_URL`
   - Ejemplo: `amqp://9aFB3JgkW5bcIWHq:SKB5Db2A4Tx7xEMkPPsodl51udccw2Dm@yamanote.proxy.rlwy.net:42243`
   - **GUARDA ESTA URL**, la necesitarás para los siguientes pasos

---
### Paso 3: Desplegar Orders Service

#### 3.1 Agregar el servicio

1. En el mismo proyecto, click en **"+ New"**
2. Selecciona **"GitHub Repo"**
3. Autoriza a Railway para acceder a tus repositorios (si es la primera vez)
4. Selecciona tu repositorio `microservices-rabbitmq`
5. Railway comenzará a detectar el proyecto

#### 3.2 Configurar Root Directory

1. Click en el servicio que se acaba de crear
2. Ve a **"Settings"**
3. Busca **"Root Directory"**
4. Establece: `orders_service`
5. Click fuera del campo para guardar automáticamente

#### 3.3 Configurar Variables de Entorno

1. Ve a la pestaña **"Variables"**
2. Click en **"+ New Variable"** y agrega estas 3 variables **una por una**:

**Variable 1:**
- Name: `MONGODB_URI`
- Value: 
```
mongodb+srv://bayini99_db_user:prueba01@cluster0.e0yzybl.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0
```

**Variable 2:**
- Name: `DATABASE_NAME`
- Value: `orders_db`

**Variable 3:**
- Name: `RABBITMQ_URL`
- Value: `[LA URL QUE COPIASTE DEL PASO 2.5]`

Ejemplo:
```
amqp://9aFB3JgkW5bcIWHq:SKB5Db2A4Tx7xEMkPPsodl51udccw2Dm@yamanote.proxy.rlwy.net:42243
```

3. Click en **"Add"** después de agregar cada variable

#### 3.4 Configurar Puerto (Opcional)

1. Ve a **"Settings"**
2. Busca **"Networking"**
3. En **"Port"**, puedes establecer `8080` (o dejarlo en blanco, Railway lo asignará automáticamente)

#### 3.5 Generar Dominio Público

1. En **"Settings"**, busca la sección **"Networking"**
2. Click en **"Generate Domain"**
3. Railway te dará una URL pública tipo:
```
https://microservices-rabbitmq-production.up.railway.app
```
4. **GUARDA ESTA URL**

#### 3.6 Verificar Despliegue

1. Ve a la pestaña **"Deployments"**
2. Click en el último deployment (debe estar en estado "Active")
3. Verás los logs en tiempo real
4. Espera a ver:
```
✅ Conectado a MongoDB
✅ Conectado a RabbitMQ
INFO:     Uvicorn running on http://0.0.0.0:8001
```

5. Abre en tu navegador:
```
https://TU-URL.up.railway.app/docs
```

Si ves la documentación de Swagger, ¡Orders Service está funcionando correctamente! ✅

---

### Paso 4: Desplegar Notifications Service

#### 4.1 Agregar el servicio

1. En el mismo proyecto, click en **"+ New"** nuevamente
2. Selecciona **"GitHub Repo"**
3. Selecciona el **MISMO** repositorio `microservices-rabbitmq`
4. Railway creará otro servicio

#### 4.2 Configurar Root Directory

1. Click en este nuevo servicio
2. Ve a **"Settings"**
3. Busca **"Root Directory"**
4. Establece: `notifications_service`
5. Click fuera para guardar

#### 4.3 Configurar Variables de Entorno

1. Ve a la pestaña **"Variables"**
2. Click en **"+ New Variable"**
3. Agrega **solo una variable**:

**Variable:**
- Name: `RABBITMQ_URL`
- Value: `[LA MISMA URL QUE USASTE EN ORDERS SERVICE]`

Ejemplo:
```
amqp://9aFB3JgkW5bcIWHq:SKB5Db2A4Tx7xEMkPPsodl51udccw2Dm@yamanote.proxy.rlwy.net:42243
```

4. Click en **"Add"**

#### 4.4 NO Generar Dominio Público

⚠️ **IMPORTANTE:** Este servicio **NO necesita** un dominio público porque es un consumer (solo escucha mensajes, no expone API).

#### 4.5 Verificar Despliegue

1. Ve a la pestaña **"Deployments"**
2. Click en el último deployment activo
3. En los logs deberías ver:
```
============================================================
🚀 Notifications Service - RabbitMQ Consumer
============================================================
✅ Conectado a RabbitMQ
👂 Esperando mensajes en la cola 'orders_queue'...
📝 Para salir presiona CTRL+C
```

Si ves esto, ¡Notifications Service está funcionando correctamente! ✅

---

### Paso 5: Probar el Flujo Completo en Producción

#### 5.1 Crear un Pedido de Prueba

Abre tu navegador en:
```
https://TU-ORDERS-URL.up.railway.app/docs
```

En Swagger UI:

1. Expande el endpoint **POST /orders/**
2. Click en **"Try it out"**
3. Pega este JSON de ejemplo:

```json
{
  "customer_name": "Test Production",
  "customer_email": "test@production.com",
  "items": [
    {
      "product_name": "Laptop HP",
      "quantity": 1,
      "price": 1200.00
    },
    {
      "product_name": "Mouse Logitech",
      "quantity": 2,
      "price": 30.00
    }
  ]
}
```

4. Click en **"Execute"**

#### 5.2 Verificar la Respuesta

Deberías ver una respuesta **201 Created** con el pedido creado:

```json
{
  "_id": "67abc123def456...",
  "customer_name": "Test Production",
  "customer_email": "test@production.com",
  "items": [...],
  "total": 1260.00,
  "status": "pending",
  "created_at": "2024-10-15T..."
}
```

#### 5.3 Verificar la Notificación

1. Ve al dashboard de Railway
2. Click en el servicio **"Notifications Service"**
3. Ve a la pestaña **"Deployments"**
4. Click en el deployment activo
5. En los logs deberías ver:

```
🔔 New order received: 67abc123def456...
   📦 Customer: Test Production
   💰 Total: $1260.00
   📧 Email: test@production.com
   ⏰ Created: 2024-10-15T...
```

Si ves esta notificación, ¡TODO EL FLUJO ESTÁ FUNCIONANDO! 🎉

#### 5.4 Verificar en MongoDB Atlas (Opcional)

1. Ve a [MongoDB Atlas](https://cloud.mongodb.com)
2. Click en **"Browse Collections"**
3. Busca la base de datos `orders_db`
4. Busca la colección `orders`
5. Deberías ver el pedido que acabas de crear

---

## Estructura de Carpetas Final

```
reto2/
├── orders_service/
│   ├── main.py
│   ├── models/
│   │   └── order.py
│   ├── routes/
│   │   └── orders.py
│   ├── config/
│   │   ├── database.py
│   │   └── rabbit.py
│   ├── middlewares/
│   │   └── logging_middleware.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── notifications_service/
│   ├── consumer.py
│   ├── config/
│   │   └── rabbit.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
├── .env (no incluir en git)
└── README.md
```

---

## Arquitectura en Railway

```
┌─────────────────────────────────────────────┐
│    Proyecto: microservices-rabbitmq         │
├─────────────────────────────────────────────┤
│                                             │
│  📦 RabbitMQ (Template)                     │
│     • URL: amqp://user:pass@host:port/     │
│     • Servicio independiente                │
│                                             │
│  📦 Orders Service                          │
│     • Root: orders_service/                 │
│     • URL pública: https://xxx.railway.app │
│     • Variables: MONGODB_URI, RABBITMQ_URL │
│     • Servicio independiente                │
│                                             │
│  📦 Notifications Service                   │
│     • Root: notifications_service/          │
│     • Sin URL pública (consumer)            │
│     • Variables: RABBITMQ_URL               │
│     • Servicio independiente                │
│                                             │
└─────────────────────────────────────────────┘
```

---

## Características Implementadas

✅ Microservicios desacoplados  
✅ Comunicación asíncrona con RabbitMQ  
✅ Orders Service con FastAPI  
✅ Notifications Service como consumer  
✅ Persistencia en MongoDB  
✅ Publicación de mensajes en cola `orders_queue`  
✅ Consumo de mensajes con logs detallados  
✅ Docker y Docker Compose  
✅ Middleware de logging  
✅ Manejo de errores  
✅ Documentación completa  
✅ Desplegado en Railway (3 servicios independientes)  

---

## Logs y Monitoreo

### Orders Service
```
2024-10-15 10:30:45 - INFO - 📨 Request: POST /orders/
✅ Conectado a MongoDB
✅ Conectado a RabbitMQ
📤 Mensaje publicado en 'orders_queue': {'order_id': '...', ...}
2024-10-15 10:30:45 - INFO - ⏱️  Response time: 0.2341s | Status: 201
```

### Notifications Service
```
🔔 New order received: 68f05e5390fa981eac1f76a5
   📦 Customer: tommy
   💰 Total: $70.00
   📧 Email: tommy@gmail.com
   ⏰ Created: 2025-10-16T02:54:11.395535
```

---

## Troubleshooting

### Error: "Cannot connect to RabbitMQ"

**Causas posibles:**
- La URL de RabbitMQ no es correcta
- RabbitMQ no está desplegado o está apagado
- Las credenciales no coinciden

**Solución:**
1. Verifica que RabbitMQ esté activo en Railway (check verde)
2. Copia nuevamente la URL de `RABBITMQ_URL` desde el servicio RabbitMQ
3. Asegúrate de usar la **misma URL** en ambos servicios
4. Verifica que no haya espacios al inicio o final de la URL

### Error: "Cannot connect to MongoDB"

**Causas posibles:**
- La URL de MongoDB es incorrecta
- La IP no está permitida en MongoDB Atlas

**Solución:**
1. Ve a MongoDB Atlas → Network Access
2. Agrega `0.0.0.0/0` para permitir todas las IPs (solo para desarrollo/pruebas)
3. Verifica que la URL incluya `retryWrites=true&w=majority`

### No aparecen mensajes en Notifications Service

**Causas posibles:**
- Notifications Service no está conectado a RabbitMQ
- La cola no existe
- Las URLs de RabbitMQ son diferentes

**Solución:**
1. Verifica los logs de Notifications Service:
   - Debe mostrar "✅ Conectado a RabbitMQ"
2. Verifica los logs de Orders Service:
   - Debe mostrar "📤 Mensaje publicado en 'orders_queue'"
3. Asegúrate de que ambos servicios usen la **misma `RABBITMQ_URL`**
4. Intenta redesplegar Notifications Service


### Docker Compose falla

**Causas posibles:**
- No existe el archivo `.env`
- Los puertos están ocupados

**Solución:**
1. Asegúrate de tener el archivo `.env` en la raíz con `MONGODB_URI`
2. Detén otros contenedores que usen los puertos:
```bash
docker stop $(docker ps -q)
```
3. Verifica que los puertos 5672, 8001 y 15672 estén libres:
```bash
# Windows
netstat -ano | findstr :5672
netstat -ano | findstr :8001
netstat -ano | findstr :15672
```

---

## Testing Completo

### Prueba Local (Docker Compose)

1. Levantar servicios:
```bash
docker-compose up --build
```

2. Crear 3 pedidos diferentes desde http://localhost:8001/docs

3. Verificar que Notifications Service muestra los 3 mensajes en los logs

4. Verificar en MongoDB Atlas que los 3 pedidos están guardados

5. Verificar en RabbitMQ Management (http://localhost:15672) las estadísticas

### Prueba en Producción (Railway)

1. Crear 3 pedidos diferentes desde tu URL de Railway

2. Verificar en los logs de Railway que Notifications Service muestra los 3 mensajes

3. Verificar en MongoDB Atlas que los 3 pedidos están guardados

---

## URLs de Despliegue

Una vez completado el despliegue, se obtendra:

### Orders Service
- **URL:** `https://microservices-rabbitmq-production.up.railway.app/`
- **Documentación:** `https://microservices-rabbitmq-production.up.railway.app/docs`
- **Estado:** Servicio público accesible

### Notifications Service
- **URL:** Sin URL pública (consumer)
- **Estado:** Verificable a través de logs en Railway
- **Función:** Procesa mensajes de la cola `orders_queue`

### RabbitMQ
- **URL:** Interna de Railway
- **Estado:** Servicio independiente
- **Acceso:** Solo desde los otros servicios del proyecto

---

## Notas Importantes

- Los mensajes en RabbitMQ son persistentes (`durable=True`)
- El Notifications Service procesa mensajes uno a uno (`prefetch_count=1`)
- Si Notifications Service está apagado, los mensajes se acumulan en la cola
- Al reiniciar Notifications Service, procesará todos los mensajes pendientes
- Los 3 servicios en Railway son **independientes** y pueden escalarse por separado

---
