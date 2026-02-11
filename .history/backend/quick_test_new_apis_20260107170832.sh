#!/bin/bash

# 快速测试新增的三个 API 接口
# 确保后端服务已启动

BASE_URL="http://localhost:8000/api/v1/stocks"

echo "======================================"
echo "测试新增的 Longbridge API 接口"
echo "======================================"
echo ""

# 测试 1: 获取标的计算指标
echo "测试 1: 获取标的计算指标"
echo "--------------------------------------"
curl -X POST "${BASE_URL}/calc-indicators" \
  -H "Content-Type: application/json" \
  -d '{
    "symbols": ["700.HK", "AAPL.US"],
    "calc_index": [1, 2, 3, 4, 5, 6, 13, 14]
  }' | python3 -m json.tool
echo ""
echo ""

# 测试 2: 获取标的 K 线
echo "测试 2: 获取标的 K 线"
echo "--------------------------------------"
curl "${BASE_URL}/700.HK/candlesticks?period=day&count=5" | python3 -m json.tool
echo ""
echo ""

# 测试 3: 获取标的当日资金分布
echo "测试 3: 获取标的当日资金分布"
echo "--------------------------------------"
curl "${BASE_URL}/700.HK/capital-distribution" | python3 -m json.tool
echo ""
echo ""

echo "======================================"
echo "测试完成"
echo "======================================"
