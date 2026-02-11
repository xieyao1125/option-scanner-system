"""
字典数据 API 端点
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.dictionary import Dictionary
from app.schemas.dictionary import (
    DictionaryCreate,
    DictionaryUpdate,
    DictionaryResponse,
    DictionaryQuery
)

router = APIRouter()


@router.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    """获取所有字典类别
    
    Returns:
        字典类别列表
    """
    try:
        categories = db.query(Dictionary.category).distinct().all()
        return [cat[0] for cat in categories]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取字典类别失败: {str(e)}")


@router.get("/", response_model=List[DictionaryResponse])
def get_dictionaries(
    category: Optional[str] = Query(None, description="字典类别"),
    code: Optional[int] = Query(None, description="代码/ID"),
    name: Optional[str] = Query(None, description="名称（模糊查询）"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    db: Session = Depends(get_db)
):
    """查询字典数据
    
    Args:
        category: 字典类别（如 TradeStatus, Period, CalcIndex 等）
        code: 代码/ID
        name: 名称（支持模糊查询）
        is_active: 是否启用
        skip: 跳过记录数
        limit: 返回记录数
        
    Returns:
        字典数据列表
    """
    try:
        query = db.query(Dictionary)
        
        # 按条件过滤
        if category:
            query = query.filter(Dictionary.category == category)
        if code is not None:
            query = query.filter(Dictionary.code == code)
        if name:
            query = query.filter(Dictionary.name.like(f"%{name}%"))
        if is_active is not None:
            query = query.filter(Dictionary.is_active == is_active)
        
        # 排序
        query = query.order_by(Dictionary.category, Dictionary.sort_order, Dictionary.code)
        
        # 分页
        dictionaries = query.offset(skip).limit(limit).all()
        
        return dictionaries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询字典数据失败: {str(e)}")


@router.get("/category/{category}", response_model=List[DictionaryResponse])
def get_dictionaries_by_category(
    category: str,
    is_active: Optional[bool] = Query(None, description="是否启用"),
    db: Session = Depends(get_db)
):
    """获取指定类别的所有字典数据
    
    Args:
        category: 字典类别
        is_active: 是否启用
        
    Returns:
        字典数据列表
    """
    try:
        query = db.query(Dictionary).filter(Dictionary.category == category)
        
        if is_active is not None:
            query = query.filter(Dictionary.is_active == is_active)
        
        dictionaries = query.order_by(Dictionary.sort_order, Dictionary.code).all()
        
        if not dictionaries:
            raise HTTPException(
                status_code=404,
                detail=f"未找到类别为 {category} 的字典数据"
            )
        
        return dictionaries
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取字典数据失败: {str(e)}")


@router.get("/{category}/{code}", response_model=DictionaryResponse)
def get_dictionary_by_code(
    category: str,
    code: int,
    db: Session = Depends(get_db)
):
    """根据类别和代码获取字典数据
    
    Args:
        category: 字典类别
        code: 代码/ID
        
    Returns:
        字典数据
    """
    try:
        dictionary = db.query(Dictionary).filter(
            Dictionary.category == category,
            Dictionary.code == code
        ).first()
        
        if not dictionary:
            raise HTTPException(
                status_code=404,
                detail=f"未找到字典数据: category={category}, code={code}"
            )
        
        return dictionary
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取字典数据失败: {str(e)}")


@router.post("/", response_model=DictionaryResponse)
def create_dictionary(
    dictionary: DictionaryCreate,
    db: Session = Depends(get_db)
):
    """创建字典数据
    
    Args:
        dictionary: 字典数据
        
    Returns:
        创建的字典数据
    """
    try:
        # 检查是否已存在
        existing = db.query(Dictionary).filter(
            Dictionary.category == dictionary.category,
            Dictionary.code == dictionary.code
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"字典数据已存在: category={dictionary.category}, code={dictionary.code}"
            )
        
        # 创建新记录
        db_dictionary = Dictionary(**dictionary.dict())
        db.add(db_dictionary)
        db.commit()
        db.refresh(db_dictionary)
        
        return db_dictionary
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建字典数据失败: {str(e)}")


@router.put("/{dictionary_id}", response_model=DictionaryResponse)
def update_dictionary(
    dictionary_id: int,
    dictionary: DictionaryUpdate,
    db: Session = Depends(get_db)
):
    """更新字典数据
    
    Args:
        dictionary_id: 字典ID
        dictionary: 更新的字典数据
        
    Returns:
        更新后的字典数据
    """
    try:
        db_dictionary = db.query(Dictionary).filter(Dictionary.id == dictionary_id).first()
        
        if not db_dictionary:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {dictionary_id} 的字典数据")
        
        # 更新字段
        update_data = dictionary.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_dictionary, field, value)
        
        db.commit()
        db.refresh(db_dictionary)
        
        return db_dictionary
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新字典数据失败: {str(e)}")


@router.delete("/{dictionary_id}")
def delete_dictionary(
    dictionary_id: int,
    db: Session = Depends(get_db)
):
    """删除字典数据
    
    Args:
        dictionary_id: 字典ID
        
    Returns:
        删除结果
    """
    try:
        db_dictionary = db.query(Dictionary).filter(Dictionary.id == dictionary_id).first()
        
        if not db_dictionary:
            raise HTTPException(status_code=404, detail=f"未找到ID为 {dictionary_id} 的字典数据")
        
        db.delete(db_dictionary)
        db.commit()
        
        return {"message": f"成功删除字典数据: {db_dictionary.category}/{db_dictionary.code}"}
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除字典数据失败: {str(e)}")


@router.get("/lookup/{category}/{code}/name")
def lookup_name(
    category: str,
    code: int,
    db: Session = Depends(get_db)
):
    """根据类别和代码查找名称（快速查询）
    
    Args:
        category: 字典类别
        code: 代码/ID
        
    Returns:
        名称
    """
    try:
        dictionary = db.query(Dictionary).filter(
            Dictionary.category == category,
            Dictionary.code == code
        ).first()
        
        if not dictionary:
            return {"name": None, "description": None}
        
        return {
            "name": dictionary.name,
            "description": dictionary.description
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.post("/batch-lookup")
def batch_lookup(
    lookups: List[dict],
    db: Session = Depends(get_db)
):
    """批量查询字典数据
    
    Args:
        lookups: 查询列表，格式: [{"category": "TradeStatus", "code": 0}, ...]
        
    Returns:
        字典数据列表
    """
    try:
        results = []
        
        for lookup in lookups:
            category = lookup.get("category")
            code = lookup.get("code")
            
            if not category or code is None:
                results.append(None)
                continue
            
            dictionary = db.query(Dictionary).filter(
                Dictionary.category == category,
                Dictionary.code == code
            ).first()
            
            if dictionary:
                results.append({
                    "category": dictionary.category,
                    "code": dictionary.code,
                    "name": dictionary.name,
                    "description": dictionary.description
                })
            else:
                results.append(None)
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量查询失败: {str(e)}")
