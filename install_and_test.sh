#!/bin/bash

echo "=========================================="
echo "  安装长桥 SDK 并测试"
echo "=========================================="
echo ""

cd backend

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo ""
echo "安装依赖包..."
echo "----------------------------------------"
pip install --upgrade pip
pip install longport
pip install -r requirements.txt

echo ""
echo "=========================================="
echo "  依赖安装完成"
echo "=========================================="
echo ""

# 检查 longport 是否安装成功
echo "检查 longport SDK..."
python3 -c "import longport; print(f'✓ longport SDK 版本: {longport.__version__}')" 2>/dev/null

if [ $? -eq 0 ]; then
    echo "✓ longport SDK 安装成功"
else
    echo "✗ longport SDK 安装失败"
    exit 1
fi

echo ""
echo "=========================================="
echo "  开始测试 SDK 集成"
echo "=========================================="
echo ""

# 运行测试
python3 test_sdk.py

echo ""
echo "=========================================="
echo "  测试完成"
echo "=========================================="
