from fastapi import APIRouter, HTTPException, status
from models.order import OrderCreate, OrderResponse
from config.database import Database
from config.rabbit import RabbitMQ
from datetime import datetime
from bson import ObjectId

router = APIRouter(prefix="/orders", tags=["Orders"])

def verify_object_id(id: str) -> ObjectId:
    """Verificar si el ID es válido"""
    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de pedido inválido"
        )
    return ObjectId(id)

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(order: OrderCreate):
    """Crear un nuevo pedido y publicar mensaje en RabbitMQ"""
    try:
        collection = Database.get_collection("orders")
        
        total = sum(item.quantity * item.price for item in order.items)
        
        order_dict = {
            "customer_name": order.customer_name,
            "customer_email": order.customer_email,
            "items": [item.model_dump() for item in order.items],
            "total": total,
            "status": "pending",
            "created_at": datetime.utcnow()
        }
        
        result = await collection.insert_one(order_dict)
        order_id = str(result.inserted_id)
        
        message = {
            "order_id": order_id,
            "customer_name": order.customer_name,
            "customer_email": order.customer_email,
            "total": total,
            "status": "pending",
            "created_at": order_dict["created_at"].isoformat()
        }
        
        await RabbitMQ.publish_message("orders_queue", message)
        
        created_order = await collection.find_one({"_id": result.inserted_id})
        
        return OrderResponse(
            _id=order_id,
            customer_name=created_order["customer_name"],
            customer_email=created_order["customer_email"],
            items=created_order["items"],
            total=created_order["total"],
            status=created_order["status"],
            created_at=created_order["created_at"]
        )
    
    except Exception as e:
        print(f"❌ Error creando pedido: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creando pedido: {str(e)}"
        )

@router.get("/{id}", response_model=OrderResponse)
async def get_order(id: str):
    """Obtener pedido por ID"""
    object_id = verify_object_id(id)
    collection = Database.get_collection("orders")
    
    order = await collection.find_one({"_id": object_id})
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pedido no encontrado"
        )
    
    return OrderResponse(
        _id=str(order["_id"]),
        customer_name=order["customer_name"],
        customer_email=order["customer_email"],
        items=order["items"],
        total=order["total"],
        status=order["status"],
        created_at=order["created_at"]
    )

@router.get("/", response_model=list[OrderResponse])
async def get_all_orders():
    """Obtener todos los pedidos"""
    collection = Database.get_collection("orders")
    
    orders = await collection.find().to_list(length=100)
    
    return [
        OrderResponse(
            _id=str(order["_id"]),
            customer_name=order["customer_name"],
            customer_email=order["customer_email"],
            items=order["items"],
            total=order["total"],
            status=order["status"],
            created_at=order["created_at"]
        )
        for order in orders
    ]