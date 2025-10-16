from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v, handler):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)

    @classmethod
    def __get_pydantic_json_schema__(cls, schema, handler):
        schema.update(type="string")
        return schema

class OrderItem(BaseModel):
    product_name: str = Field(..., min_length=1, description="Nombre del producto")
    quantity: int = Field(..., gt=0, description="Cantidad del producto")
    price: float = Field(..., gt=0, description="Precio unitario")

class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=100, description="Nombre del cliente")
    customer_email: str = Field(..., description="Email del cliente")
    items: List[OrderItem] = Field(..., min_items=1, description="Items del pedido")

class OrderResponse(BaseModel):
    id: str = Field(alias="_id")
    customer_name: str
    customer_email: str
    items: List[OrderItem]
    total: float
    status: str
    created_at: datetime
    
    model_config = {
        "populate_by_name": True,
        "json_encoders": {ObjectId: str}
    }

class OrderInDB(BaseModel):
    id: Optional[PyObjectId] = Field(default=None, alias="_id")
    customer_name: str
    customer_email: str
    items: List[OrderItem]
    total: float
    status: str
    created_at: datetime
    
    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str}
    }