from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.watchlist import Watchlist
from app.schemas.watchlist import WatchlistCreate, WatchlistResponse, StockSearchResult
from app.services.longbridge_client import longbridge_client
from app.core.logger import logger

router = APIRouter()


@router.post("/search")
async def search_stocks(symbols: List[str], db: Session = Depends(get_db)):
    """搜索股票信息（支持多个股票代码）
    
    Args:
        symbols: 股票代码列表，如 ["AAPL", "TSLA", "NVDA"]
        
    Returns:
        股票详细信息列表，包含价格和关注状态
    """
    try:
        results = []
        
        # 获取已关注的股票列表
        watched_symbols = {w.symbol for w in db.query(Watchlist.symbol).all()}
        
        for symbol in symbols:
            try:
                # 获取股票实时价格
                price_data = await longbridge_client.get_stock_price(symbol)
                
                # 提取夜盘价格
                overnight_price = "0"
                if "overnight_quote" in price_data and price_data["overnight_quote"]:
                    overnight_price = price_data["overnight_quote"].get("last_done", "0")
                elif "post_market_quote" in price_data and price_data["post_market_quote"]:
                    # 如果没有夜盘，使用盘后价格
                    overnight_price = price_data["post_market_quote"].get("last_done", "0")
                
                # 构建搜索结果
                result = StockSearchResult(
                    symbol=price_data["symbol"],
                    name_en=symbol,  # 长桥 API 可能不返回名称，这里先用代码
                    name_cn=None,
                    last_price=price_data.get("last_done", "0"),
                    prev_close=price_data.get("prev_close", "0"),
                    open=price_data.get("open", "0"),
                    overnight_price=overnight_price,
                    is_watched=symbol in watched_symbols or price_data["symbol"] in watched_symbols
                )
                
                results.append(result)
                
            except Exception as e:
                logger.error(f"获取股票 {symbol} 信息失败: {e}")
                # 即使失败也返回基本信息
                results.append(StockSearchResult(
                    symbol=symbol,
                    name_en=symbol,
                    is_watched=symbol in watched_symbols
                ))
        
        return results
        
    except Exception as e:
        logger.error(f"搜索股票失败: {e}")
        raise HTTPException(status_code=500, detail=f"搜索失败: {str(e)}")


@router.get("/", response_model=List[WatchlistResponse])
def get_watchlist(db: Session = Depends(get_db)):
    """获取关注列表"""
    try:
        watchlist = db.query(Watchlist).order_by(Watchlist.created_at.desc()).all()
        return watchlist
    except Exception as e:
        logger.error(f"获取关注列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")


@router.get("/with-prices")
async def get_watchlist_with_prices(db: Session = Depends(get_db)):
    """获取关注列表（包含实时价格）"""
    try:
        watchlist = db.query(Watchlist).order_by(Watchlist.created_at.desc()).all()
        
        results = []
        for item in watchlist:
            try:
                # 获取实时价格
                price_data = await longbridge_client.get_stock_price(item.symbol)
                
                # 提取夜盘价格
                overnight_price = "0"
                if "overnight_quote" in price_data and price_data["overnight_quote"]:
                    overnight_price = price_data["overnight_quote"].get("last_done", "0")
                elif "post_market_quote" in price_data and price_data["post_market_quote"]:
                    overnight_price = price_data["post_market_quote"].get("last_done", "0")
                
                result = {
                    "id": item.id,
                    "symbol": item.symbol,
                    "name_en": item.name_en,
                    "name_cn": item.name_cn,
                    "last_price": price_data.get("last_done", "0"),
                    "prev_close": price_data.get("prev_close", "0"),
                    "open": price_data.get("open", "0"),
                    "overnight_price": overnight_price,
                    "created_at": item.created_at,
                    "updated_at": item.updated_at
                }
                results.append(result)
                
            except Exception as e:
                logger.error(f"获取股票 {item.symbol} 价格失败: {e}")
                # 返回基本信息
                results.append({
                    "id": item.id,
                    "symbol": item.symbol,
                    "name_en": item.name_en,
                    "name_cn": item.name_cn,
                    "last_price": "0",
                    "prev_close": "0",
                    "open": "0",
                    "overnight_price": "0",
                    "created_at": item.created_at,
                    "updated_at": item.updated_at
                })
        
        return results
        
    except Exception as e:
        logger.error(f"获取关注列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取失败: {str(e)}")


@router.post("/", response_model=WatchlistResponse)
def add_to_watchlist(watchlist: WatchlistCreate, db: Session = Depends(get_db)):
    """添加到关注列表"""
    try:
        # 检查是否已存在
        existing = db.query(Watchlist).filter(Watchlist.symbol == watchlist.symbol).first()
        if existing:
            raise HTTPException(status_code=400, detail="该股票已在关注列表中")
        
        db_watchlist = Watchlist(**watchlist.dict())
        db.add(db_watchlist)
        db.commit()
        db.refresh(db_watchlist)
        
        logger.info(f"添加股票到关注列表: {watchlist.symbol}")
        return db_watchlist
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"添加到关注列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"添加失败: {str(e)}")


@router.delete("/{watchlist_id}")
def remove_from_watchlist(watchlist_id: int, db: Session = Depends(get_db)):
    """从关注列表移除"""
    try:
        watchlist = db.query(Watchlist).filter(Watchlist.id == watchlist_id).first()
        if not watchlist:
            raise HTTPException(status_code=404, detail="未找到该股票")
        
        symbol = watchlist.symbol
        db.delete(watchlist)
        db.commit()
        
        logger.info(f"从关注列表移除股票: {symbol}")
        return {"message": "已取消关注"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"移除失败: {e}")
        raise HTTPException(status_code=500, detail=f"移除失败: {str(e)}")
