# 🧳 Travel Planner — 旅行规划助手

一站式旅行规划工具，支持铁路/航空、美食景点搜索、路径规划、天气查询，无需任何付费API。

## ✨ 功能

| 模块 | 功能 | 数据源 |
|:---|:---|:---|
| 🚄 交通查询 | 高铁余票实时查询（商务座/一等座/二等座） | 12306 官方API |
| 🗺️ 景点规划 | POI搜索 + 评分 + 地址 + 电话 + 坐标 | 高德地图API / 知识库 |
| 🍜 美食推荐 | 评分 + 人均消费 + 地址 + 电话 | 高德地图API / 知识库 |
| 🚗 路径规划 | 驾车/步行/骑行路线 + 距离 + 时间 | 高德地图API / OSRM |
| 🌤️ 天气查询 | 实时天气 + 3天预报 | wttr.in / 高德天气 |
| 💰 预算分析 | 自动汇总费用 + 优化建议 | 综合计算 |

## 🚀 快速开始

```bash
# 1. 克隆仓库
git clone https://github.com/你的用户名/travel-planner.git
cd travel-planner

# 2. 设置高德地图API Key（可选，注册免费）
cp .env.example .env
# 编辑 .env 填入你的 Key，或直接：
export AMAP_KEY=你的Key

# 3. 开始使用！
python3 scripts/query-12306.py 2026-05-04 西安北 成都东
python3 scripts/query-weather.py 成都
python3 scripts/query-amap.py search 火锅 成都
python3 scripts/query-amap.py route driving 104.078,30.657 104.049,30.644
```

## 🧰 脚本速览

```bash
# 高铁余票查询
python3 scripts/query-12306.py <日期> <出发站> <到达站>
# 示例：python3 scripts/query-12306.py 2026-06-19 北京西 大理

# 天气查询
python3 scripts/query-weather.py <城市>
# 示例：python3 scripts/query-weather.py 成都

# 高德地图全能查询（需配置AMAP_KEY）
python3 scripts/query-amap.py search <关键词> <城市>     # POI搜索
python3 scripts/query-amap.py around <坐标>              # 周边搜索
python3 scripts/query-amap.py route <方式> <起点> <终点> # 路径规划
python3 scripts/query-amap.py weather <城市>             # 天气查询
python3 scripts/query-amap.py geocode <地址>             # 地址→坐标

# 地图路由（免费免Key，OSRM）
python3 scripts/query-distance.py <方式> <起点> <终点>
```

## 🔑 API Key 说明

| 数据源 | 是否需要Key | 费用 | 获取方式 |
|:---|:---:|:---:|:---|
| 12306 | ❌ 免费 | 免费 | 内置，无需配置 |
| wttr.in（天气） | ❌ 免费 | 免费 | 内置，无需配置 |
| OSRM（地图路由） | ❌ 免费 | 免费 | 内置，无需配置 |
| 高德地图API（增强功能） | ✅ 需要Key | 免费（个人开发者） | [注册](https://lbs.amap.com/) |

> 不配置高德Key也能用，会降级为知识库推荐 + OSRM路由。

## 📁 项目结构

```
travel-planner/
├── SKILL.md                    # 核心工作流（10步流程）
├── scripts/
│   ├── query-12306.py          # 12306 余票查询
│   ├── query-weather.py        # 天气查询
│   ├── query-distance.py       # 地图路由（OSRM）
│   └── query-amap.py           # 高德API全能查询
├── references/
│   ├── tool-mapping.md         # 工具映射表
│   ├── format-templates.md     # 展示格式模板
│   ├── common-stations.md      # 车站代码速查
│   └── amap-setup.md           # 高德API配置指南
└── .env.example                # 环境变量模板
```

## 📝 License

MIT
