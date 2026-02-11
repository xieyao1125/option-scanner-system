from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.stock import Stock
from app.schemas.stock import StockCreate, StockResponse
from app.services.longbridge_client import longbridge_client

router = APIRouter()


@router.get("/")
def get_stocks(db: Session = Depends(get_db)):
    """获取所有监控股票"""
    try:
        stocks = db.query(Stock).all()
        return stocks
    except Exception as e:
        # 如果数据库未初始化，返回默认股票列表
        return [
            {"id": 1, "symbol": "AAPL", "name": "Apple Inc.", "is_active": True},
            {"id": 2, "symbol": "TSLA", "name": "Tesla Inc.", "is_active": True},
            {"id": 3, "symbol": "MSFT", "name": "Microsoft Corp.", "is_active": True},
        ]


@router.post("/", response_model=StockResponse)
def create_stock(stock: StockCreate, db: Session = Depends(get_db)):
    """添加监控股票"""
    # 检查是否已存在
    existing = db.query(Stock).filter(Stock.symbol == stock.symbol).first()
    if existing:
        raise HTTPException(status_code=400, detail="Stock already exists")
    
    db_stock = Stock(**stock.dict())
    db.add(db_stock)
    db.commit()
    db.refresh(db_stock)
    return db_stock


@router.delete("/{stock_id}")
def delete_stock(stock_id: int, db: Session = Depends(get_db)):
    """删除监控股票"""
    stock = db.query(Stock).filter(Stock.id == stock_id).first()
    if not stock:
        raise HTTPException(status_code=404, detail="Stock not found")
    
    db.delete(stock)
    db.commit()
    return {"message": "Stock deleted"}


@router.get("/{symbol}/price")
async def get_stock_price(symbol: str):
    """获取股票实时价格"""
    try:
        data = await longbridge_client.get_stock_price(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))