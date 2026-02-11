"""
策略管理接口
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional

from app.core.database import get_db
from app.models.strategy import Strategy
from app.schemas.strategy import (
    StrategyCreate,
    StrategyUpdate,
    StrategyResponse,
    StrategyListResponse,
    StrategyExecuteRequest,
    StrategyExecuteResponse
)
from app.services.strategy_executor import StrategyExecutor
from app.core.logger import logger

router = APIRouter()


@router.get("/strategies", response_model=StrategyListResponse, summary="获取策略列表")
async def get_strategies(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: Session = Depends(get_db)
):
    """
    获取策略列表，支持分页和搜索
    """
    try:
        # 构建查询
        query = db.query(Strategy)
        
        # 关键词搜索
        if keyword:
            search_pattern = f"%{keyword}%"
            query = query.filter(
                or_(
                    Strategy.name.like(search_pattern),
                    Strategy.description.like(search_pattern)
                )
            )
        
        # 总数
        total = query.count()
        
        # 分页
        offset = (page - 1) * page_size
        strategies = query.order_by(Strategy.created_at.desc()).offset(offset).limit(page_size).all()
        
        return {
            "total": total,
            "items": [StrategyResponse.model_validate(s) for s in strategies]
        }
        
    except Exception as e:
        logger.error(f"获取策略列表失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"获取策略列表失败: {str(e)}")


@router.get("/strategies/{strategy_id}", response_model=StrategyResponse, summary="获取策略详情")
async def get_strategy(
    strategy_id: int,
    db: Session = Depends(get_db)
):
    """
    获取单个策略详情
    """
    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    return StrategyResponse.model_validate(strategy)


@router.post("/strategies", response_model=StrategyResponse, summary="创建策略")
async def create_strategy(
    strategy_data: StrategyCreate,
    db: Session = Depends(get_db)
):
    """
    创建新策略
    """
    try:
        # 验证代码安全性
        is_safe, error_msg = StrategyExecutor.validate_code(strategy_data.code)
        if not is_safe:
            raise HTTPException(status_code=400, detail=f"策略代码不安全: {error_msg}")
        
        # 检查名称是否重复
        existing = db.query(Strategy).filter(Strategy.name == strategy_data.name).first()
        if existing:
            raise HTTPException(status_code=400, detail="策略名称已存在")
        
        # 创建策略
        strategy = Strategy(
            name=strategy_data.name,
            code=strategy_data.code,
            description=strategy_data.description
        )
        
        db.add(strategy)
        db.commit()
        db.refresh(strategy)
        
        logger.info(f"创建策略成功: {strategy.name} (ID: {strategy.id})")
        return StrategyResponse.model_validate(strategy)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"创建策略失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"创建策略失败: {str(e)}")


@router.put("/strategies/{strategy_id}", response_model=StrategyResponse, summary="更新策略")
async def update_strategy(
    strategy_id: int,
    strategy_data: StrategyUpdate,
    db: Session = Depends(get_db)
):
    """
    更新策略
    """
    try:
        # 查找策略
        strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        # 验证代码安全性
        is_safe, error_msg = StrategyExecutor.validate_code(strategy_data.code)
        if not is_safe:
            raise HTTPException(status_code=400, detail=f"策略代码不安全: {error_msg}")
        
        # 检查名称是否与其他策略重复
        if strategy_data.name != strategy.name:
            existing = db.query(Strategy).filter(
                Strategy.name == strategy_data.name,
                Strategy.id != strategy_id
            ).first()
            if existing:
                raise HTTPException(status_code=400, detail="策略名称已存在")
        
        # 更新字段
        strategy.name = strategy_data.name
        strategy.code = strategy_data.code
        strategy.description = strategy_data.description
        
        db.commit()
        db.refresh(strategy)
        
        logger.info(f"更新策略成功: {strategy.name} (ID: {strategy.id})")
        return StrategyResponse.model_validate(strategy)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"更新策略失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新策略失败: {str(e)}")


@router.delete("/strategies/{strategy_id}", summary="删除策略")
async def delete_strategy(
    strategy_id: int,
    db: Session = Depends(get_db)
):
    """
    删除策略
    """
    try:
        strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        strategy_name = strategy.name
        db.delete(strategy)
        db.commit()
        
        logger.info(f"删除策略成功: {strategy_name} (ID: {strategy_id})")
        return {"success": True, "message": "删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"删除策略失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"删除策略失败: {str(e)}")


@router.post("/strategies/execute", response_model=StrategyExecuteResponse, summary="执行策略")
async def execute_strategy(
    request: StrategyExecuteRequest,
    db: Session = Depends(get_db)
):
    """
    执行策略，返回交易信号
    """
    try:
        # 查找策略
        strategy = db.query(Strategy).filter(Strategy.id == request.strategy_id).first()
        if not strategy:
            raise HTTPException(status_code=404, detail="策略不存在")
        
        # 执行策略
        result = StrategyExecutor.execute(strategy.code, request.context)
        
        logger.info(f"执行策略: {strategy.name}, 信号: {result['signal']}, 消息: {result['msg']}")
        return StrategyExecuteResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"执行策略失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"执行策略失败: {str(e)}")


@router.get("/strategies/variables/available", summary="获取可用变量")
async def get_available_variables():
    """
    获取策略中可用的上下文变量
    """
    return {
        "variables": StrategyExecutor.get_available_variables()
    }
