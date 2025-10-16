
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
- **Puerto:** 8001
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

### Desplegar RabbitMQ en Railway

1. En Railway, crea un **New Project**
2. Click en **"+ New"** → **"Database"** → Busca **"RabbitMQ"**
3. Railway desplegará RabbitMQ automáticamente
4. Copia la variable `RABBITMQ_URL` que Railway genera (formato: `amqp://...`)

### Desplegar Orders Service

1. En el mismo proyecto de Railway, click en **"+ New"**
2. Selecciona **"GitHub Repo"**
3. Conecta tu repositorio
4. Railway detectará la carpeta `orders_service` (o configúrala manualmente)
5. Configurar variables de entorno:
   - `MONGODB_URI`: tu conexión de MongoDB Atlas
   - `DATABASE_NAME`: `orders_db`
   - `RABBITMQ_URL`: la URL que copiaste de RabbitMQ Railway
   - `PORT`: Railway lo asigna automáticamente
6. En **Settings** → **Root Directory**, establece: `orders_service`
7. Genera un dominio público en **Settings** → **Networking** → **Generate Domain**

### Desplegar Notifications Service

1. En el mismo proyecto, click en **"+ New"**
2. Selecciona el mismo repositorio de GitHub
3. Configurar variables de entorno:
   - `RABBITMQ_URL`: la misma URL de RabbitMQ Railway
4. En **Settings** → **Root Directory**, establece: `notifications_service`
5. Este servicio NO necesita dominio público (es un consumer)

### Verificar Despliegue

1. **Orders Service:** Prueba con la URL generada
   ```bash
   curl https://tu-orders-service.up.railway.app/
   ```

2. **Notifications Service:** Ve a los logs en Railway para ver las notificaciones

3. **Crear pedido en producción:**
   ```bash
   curl -X POST "https://tu-orders-service.up.railway.app/orders/" \
     -H "Content-Type: application/json" \
     -d '{"customer_name":"Test Production","customer_email":"test@prod.com","items":[{"product_name":"Test Product","quantity":1,"price":99.99}]}'
   ```

4. Verifica los logs del Notifications Service en Railway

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
├── .env
└── README.md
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
✅ Listo para despliegue en Railway  

---

## Troubleshooting

### Error: "Cannot connect to RabbitMQ"
- Verifica que RabbitMQ esté corriendo: `docker ps | grep rabbitmq`
- Verifica la URL en el archivo `.env`
- Espera unos segundos después de levantar RabbitMQ

### Error: "Cannot connect to MongoDB"
- Verifica la URL de MongoDB Atlas
- Asegúrate de que tu IP esté permitida en MongoDB Atlas (0.0.0.0/0 para permitir todas)

### No aparecen mensajes en Notifications Service
- Verifica que la cola `orders_queue` exista en RabbitMQ Management
- Verifica que ambos servicios estén usando la misma URL de RabbitMQ
- Revisa los logs de Orders Service para confirmar que publica mensajes

### Docker Compose falla
- Asegúrate de tener el archivo `.env` en la raíz con `MONGODB_URI`
- Verifica que los puertos 5672, 8001 y 15672 no estén en uso

---

## Testing

### Ejemplo de prueba completa:

1. Levantar servicios: `docker-compose up`
2. Crear 3 pedidos diferentes
3. Verificar que Notifications Service muestra los 3 mensajes
4. Verificar en MongoDB Atlas que los 3 pedidos están guardados
5. Verificar en RabbitMQ Management las estadísticas de mensajes

---

## Notas Importantes

- Los mensajes en RabbitMQ son persistentes (durable=True)
- El Notifications Service procesa mensajes uno a uno (prefetch_count=1)
- Los pedidos se guardan en MongoDB antes de publicar en RabbitMQ
- Si Notifications Service está apagado, los mensajes se acumulan en la cola
- Al reiniciar Notifications Service, procesará todos los mensajes pendientes