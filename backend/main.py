from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timedelta
import random
import pytz
from typing import List, Dict, Any

app = FastAPI(title="TradingView UDF Data Feed")

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue 开发服务器地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加请求日志中间件
@app.middleware("http")
async def log_requests(request, call_next):
    print(f"{request.method} {request.url}")
    response = await call_next(request)
    return response

# 生成模拟 K 线数据
def generate_kline_data(start_date: datetime, end_date: datetime, resolution: str) -> Dict[str, List]:
    """生成模拟 K 线数据"""
    data = {
        "t": [],  # 时间戳
        "o": [],  # 开盘价
        "h": [],  # 最高价
        "l": [],  # 最低价
        "c": [],  # 收盘价
        "v": [],  # 成交量
    }
    
    current = start_date
    last_close = 100.0
    
    while current <= end_date:
        timestamp = int(current.timestamp())
        data["t"].append(timestamp)
        
        # 生成随机价格
        change = (random.random() - 0.5) * 5
        open_price = last_close
        close_price = open_price + change
        high_price = max(open_price, close_price) + random.random() * 2
        low_price = min(open_price, close_price) - random.random() * 2
        
        data["o"].append(round(open_price, 2))
        data["h"].append(round(high_price, 2))
        data["l"].append(round(low_price, 2))
        data["c"].append(round(close_price, 2))
        data["v"].append(random.randint(500000, 1500000))
        
        last_close = close_price
        
        # 根据时间间隔增加日期
        if resolution == "1":
            current += timedelta(hours=1)
        elif resolution == "5":
            current += timedelta(hours=5)
        elif resolution == "15":
            current += timedelta(hours=15)
        elif resolution == "30":
            current += timedelta(hours=30)
        elif resolution == "60":
            current += timedelta(hours=1)
        elif resolution == "D" or resolution == "1D":
            current += timedelta(days=1)
        elif resolution == "W" or resolution == "1W":
            current += timedelta(weeks=1)
        elif resolution == "M" or resolution == "1M":
            current += timedelta(days=30)
        else:
            # 默认按天增加
            current += timedelta(days=1)
    
    return data

# UDF 端点实现
@app.get("/config")
async def get_config():
    """返回图表配置"""
    return {
        "supported_resolutions": ["1", "5", "15", "30", "60", "D", "W", "M"],
        "supports_group_request": True,
        "supports_marks": False,
        "supports_search": True,
        "supports_time": True
    }

@app.get("/symbols")
async def get_symbol_info(symbol: str = Query(...)):
    """返回单个符号信息"""
    return {
        "name": symbol,
        "full_name": symbol,
        "description": f"{symbol} Stock",
        "exchange": "MOCK",
        "listed_exchange": "MOCK",
        "type": "stock",
        "currency": "USD",
        "session": "24x7",
        "timezone": "Asia/Shanghai",
        "ticker": symbol,
        "minmov": 1,
        "pricescale": 100,
        "has_intraday": True,
        "has_daily": True,
        "has_weekly": True,
        "has_monthly": True,
        "supported_resolutions": ["1", "5", "15", "30", "60", "D", "W", "M"],
        "volume_precision": 0,
        "data_status": "streaming"
    }

@app.get("/symbol_info")
async def get_symbols_info(group: str = Query(...)):
    """返回一组符号信息"""
    # 根据 UDF 规范返回数据
    symbol_data = {
        "symbol": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "EUR/USD", "GBP/USD", "USD/JPY"],
        "name": ["Apple Inc", "Alphabet Inc", "Microsoft Corp", "Amazon.com Inc", "Tesla Inc", "EUR/USD", "GBP/USD", "USD/JPY"],
        "full_name": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "EURUSD", "GBPUSD", "USDJPY"],
        "description": ["Apple Inc", "Alphabet Inc", "Microsoft Corp", "Amazon.com Inc", "Tesla Inc", "Euro to US Dollar", "British Pound to US Dollar", "US Dollar to Japanese Yen"],
        "exchange": ["NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "FOREX", "FOREX", "FOREX"],
        "listed_exchange": ["NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "NASDAQ", "FOREX", "FOREX", "FOREX"],
        "type": ["stock", "stock", "stock", "stock", "stock", "forex", "forex", "forex"],
        "currency": ["USD", "USD", "USD", "USD", "USD", "USD", "USD", "JPY"],
        "session": ["24x7", "24x7", "24x7", "24x7", "24x7", "24x7", "24x7", "24x7"],
        "timezone": ["Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai", "Asia/Shanghai"],
        "ticker": ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "EURUSD", "GBPUSD", "USDJPY"],
        "minmov": [1, 1, 1, 1, 1, 0.00001, 0.00001, 0.001],
        "pricescale": [100, 100, 100, 100, 100, 100000, 100000, 1000],
        "has_intraday": [True, True, True, True, True, True, True, True],
        "has_daily": [True, True, True, True, True, True, True, True],
        "has_weekly": [True, True, True, True, True, True, True, True],
        "has_monthly": [True, True, True, True, True, True, True, True],
        "supported_resolutions": [["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"], ["1", "5", "15", "30", "60", "D", "W", "M"]],
        "volume_precision": [0, 0, 0, 0, 0, 0, 0, 0],
        "data_status": ["streaming", "streaming", "streaming", "streaming", "streaming", "streaming", "streaming", "streaming"]
    }
    
    # 根据组过滤符号
    if group == "NYSE" or group == "NASDAQ" or group == "AMEX":
        filtered_indexes = [0, 1, 2, 3, 4]  # 只返回股票
    elif group == "FOREX":
        filtered_indexes = [5, 6, 7]  # 只返回外汇
    else:
        filtered_indexes = [0, 1, 2, 3, 4, 5, 6, 7]  # 返回所有
    
    # 过滤数据
    filtered_data = {}
    for key in symbol_data:
        filtered_data[key] = [symbol_data[key][i] for i in filtered_indexes]
    
    return filtered_data

@app.get("/history")
async def get_history(
    symbol: str = Query(...),
    from_: int = Query(..., alias="from"),
    to: int = Query(...),
    resolution: str = Query(...)
):
    """返回历史 K 线数据"""
    end_date = datetime.fromtimestamp(to)
    start_date = datetime.fromtimestamp(from_)
    
    # 如果时间范围太大，限制为最近30天
    if (end_date - start_date).days > 30:
        start_date = end_date - timedelta(days=30)
    
    data = generate_kline_data(start_date, end_date, resolution)
    
    return {
        "s": "ok",
        "t": data["t"],
        "o": data["o"],
        "h": data["h"],
        "l": data["l"],
        "c": data["c"],
        "v": data["v"]
    }

@app.get("/search")
async def search_symbols(
    query: str = Query(...),
    limit: int = Query(10)
):
    """搜索符号"""
    all_symbols = [
        {"symbol": "AAPL", "full_name": "Apple Inc", "description": "Apple Inc", "type": "stock", "exchange": "NASDAQ", "ticker": "AAPL"},
        {"symbol": "GOOGL", "full_name": "Alphabet Inc", "description": "Alphabet Inc", "type": "stock", "exchange": "NASDAQ", "ticker": "GOOGL"},
        {"symbol": "MSFT", "full_name": "Microsoft Corp", "description": "Microsoft Corp", "type": "stock", "exchange": "NASDAQ", "ticker": "MSFT"},
        {"symbol": "AMZN", "full_name": "Amazon.com Inc", "description": "Amazon.com Inc", "type": "stock", "exchange": "NASDAQ", "ticker": "AMZN"},
        {"symbol": "TSLA", "full_name": "Tesla Inc", "description": "Tesla Inc", "type": "stock", "exchange": "NASDAQ", "ticker": "TSLA"},
        {"symbol": "BTC", "full_name": "Bitcoin/USD", "description": "Bitcoin to US Dollar", "type": "crypto", "exchange": "BINANCE", "ticker": "BTCUSD"},
        {"symbol": "ETH", "full_name": "Ethereum/USD", "description": "Ethereum to US Dollar", "type": "crypto", "exchange": "BINANCE", "ticker": "ETHUSD"},
        {"symbol": "000001", "full_name": "平安银行", "description": "平安银行", "type": "stock", "exchange": "SZSE", "ticker": "000001"},
        {"symbol": "000002", "full_name": "万科A", "description": "万科A", "type": "stock", "exchange": "SZSE", "ticker": "000002"},
        {"symbol": "600000", "full_name": "浦发银行", "description": "浦发银行", "type": "stock", "exchange": "SSE", "ticker": "600000"}
    ]
    
    filtered = [s for s in all_symbols if query.lower() in s["symbol"].lower() or query.lower() in s["full_name"].lower()]
    
    return filtered[:limit]

@app.get("/time")
async def get_server_time():
    """返回服务器时间"""
    return int(datetime.now(pytz.UTC).timestamp())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
