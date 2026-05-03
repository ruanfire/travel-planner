#!/usr/bin/env python3
"""
高德地图 API 查询脚本 — POI搜索 + 路径规划 + 天气 + 地理编码
用法：
  # 先设置环境变量（设一次就行）
  export AMAP_KEY=你的Key

  # 搜美食/景点
  python3 query-amap.py search 火锅 成都
  python3 query-amap.py search 景点 成都 --types 110000

  # 搜周边（XX附近有什么）
  python3 query-amap.py around 104.078643,30.657952 --radius 500 --types 050000

  # 驾车路线规划
  python3 query-amap.py route driving 104.078643,30.657952 104.049384,30.644600

  # 步行路线
  python3 query-amap.py route walking 104.049384,30.644600 104.047948,30.645800

  # 天气查询
  python3 query-amap.py weather 成都

  # 地址查坐标
  python3 query-amap.py geocode 成都春熙路

POI type编码（高德定义）：
  050000=餐饮 050100=中餐 050200=外国餐厅
  060000=购物 070000=生活服务
  080000=娱乐 110000=景点/景区
  120000=住宿 150000=交通设施

安装：export AMAP_KEY=你的Key
注册Key：https://lbs.amap.com/
"""

import os, sys, json, urllib.request, urllib.parse, ssl

ssl._create_default_https_context = ssl._create_unverified_context
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

AMAP_KEY = os.environ.get("AMAP_KEY")
if not AMAP_KEY:
    print("❌ 请设置环境变量: export AMAP_KEY=你的高德Key")
    print("   注册免费Key: https://lbs.amap.com/")
    sys.exit(1)

BASE_V3 = "https://restapi.amap.com/v3"
BASE_V5 = "https://restapi.amap.com/v5"

def api_get(url, params):
    """调用高德API"""
    params["key"] = AMAP_KEY
    qs = urllib.parse.urlencode(params)
    full_url = f"{url}?{qs}"
    req = urllib.request.Request(full_url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        return json.loads(resp.read().decode('utf-8'))
    except Exception as e:
        return {"status": "0", "info": str(e)}

def cmd_search(args):
    """POI文本搜索 — 搜美食/景点/住宿"""
    keywords = args.keywords
    city = args.city or ""
    types = args.types or ""
    offset = args.offset or 10
    
    params = {"keywords": keywords, "offset": offset, "extensions": "all"}
    if city: params["city"] = city
    if types: params["types"] = types
    
    data = api_get(f"{BASE_V3}/place/text", params)
    if data.get("status") != "1":
        print(f"❌ 搜索失败: {data.get('info', '')}")
        return
    
    pois = data.get("pois", [])
    # 判断类型决定显示图标
    if types in ["", "050000"]: icon = "🍽️"
    elif types == "110000": icon = "🏛️"
    elif types == "120000": icon = "🏠"
    else: icon = "📍"
    
    print(f"\n{icon} 【{keywords}】搜索结果 — 共 {data.get('count', 0)} 条 （显示前{min(offset, len(pois))}条）")
    if city: print(f"   城市: {city}")
    print()
    
    for p in pois[:offset]:
        ext = p.get("biz_ext", {})
        name = p.get("name", "?")
        address = p.get("address", "")
        rating = ext.get("rating", "-")
        cost = ext.get("cost", "-")
        location = p.get("location", "")
        tel = p.get("tel", "")
        
        line = f"  {icon} {name}"
        if rating != "-": line += f" | ⭐{rating}"
        if cost not in ["-", "", "[]"]: line += f" | 💰¥{cost}"
        print(line)
        if address: print(f"     📍 {address}")
        if tel: print(f"     📞 {tel}")
        if location: print(f"     🗺️ https://uri.amap.com/marker?position={location}")
        print()

def cmd_around(args):
    """周边搜索 — XX附近有什么"""
    location = args.location
    radius = args.radius or 1000
    types = args.types or "050000"
    offset = args.offset or 10
    
    params = {
        "location": location, "radius": radius,
        "types": types, "offset": offset, "extensions": "all"
    }
    
    data = api_get(f"{BASE_V3}/place/around", params)
    if data.get("status") != "1":
        print(f"❌ 周边搜索失败: {data.get('info', '')}")
        return
    
    pois = data.get("pois", [])
    print(f"\n📍 周边搜索 — 共 {data.get('count', 0)} 条 （半径{radius}m）")
    print()
    
    for p in pois[:offset]:
        ext = p.get("biz_ext", {})
        name = p.get("name", "?")
        distance = p.get("distance", "?")
        rating = ext.get("rating", "-")
        cost = ext.get("cost", "-")
        
        print(f"  🍽️ {name} | {distance}m | ⭐{rating} | ¥{cost}")

def cmd_route(args):
    """路径规划"""
    mode = args.mode or "driving"
    origin = args.origin
    destination = args.destination
    
    mode_names = {"driving": "驾车", "walking": "步行", "bicycling": "骑行"}
    mode_name = mode_names.get(mode, mode)
    
    params = {"origin": origin, "destination": destination}
    if mode == "bicycling":
        # 骑行用v5接口
        data = api_get(f"{BASE_V5}/direction/bicycling", params)
    else:
        data = api_get(f"{BASE_V3}/direction/{mode}", params)
    
    if data.get("status") != "1":
        print(f"❌ 路线规划失败: {data.get('info', '')}")
        return
    
    route = data.get("route", {})
    paths = route.get("paths", [])
    if not paths:
        print("   未找到路径")
        return
    
    p = paths[0]
    dist = float(p["distance"]) / 1000
    dur = int(p["duration"]) / 60
    tolls = p.get("tolls", 0)
    steps = p.get("steps", [])
    
    print(f"\n🚗 【{mode_name}】路径规划")
    print(f"   距离: {dist:.1f}km")
    print(f"   耗时: {dur:.0f}分钟")
    print(f"   花费: ¥{tolls}")
    if "traffic_lights" in p:
        print(f"   红绿灯: {p['traffic_lights']}个")
    print(f"   步骤: {len(steps)}个")
    print()
    for i, s in enumerate(steps[:5], 1):
        s_dist = float(s["distance"]) / 1000
        instr = s.get("instruction", "").replace("<", "").replace(">", "")
        print(f"   {i}. {instr} ({s_dist:.1f}km)")
        if s.get("assistant_action"):
            print(f"      → {s['assistant_action']}")
    if len(steps) > 5:
        print(f"      ... 还有{len(steps)-5}个步骤")

def cmd_weather(args):
    """天气查询"""
    city = args.city
    
    data = api_get(f"{BASE_V3}/weather/weatherInfo", {
        "city": city, "extensions": "all"
    })
    
    if data.get("status") != "1":
        print(f"❌ 天气查询失败: {data.get('info', '')}")
        return
    
    forecasts = data.get("forecasts", [])
    if not forecasts:
        print("   无预报数据")
        return
    
    f = forecasts[0]
    print(f"\n🌤️ {f['city']} 天气预报")
    print(f"   发布: {f.get('reportTime', '?')}")
    print()
    for c in (f.get("casts") or []):
        print(f"   📅 {c['date']} ({c['week']})")
        print(f"      {c['dayweather']} → {c['nightweather']}")
        print(f"      {c['nighttemp']}~{c['daytemp']}°C")
        print(f"      风力: {c['daywind']}~{c['nightwind']}")
        print()

def cmd_geocode(args):
    """地址→坐标"""
    address = args.address
    city = args.city or ""
    
    params = {"address": address}
    if city: params["city"] = city
    
    data = api_get(f"{BASE_V3}/geocode/geo", params)
    if data.get("status") != "1":
        print(f"❌ 地理编码失败: {data.get('info', '')}")
        return
    
    geocodes = data.get("geocodes", [])
    if not geocodes:
        print(f"   未找到 '{address}' 的坐标")
        return
    
    print(f"\n📍 地理编码: {address}")
    for g in geocodes:
        print(f"   {g['formatted_address']}")
        print(f"   坐标: {g['location']}")
        print(f"   级别: {g.get('level', '?')}")
        print()

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="高德地图API查询工具")
    sub = parser.add_subparsers(dest="command")
    
    # search
    p_search = sub.add_parser("search", help="POI搜索 (美食/景点/住宿)")
    p_search.add_argument("keywords", help="关键词")
    p_search.add_argument("city", nargs="?", default="", help="城市")
    p_search.add_argument("--types", default="", help="类型编码")
    p_search.add_argument("--offset", type=int, default=10, help="返回数量")
    
    # around
    p_around = sub.add_parser("around", help="周边搜索")
    p_around.add_argument("location", help="坐标 经度,纬度")
    p_around.add_argument("--radius", type=int, default=1000, help="半径(米)")
    p_around.add_argument("--types", default="050000", help="类型编码")
    p_around.add_argument("--offset", type=int, default=10)
    
    # route
    p_route = sub.add_parser("route", help="路径规划")
    p_route.add_argument("mode", choices=["driving", "walking", "bicycling"], help="出行方式")
    p_route.add_argument("origin", help="起点 经度,纬度")
    p_route.add_argument("destination", help="终点 经度,纬度")
    
    # weather
    p_weather = sub.add_parser("weather", help="天气查询")
    p_weather.add_argument("city", help="城市名")
    
    # geocode
    p_geo = sub.add_parser("geocode", help="地址→坐标")
    p_geo.add_argument("address", help="地址")
    p_geo.add_argument("city", nargs="?", default="", help="城市")
    
    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    {
        "search": cmd_search,
        "around": cmd_around,
        "route": cmd_route,
        "weather": cmd_weather,
        "geocode": cmd_geocode,
    }[args.command](args)
