from sqlmodel import SQLModel, Field, Relationship
from typing import TYPE_CHECKING, List
from datetime import datetime
from .sale_detail import SaleDetailResponse, SaleDetailInSale

if TYPE_CHECKING:
    from .food_cart import FoodCart
    from .sale_detail import SaleDetail

class SaleCreate(SQLModel):
  date: datetime | None = None
  total_price: float | None = None
  id_food_cart: int
  client_name: str | None = None

class SaleWithDetail(SaleCreate):
   sale_details: List[SaleDetailInSale]

   model_config ={
      "json_schema_extra": {
        "example": {
          "date": "datetime",
          "id_food_cart": "int",
          "client_name": "str",
          "sale_details": [{
            "quantity": "int",
            "price_at_sale": "float",
            "id_product": "int"
            },]
          }
      }
   }
  
class SaleUpdate(SQLModel):
  id: int
  date: datetime | None = None
  total_price: float | None = None
  id_food_cart: int | None = None
  client_name: str | None = None

class SaleResponse(SQLModel):
    id: int
    date: datetime | None = None
    total_price: float | None = None
    id_food_cart: int
    client_name: str | None = None
    sale_details: List[SaleDetailResponse]
    errors: List[int] = []

class Sale(SQLModel, table=True):
  id: int | None = Field(default=None, primary_key=True)
  date: datetime | None = Field(default_factory=datetime.utcnow)
  total_price: float | None = Field(default=0.0)
  id_food_cart: int = Field(foreign_key="foodcart.id")
  client_name: str | None = Field(default=None)
  food_cart: "FoodCart" = Relationship(back_populates="sales")

  sale_details: List["SaleDetail"] = Relationship(back_populates="sale")