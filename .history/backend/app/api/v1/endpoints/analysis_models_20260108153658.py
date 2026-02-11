"""
分析模型 API 端点
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.analysis_model import AnalysisModel
from app.schemas.analysis_model import (
    AnalysisModelCreate,
    AnalysisModelUpdate,
    AnalysisModelResponse,
    ModelAnalysisRequest,
    ModelAnalysisResponse
)
from app.services.model_analysis_service import model_analysis_service

router = APIRouter()


@router.get("/", response_model=List[AnalysisModelResponse])
def get_models(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取所有分析模型"""
    try:
        models = db.query(AnalysisModel).filter(
            AnalysisModel.is_active == True
        ).offset(skip).limit(limit).all()
        return models
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型列表失败: {str(e)}")


@router.get("/{model_id}", response_model=AnalysisModelResponse)
def get_model(model_id: int, db: Session = Depends(get_db)):
    """获取单个分析模型"""
    try:
        model = db.query(AnalysisModel).filter(AnalysisModel.id == model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {model_id} 的模型")
        return model
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取模型失败: {str(e)}")


@router.post("/", response_model=AnalysisModelResponse)
def create_model(
    model: AnalysisModelCreate,
    db: Session = Depends(get_db)
):
    """创建分析模型"""
    try:
        db_model = AnalysisModel(**model.dict())
        db.add(db_model)
        db.commit()
        db.refresh(db_model)
        return db_model
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建模型失败: {str(e)}")


@router.put("/{model_id}", response_model=AnalysisModelResponse)
def update_model(
    model_id: int,
    model: AnalysisModelUpdate,
    db: Session = Depends(get_db)
):
    """更新分析模型"""
    try:
        db_model = db.query(AnalysisModel).filter(AnalysisModel.id == model_id).first()
        if not db_model:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {model_id} 的模型")
        
        update_data = model.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_model, field, value)
        
        db.commit()
        db.refresh(db_model)
        return db_model
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新模型失败: {str(e)}")


@router.delete("/{model_id}")
def delete_model(model_id: int, db: Session = Depends(get_db)):
    """删除分析模型（软删除）"""
    try:
        db_model = db.query(AnalysisModel).filter(AnalysisModel.id == model_id).first()
        if not db_model:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {model_id} 的模型")
        
        db_model.is_active = False
        db.commit()
        
        return {"message": f"成功删除模型: {db_model.name}"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除模型失败: {str(e)}")


@router.post("/analyze", response_model=ModelAnalysisResponse)
async def analyze_stock(request: ModelAnalysisRequest, db: Session = Depends(get_db)):
    """使用模型分析股票
    
    Args:
        request: 分析请求
            - model_id: 模型ID
            - symbol: 股票代码
            
    Returns:
        分析结果
            - score: 评分 (0-10)
            - recommendation: 建议 (强烈买入/买入/卖出/强烈卖出)
            - details: 详细分析结果
    """
    try:
        # 获取模型
        model = db.query(AnalysisModel).filter(AnalysisModel.id == request.model_id).first()
        if not model:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {request.model_id} 的模型")
        
        if not model.is_active:
            raise HTTPException(status_code=400, detail="模型已禁用")
        
        # 执行分析
        result = await model_analysis_service.analyze(
            symbol=request.symbol,
            parameters=model.parameters,
            weights=model.weights
        )
        
        return ModelAnalysisResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
