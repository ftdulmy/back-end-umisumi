from sqlmodel import Session, select, delete
from ...database.models.sale_detail import SaleDetail, SaleDetailInSale, SaleDetailCreate
from .product_service import ProductService

productService = ProductService()

class SaleDetailService:
  def get_all_sale_details(self, session: Session):
    sale_details = select(SaleDetail)
    return session.exec(sale_details).all()

  def get_sale_detail(self, id_sale_detail: int, session: Session):
    sale_detail = session.get(SaleDetail, id_sale_detail)
    if not sale_detail:
      return None
    return sale_detail

  def create_sale_detail(self,new_sale_id: int, sale_detail_data: SaleDetailInSale, session: Session):
    subtracted_stock = productService.subtract_stock(sale_detail_data.id_product, sale_detail_data.quantity, session)
    if not subtracted_stock:
      return None
    
    sale_detail = SaleDetailCreate(
        quantity=sale_detail_data.quantity,
        price_at_sale=sale_detail_data.price_at_sale,
        id_sale=new_sale_id,
        id_product=sale_detail_data.id_product
      )
    new_sale_detail = SaleDetail.model_validate(sale_detail)
    if not new_sale_detail:
      return None
    session.add(new_sale_detail)
    return new_sale_detail
  
  def restore_stock_and_prepare_delete(self, sale_id: int, session: Session):
    statement = select(SaleDetail).where(SaleDetail.id_sale == sale_id)
    details = session.exec(statement).all()
    
    for detail in details:
        productService.add_stock(detail.id_product, detail.quantity, session)
            
    if details:
        delete_statement = delete(SaleDetail).where(SaleDetail.id_sale == sale_id)
        session.exec(delete_statement)
  