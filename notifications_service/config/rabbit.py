import aio_pika
import json
import os
from dotenv import load_dotenv

load_dotenv()

class RabbitMQConsumer:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.rabbitmq_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
    
    async def connect(self):
        """Conectar a RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(self.rabbitmq_url)
            self.channel = await self.connection.channel()
            await self.channel.set_qos(prefetch_count=1)
            print("✅ Conectado a RabbitMQ")
        except Exception as e:
            print(f"❌ Error conectando a RabbitMQ: {e}")
            raise
    
    async def consume_messages(self, queue_name: str):
        """Consumir mensajes de la cola"""
        try:
            queue = await self.channel.declare_queue(queue_name, durable=True)
            
            print(f"👂 Esperando mensajes en la cola '{queue_name}'...")
            print("📝 Para salir presiona CTRL+C")
            
            async with queue.iterator() as queue_iter:
                async for message in queue_iter:
                    async with message.process():
                        try:
                            body = json.loads(message.body.decode())
                            order_id = body.get("order_id", "unknown")
                            
                            print(f"\n🔔 New order received: {order_id}")
                            print(f"   📦 Customer: {body.get('customer_name', 'N/A')}")
                            print(f"   💰 Total: ${body.get('total', 0):.2f}")
                            print(f"   📧 Email: {body.get('customer_email', 'N/A')}")
                            print(f"   ⏰ Created: {body.get('created_at', 'N/A')}")
                            
                        except json.JSONDecodeError as e:
                            print(f"❌ Error decodificando mensaje: {e}")
                        except Exception as e:
                            print(f"❌ Error procesando mensaje: {e}")
        
        except Exception as e:
            print(f"❌ Error consumiendo mensajes: {e}")
            raise
    
    async def close(self):
        """Cerrar conexión"""
        if self.connection:
            await self.connection.close()
            print("❌ Conexión a RabbitMQ cerrada")