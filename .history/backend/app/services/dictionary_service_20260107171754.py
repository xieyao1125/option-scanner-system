"""
字典服务 - 提供字典数据查询和缓存功能
"""
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from app.models.dictionary import Dictionary
from app.core.logger import logger


class DictionaryService:
    """字典服务类"""
    
    def __init__(self):
        self._cache: Dict[str, Dict[int, Dictionary]] = {}
        self._cache_loaded = False
    
    def load_cache(self, db: Session):
        """加载所有字典数据到缓存
        
        Args:
            db: 数据库会话
        """
        try:
            dictionaries = db.query(Dictionary).filter(Dictionary.is_active == True).all()
            
            self._cache.clear()
            for dictionary in dictionaries:
                if dictionary.category not in self._cache:
                    self._cache[dictionary.category] = {}
                self._cache[dictionary.category][dictionary.code] = dictionary
            
            self._cache_loaded = True
            logger.info(f"✓ 字典缓存加载完成: {len(dictionaries)} 条记录")
            
        except Exception as e:
            logger.error(f"加载字典缓存失败: {e}")
            self._cache_loaded = False
    
    def get_name(self, category: str, code: int, db: Optional[Session] = None) -> Optional[str]:
        """获取字典名称
        
        Args:
            category: 字典类别
            code: 代码
            db: 数据库会话（可选，如果缓存未加载则需要）
            
        Returns:
            名称，如果未找到返回 None
        """
        # 尝试从缓存获取
        if self._cache_loaded and category in self._cache:
            dictionary = self._cache[category].get(code)
            if dictionary:
                return dictionary.name
        
        # 如果缓存未命中且提供了数据库会话，从数据库查询
        if db:
            try:
                dictionary = db.query(Dictionary).filter(
                    Dictionary.category == category,
                    Dictionary.code == code,
                    Dictionary.is_active == True
                ).first()
                
                if dictionary:
                    return dictionary.name
            except Exception as e:
                logger.error(f"查询字典失败: {e}")
        
        return None
    
    def get_description(self, category: str, code: int, db: Optional[Session] = None) -> Optional[str]:
        """获取字典描述
        
        Args:
            category: 字典类别
            code: 代码
            db: 数据库会话（可选）
            
        Returns:
            描述，如果未找到返回 None
        """
        # 尝试从缓存获取
        if self._cache_loaded and category in self._cache:
            dictionary = self._cache[category].get(code)
            if dictionary:
                return dictionary.description
        
        # 从数据库查询
        if db:
            try:
                dictionary = db.query(Dictionary).filter(
                    Dictionary.category == category,
                    Dictionary.code == code,
                    Dictionary.is_active == True
                ).first()
                
                if dictionary:
                    return dictionary.description
            except Exception as e:
                logger.error(f"查询字典失败: {e}")
        
        return None
    
    def get_dictionary(self, category: str, code: int, db: Optional[Session] = None) -> Optional[Dictionary]:
        """获取完整的字典对象
        
        Args:
            category: 字典类别
            code: 代码
            db: 数据库会话（可选）
            
        Returns:
            字典对象，如果未找到返回 None
        """
        # 尝试从缓存获取
        if self._cache_loaded and category in self._cache:
            dictionary = self._cache[category].get(code)
            if dictionary:
                return dictionary
        
        # 从数据库查询
        if db:
            try:
                dictionary = db.query(Dictionary).filter(
                    Dictionary.category == category,
                    Dictionary.code == code,
                    Dictionary.is_active == True
                ).first()
                
                return dictionary
            except Exception as e:
                logger.error(f"查询字典失败: {e}")
        
        return None
    
    def get_category(self, category: str, db: Optional[Session] = None) -> List[Dictionary]:
        """获取指定类别的所有字典数据
        
        Args:
            category: 字典类别
            db: 数据库会话（可选）
            
        Returns:
            字典列表
        """
        # 尝试从缓存获取
        if self._cache_loaded and category in self._cache:
            return list(self._cache[category].values())
        
        # 从数据库查询
        if db:
            try:
                dictionaries = db.query(Dictionary).filter(
                    Dictionary.category == category,
                    Dictionary.is_active == True
                ).order_by(Dictionary.sort_order, Dictionary.code).all()
                
                return dictionaries
            except Exception as e:
                logger.error(f"查询字典类别失败: {e}")
        
        return []
    
    def batch_get_names(self, lookups: List[tuple], db: Optional[Session] = None) -> Dict[tuple, str]:
        """批量获取字典名称
        
        Args:
            lookups: 查询列表，格式: [(category, code), ...]
            db: 数据库会话（可选）
            
        Returns:
            字典映射: {(category, code): name}
        """
        results = {}
        
        for category, code in lookups:
            name = self.get_name(category, code, db)
            if name:
                results[(category, code)] = name
        
        return results
    
    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
        self._cache_loaded = False
        logger.info("字典缓存已清空")
    
    def is_cache_loaded(self) -> bool:
        """检查缓存是否已加载"""
        return self._cache_loaded
    
    def get_cache_stats(self) -> Dict:
        """获取缓存统计信息"""
        stats = {
            "loaded": self._cache_loaded,
            "categories": len(self._cache),
            "total_items": sum(len(items) for items in self._cache.values())
        }
        
        if self._cache_loaded:
            stats["category_counts"] = {
                category: len(items)
                for category, items in self._cache.items()
            }
        
        return stats


# 全局字典服务实例
dictionary_service = DictionaryService()
