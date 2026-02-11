from fastapi import APIRouter
from app.api.v1.endpoints import stocks, options, config, watchlist, dictionaries, analysis_models, strategies

api_router = APIRouter()

api_router.include_router(stocks.router, prefix="/stocks", tags=["stocks"])
api_router.include_router(options.router, prefix="/options", tags=["options"])
api_router.include_router(config.router, prefix="/config", tags=["config"])
api_router.include_router(watchlist.router, prefix="/watchlist", tags=["watchlist"])
api_router.include_router(dictionaries.router, prefix="/dictionaries", tags=["dictionaries"])
api_router.include_router(analysis_models.router, prefix="/analysis-models", tags=["analysis-models"])
api_router.include_router(strategies.router, tags=["strategies"])
