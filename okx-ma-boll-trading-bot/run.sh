#!/bin/bash
# 启动脚本

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "Python3 未安装，请先安装Python3"
    exit 1
fi

# 检查依赖
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "安装依赖..."
pip install -r requirements.txt

# 检查环境变量
if [ -z "$OKX_API_KEY" ] || [ -z "$OKX_API_SECRET" ] || [ -z "$OKX_API_PASSPHRASE" ]; then
    echo "警告: 未设置OKX API环境变量"
    echo "请设置: OKX_API_KEY, OKX_API_SECRET, OKX_API_PASSPHRASE"
    echo "或创建 .env 文件"
fi

# 运行程序
echo "启动交易机器人..."
python main.py
