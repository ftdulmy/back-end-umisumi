from fastapi import APIRouter, Depends, HTTPException
from starlette import status
from typing import List
from ..database.models.sale import SaleWithDetail, SaleResponse, SaleUpdate
from .services.sale_service import SaleService
from sqlmodel import Session
from ..database.database import get_session

router = APIRouter(
  prefix="/sales",
  tags=["sales"],
  responses= {404: {"description": "not found"}}
)

sale_service = SaleService()

@router.get("/", response_model=List[SaleResponse], status_code=status.HTTP_200_OK)
async def read_sales(session: Session = Depends(get_session)):
  sales = sale_service.get_all_sales(session)
  return sales

@router.get("/{id_sale}", response_model=SaleResponse, status_code=status.HTTP_200_OK)
async def read_sale_by_id(id_sale: int, session: Session = Depends(get_session)):
  sale = sale_service.get_sale(id_sale, session)
  if not sale:
      raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada")
  
  return sale

@router.post("/", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
async def create_new_sale(new_sale: SaleWithDetail, session: Session = Depends(get_session))-> SaleResponse:
  sale, sale_details, errors = sale_service.create_sale(new_sale, session)
  if errors and not sale:
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail={"message": "No hay suficiente stock para completar la orden", "failed_product_ids": errors}
    )
    
  if not sale:
    raise HTTPException(status_code=400, detail="No se pudo crear la venta")
  
  created_sale = SaleResponse(
    id= sale.id,
    date=sale.date,
    total_price=sale.total_price,
    id_food_cart=sale.id_food_cart,
    client_name=sale.client_name,
    sale_details=sale_details,
    errors=errors
  )

  return created_sale

@router.put("/", response_model=SaleResponse, status_code=status.HTTP_200_OK)
async def edit_sale(sale_data: SaleUpdate, session: Session = Depends(get_session)):
  edited_sale = sale_service.edit_sale(sale_data, session)
  if not edited_sale:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No se encontro venta a editar")
  return edited_sale


@router.delete("/{id_sale}", status_code=status.HTTP_200_OK)
def delete_sale_by_id(id_sale: int, session: Session = Depends(get_session)):
  deleted_sale = sale_service.delete_sale(id_sale, session)
  if not deleted_sale:
      raise HTTPException(status_code=404, detail="No se encontro venta a eliminar")
  return id_sale