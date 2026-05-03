# 📌 高德地图 API 配置说明

## 获取 Key

1. 注册高德开放平台：https://lbs.amap.com/
2. 创建应用 → 添加 **「Web服务API」** 服务
3. 复制 Key

## 设置环境变量

```bash
# Linux / macOS (加到 ~/.bashrc 持久化)
export AMAP_KEY=你的Key
source ~/.bashrc

# Windows (CMD)
set AMAP_KEY=你的Key

# Windows (PowerShell)
$env:AMAP_KEY="你的Key"
```

## 使用

```bash
# 搜美食
python3 scripts/query-amap.py search 火锅 成都

# 搜景点
python3 scripts/query-amap.py search 武侯祠 成都 --types 110000

# 驾车规划
python3 scripts/query-amap.py route driving 104.078,30.657 104.049,30.644

# 天气
python3 scripts/query-amap.py weather 成都
```

## 注意

⚠️ AMAP_KEY 通过环境变量读取，**不硬编码在代码中**。发布到 GitHub 时无泄露风险。
