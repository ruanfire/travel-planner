# 🛠 工具映射表

## 全局工具映射

| 原 Prompt 工具名 | 类型 | Hermes 等价工具 | 降级方案 |
|:---|:---:|:---|:---|
| `bailianWebSearch` | 网络搜索 | `web_search` | — |
| `getCurrentDate` | 日期工具 | `date` 命令 / Python datetime | 手动问用户 |
| `getStationCodeOfCitys` | 铁路 MCP | `browser` 访问 12306.cn 查车站，或 `web_search` "XX站 车站代码" | 直接描述站名 |
| `getTickets` | 铁路 MCP | **① `browser` 访问 12306.cn → 余票查询（推荐）** | 安装 12306 MCP Server |
| | | ② `web_search` "XX到XX 高铁 时刻表" | 推荐用户上12306查实时 |
| `getInterlineTickets` | 铁路 MCP | `web_search` "XX到XX 中转" | 手动规划中转 |
| `getTrainRouteStations` | 铁路 MCP | `web_search` "G1234 经停站" | — |
| `searchFlightItineraries` | 航空 MCP | `web_search` "XX到XX 航班" | 推荐携程/飞常准 |
| `searchFlightsByDepArr` | 航空 MCP | `web_search` "XX到XX 航班时刻" | — |
| `flighthappinessIndex` | 航空 MCP | `web_search` "XX航班 准点率" | — |
| `mapsTextSearch` | 景点搜索 MCP | **🔥 高德API**: `python3 scripts/query-amap.py search 景点 成都 --types 110000` | 免费Key可用 |
| | | ① `web_search` "site:xiaohongshu.com 大理 景点"（小红书推荐） | — |
| | | ② `web_search` "小红书 大理旅游攻略" | — |
| | | ③ `web_search` "大理必去景点 马蜂窝" | — |
| `mapsGeo` | 地图 MCP | `web_search` "XX 经纬度" | 不需精确坐标 |
| `mapsSearchDetail` | 地图 MCP | `web_search` "XX景点 门票 开放时间" | — |
| `mapsDirectionDriving` | 导航 MCP | **🔥 OSRM**: `curl router.project-osrm.org/route/v1/driving/...` (免费免Key) | — |
| | | 或 `web_search` "XX到XX 驾车多久" | — ||
| `mapsDirectionWalking` | 导航 MCP | **OSRM**: `router.project-osrm.org/route/v1/foot/...` | 1km内步行约15min |
| `mapsDirectionTransitIntegrated` | 导航 MCP | `web_search` "XX到XX 公交" | — |
| `mapsDistance` | 导航 MCP | 粗略估算 | — |
| `mapsSchemaPersonalMap` | 路线图 MCP | 输出文字版路线清单 | 无法生成路线图 |
| `mapsAroundSearch` | 周边 MCP | **🔥 高德API**: `python3 scripts/query-amap.py around 104.078,30.657 --radius 500 --types 050000` | 免费Key可用 |
| | | ① `web_search` "site:xiaohongshu.com 大理 美食"（小红书推荐） | — |
| | | ② `web_search` "大众点评 大理美食" | — |
| `tqt15dayForecast` | 天气 MCP | **🔥 高德天气**: `python3 scripts/query-amap.py weather 成都` | 评分/人均数据 |
| | | **🔥 `curl wttr.in/城市?format=j1`** (免费免Key，推荐) | — |
| | | `browser` 访问 weather.com.cn/weather/城市代码 | — |
| `tqt24hourForecast` | 天气 MCP | `web_search` "XX 逐小时天气" | — |
| `tqtCurrentAirQuality` | 天气 MCP | `web_search` "XX 空气质量" | — |
| `tqtWeatherWarnings` | 天气 MCP | `web_search` "XX 天气预警" | — |

## 新增数据源

| 数据源 | 搜索方式 | 适合场景 | 特点 |
|:---|:---|:---|:---|
| 🔥 **高德地图API** | `python3 scripts/query-amap.py search/around/route/weather/geocode` | 美食/景点/住宿/路径/天气/坐标 | **结构化数据、评分、人均、路线指引** |
| 📕 **小红书** | `web_search "site:xiaohongshu.com 关键词"` | 景点/美食/民宿/小众 | 真实用户推荐、避坑、实拍 |
| 🌐 **12306.cn** | `browser` 访问并交互操作 | 车次查询、余票查询 | 官方数据，最准确 |
| 🗺️ **高德/百度地图** | `web_search "XX 附近 XX"` | 位置、距离、周边 | POI信息准确 |
| 🏨 **携程/美团** | `web_search "XX 酒店 携程"` | 住宿比价、评价 | 有实时价格 |

## 降级优先级

```
有专用 MCP → 用 MCP（实时精准）
无 MCP → browser 访问官网交互（12306.cn 等）
无 browser → web_search 结构化搜索
搜不到 → 基于通用知识+经验推荐（标注"仅供参考"）
```

## 各 AI 平台工具对照

| AI平台 | web_search 等价物 | browser 等价物 | MCP 支持 |
|:---|:---|:---|:---:|
| Claude | `web_preview` / 网页访问 | ✅ 内建 | ❌ 原生不支持 |
| ChatGPT | `web_search` / Bing | ✅ 内建 | ❌ 原生不支持 |
| Gemini | Google 搜索 | ✅ 内建 | ❌ 原生不支持 |
| DeepSeek | `web_search` | ❌ | ❌ 原生不支持 |
| Hermes Agent | `web_search` | ✅ `browser` | ✅ 原生支持 |
| Cherry Studio | — | — | ✅ 原生 MCP 生态 |
| Open WebUI | — | — | ✅ 原生 MCP 生态 |
