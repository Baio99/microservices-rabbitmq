import asyncio
from config.rabbit import RabbitMQConsumer

async def main():
    """Función principal del consumidor"""
    consumer = RabbitMQConsumer()
    
    try:
        await consumer.connect()
        await consumer.consume_messages("orders_queue")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Recibida señal de interrupción. Cerrando...")
    
    except Exception as e:
        print(f"❌ Error en el consumidor: {e}")
    
    finally:
        await consumer.close()

if __name__ == "__main__":
    print("="*60)
    print("🚀 Notifications Service - RabbitMQ Consumer")
    print("="*60)
    asyncio.run(main())