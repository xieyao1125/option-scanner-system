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


@router.post("/calc-indicators")
async def get_calc_indicators(symbols: List[str], calc_index: List[int]):
    """获取标的计算指标
    
    Args:
        symbols: 标的代码列表，使用 ticker.region 格式，例如：["700.HK"]
                每次请求支持传入的标的数量上限是 500 个
        calc_index: 计算指标列表，参考字典 CalcIndex，例如：[1,2,3,4,5,6,13,14]
            
            通用指标（所有类型）:
            - 1: 最新价
            - 2: 涨跌额
            - 3: 涨跌幅
            - 4: 成交量
            - 5: 成交额
            
            股票指标:
            - 6: 年初至今涨幅
            - 7: 换手率
            - 8: 总市值
            - 9: 资金流向
            - 10: 振幅
            - 11: 量比
            - 12: 市盈率(TTM)
            - 13: 市净率
            - 14: 股息率(TTM)
            - 15: 五日涨幅
            - 16: 十日涨幅
            - 17: 半年涨幅
            - 18: 五分钟涨幅
            
            期权/轮证指标:
            - 19: 到期日
            - 20: 行权价
            - 25: 溢价率
            - 27: 隐含波动率
            - 35-40: Delta, Gamma, Theta, Vega, Rho (期权专用)
            
            详见: GET /api/v1/dictionaries/category/CalcIndex
        
    Returns:
        [
            {
                "symbol": "AAPL.US",
                "last_done": "131.880",
                "change_val": "-5.2500",
                "change_rate": "-3.83",
                "volume": 122207099,
                "turnover": "16269088361.000",
                "ytd_change_rate": "-25.63",
                "turnover_rate": "0.76",
                "total_market_value": "2134501670280.00",
                "capital_flow": "14664053535.556",
                "amplitude": "2.74",
                "volume_ratio": "3.22",
                "pe_ttm_ratio": "21.26",
                "pb_ratio": "31.71",
                "dividend_ratio_ttm": "0.64",
                "five_day_change_rate": "-9.76",
                "ten_day_change_rate": "-11.87",
                "half_year_change_rate": "-7.01",
                "five_minutes_change_rate": "0.00"
            },
            ...
        ]
    """
    try:
        # 验证参数
        if not symbols:
            raise HTTPException(status_code=400, detail="symbols 不能为空")
        if not calc_index:
            raise HTTPException(status_code=400, detail="calc_index 不能为空")
        if len(symbols) > 500:
            raise HTTPException(status_code=400, detail="symbols 数量不能超过 500")
        
        data = await longbridge_client.get_calc_indicators(symbols, calc_index)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{symbol}/candlesticks")
async def get_candlesticks(
    symbol: str,
    period: str = "day",
    count: int = 100,
    adjust_type: str = "no_adjust",
    trade_session: int = 0
):
    """获取标的 K 线
    
    Args:
        symbol: 标的代码，使用 ticker.region 格式，例如：700.HK
        period: K线周期，参考字典 Period
            - day: 日K线 (1000)
            - week: 周K线 (2000)
            - month: 月K线 (3000)
            - year: 年K线 (4000)
            - min_1: 一分钟 (1)
            - min_5: 五分钟 (5)
            - min_15: 十五分钟 (15)
            - min_30: 三十分钟 (30)
            - min_60: 六十分钟 (60)
            详见: GET /api/v1/dictionaries/category/Period
        count: 数据数量，例如：100，请求数量最大为 1000
        adjust_type: 复权类型，参考字典 AdjustType
            - no_adjust: 不复权 (0)
            - forward: 前复权 (1)
            - backward: 后复权 (2)
            详见: GET /api/v1/dictionaries/category/AdjustType
        trade_session: 交易时段，参考字典 TradeSession
            - 0: 盘中交易 (NORMAL_TRADE)
            - 1: 盘前交易 (PRE_TRADE)
            - 2: 盘后交易 (POST_TRADE)
            - 3: 夜盘交易 (OVERNIGHT_TRADE)
            详见: GET /api/v1/dictionaries/category/TradeSession
        
    Returns:
        {
            "symbol": "700.HK",
            "candlesticks": [
                {
                    "close": "362.000",
                    "open": "364.600",
                    "low": "361.600",
                    "high": "368.800",
                    "volume": 10853604,
                    "turnover": "3954556819.000",
                    "timestamp": 1650384000,
                    "trade_session": 0
                },
                ...
            ]
        }
    """
    try:
        # 验证参数
        if count < 1:
            raise HTTPException(status_code=400, detail="count 必须大于 0")
        if count > 1000:
            raise HTTPException(status_code=400, detail="count 不能超过 1000")
        
        valid_periods = ["day", "week", "month", "year", "min_1", "min_5", "min_15", "min_30", "min_60"]
        if period.lower() not in valid_periods:
            raise HTTPException(status_code=400, detail=f"period 必须是以下之一: {', '.join(valid_periods)}")
        
        valid_adjust_types = ["no_adjust", "forward", "backward"]
        if adjust_type.lower() not in valid_adjust_types:
            raise HTTPException(status_code=400, detail=f"adjust_type 必须是以下之一: {', '.join(valid_adjust_types)}")
        
        data = await longbridge_client.get_candlesticks(symbol, period, count, adjust_type, trade_session)
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))