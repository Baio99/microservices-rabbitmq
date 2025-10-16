import aio_pika
import json
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

class RabbitMQ:
    connection: Optional[aio_pika.abc.AbstractRobustConnection] = None
    channel: Optional[aio_pika.abc.AbstractChannel] = None
    
    @classmethod
    async def connect(cls):
        """Conectar a RabbitMQ"""
        try:
            rabbitmq_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
            cls.connection = await aio_pika.connect_robust(rabbitmq_url)
            cls.channel = await cls.connection.channel()
            print("✅ Conectado a RabbitMQ")
        except Exception as e:
            print(f"❌ Error conectando a RabbitMQ: {e}")
            raise
    
    @classmethod
    async def close(cls):
        """Cerrar conexión a RabbitMQ"""
        if cls.channel:
            await cls.channel.close()
        if cls.connection:
            await cls.connection.close()
        print("❌ Conexión a RabbitMQ cerrada")
    
    @classmethod
    async def publish_message(cls, queue_name: str, message: dict):
        """Publicar mensaje en la cola"""
        try:
            queue = await cls.channel.declare_queue(queue_name, durable=True)
            
            message_body = json.dumps(message).encode()
            
            await cls.channel.default_exchange.publish(
                aio_pika.Message(
                    body=message_body,
                    delivery_mode=aio_pika.DeliveryMode.PERSISTENT
                ),
                routing_key=queue_name
            )
            
            print(f"📤 Mensaje publicado en '{queue_name}': {message}")
        except Exception as e:
            print(f"❌ Error publicando mensaje: {e}")
            raise