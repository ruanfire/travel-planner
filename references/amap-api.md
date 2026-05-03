# 高德开放平台 API 参考文档

> 注册地址：https://lbs.amap.com/
> 需注册个人开发者账号，免费（每日数万次调用额度）
> API Key 通过环境变量 `AMAP_KEY` 传入脚本，不硬编码

---

## 路径规划 API

### 驾车 (v3)
```
GET https://restapi.amap.com/v3/direction/driving
  ?key={key}
  &origin={经度},{纬度}
  &destination={经度},{纬度}
  &strategy=0
```
返回：距离、耗时、红绿灯数、步骤级路线指引、路名、收费

### 步行 (v3)
```
GET https://restapi.amap.com/v3/direction/walking
  ?key={key}
  &origin={经度},{纬度}
  &destination={经度},{纬度}
```

### 骑行 (v5)
```
GET https://restapi.amap.com/v5/direction/bicycling
  ?key={key}
  &origin={经度},{纬度}
  &destination={经度},{纬度}
```

### 公交 (v5)
```
GET https://restapi.amap.com/v5/direction/transit/integrated
  ?key={key}
  &origin={经度},{纬度}
  &destination={经度},{纬度}
  &city1=城市adcode
  &city2=城市adcode
```

---

## POI搜索 API

### 文本搜索 (v3)
```
GET https://restapi.amap.com/v3/place/text
  ?key={key}
  &keywords=火锅
  &types=050000
  &city=成都
  &offset=10
  &extensions=all
```

**类型编码对照表**：
| 编码 | 分类 | 细分 |
|:---:|:---|:---|
| 050000 | 餐饮 | 050100=中餐, 050200=外国餐厅, 050300=快餐厅 |
| 060000 | 购物 | — |
| 070000 | 生活服务 | — |
| 080000 | 娱乐 | — |
| 110000 | 景点/景区 | 含公园、博物馆、名胜古迹 |
| 120000 | 住宿 | 酒店、民宿 |
| 150000 | 交通设施 | 机场、火车站 |

### 周边搜索 (v3)
```
GET https://restapi.amap.com/v3/place/around
  ?key={key}
  &location={经度},{纬度}
  &radius=1000
  &types=050000
  &offset=10
```

### POI详情 (v5)
```
GET https://restapi.amap.com/v5/place/detail
  ?key={key}
  &id={POI_ID}
```

---

## 天气查询 API

```
GET https://restapi.amap.com/v3/weather/weatherInfo
  ?key={key}
  &city={城市名或adcode}
  &extensions=all
```

返回：当天+未来3天预报，含天气、温度、风力

---

## 地理编码 API

### 地址→坐标
```
GET https://restapi.amap.com/v3/geocode/geo
  ?key={key}
  &address=成都春熙路
  &city=成都
```

### 坐标→地址（逆地理）
```
GET https://restapi.amap.com/v3/geocode/regeo
  ?key={key}
  &location=104.078643,30.657952
```

---

## 常用查询脚本

本 skill 提供 `scripts/query-amap.py` 封装以上所有 API：
```bash
export AMAP_KEY=你的Key

# POI搜索
python3 scripts/query-amap.py search 火锅 成都
python3 scripts/query-amap.py search 景点 成都 --types 110000

# 周边搜索
python3 scripts/query-amap.py around 104.078,30.657 --radius 500

# 路径规划
python3 scripts/query-amap.py route driving 104.078,30.657 104.049,30.644

# 天气
python3 scripts/query-amap.py weather 成都

# 地理编码
python3 scripts/query-amap.py geocode 成都春熙路
```
