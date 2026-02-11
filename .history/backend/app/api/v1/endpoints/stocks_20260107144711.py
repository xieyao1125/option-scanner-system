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


@router.get("/{symbol}/depth")
async def get_stock_depth(symbol: str):
    """获取股票盘口数据
    
    Args:
        symbol: 股票代码，如 AAPL 或 700.HK
        
    Returns:
        {
            "symbol": "700.HK",
            "ask": [{"position": 1, "price": "335.000", "volume": 500, "order_num": 1}, ...],
            "bid": [{"position": 1, "price": "334.800", "volume": 69400, "order_num": 13}, ...]
        }
    """
    try:
        data = await longbridge_client.get_depth(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/trades")
async def get_stock_trades(symbol: str, count: int = 100):
    """获取股票成交明细
    
    Args:
        symbol: 股票代码，如 AAPL 或 700.HK
        count: 请求的逐笔明细数量，默认 100，最大 1000
        
    Returns:
        [
            {
                "price": "158.760",
                "volume": 1,
                "timestamp": 1651103979,
                "trade_type": "I",
                "direction": 0,  # 0-neutral, 1-down, 2-up
                "trade_session": 2
            },
            ...
        ]
    """
    try:
        # 验证 count 参数
        if count < 1:
            raise HTTPException(status_code=400, detail="count 必须大于 0")
        if count > 1000:
            raise HTTPException(status_code=400, detail="count 不能超过 1000")
        
        data = await longbridge_client.get_trades(symbol, count)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/intraday")
async def get_stock_intraday(symbol: str):
    """获取股票当日分时数据
    
    Args:
        symbol: 股票代码，如 AAPL 或 700.HK
        
    Returns:
        {
            "symbol": "700.HK",
            "lines": [
                {
                    "price": "330.400",
                    "timestamp": 1651023000,
                    "volume": 375870,
                    "turnover": "123949699.000",
                    "avg_price": "329.767470"
                },
                ...
            ]
        }
    """
    try:
        data = await longbridge_client.get_intraday(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/capital-flow")
async def get_stock_capital_flow(symbol: str):
    """获取股票当日资金流向
    
    Args:
        symbol: 股票代码，如 AAPL 或 700.HK
        
    Returns:
        {
            "symbol": "700.HK",
            "capital_flow_lines": [
                {
                    "inflow": "-310255860.000",
                    "timestamp": 1655106960
                },
                ...
            ]
        }
    """
    try:
        data = await longbridge_client.get_capital_flow(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/capital-distribution")
async def get_stock_capital_distribution(symbol: str):
    """获取股票当日资金分布
    
    Args:
        symbol: 股票代码，如 AAPL 或 700.HK
        
    Returns:
        {
            "symbol": "700.HK",
            "timestamp": 1655107800,
            "capital_in": {
                "large": "935389700.000",
                "medium": "2056032380.000",
                "small": "828715920.000"
            },
            "capital_out": {
                "large": "1175331560.000",
                "medium": "2271829740.000",
                "small": "751648940.000"
            }
        }
    """
    try:
        data = await longbridge_client.get_capital_distribution(symbol)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))