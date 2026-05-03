#!/usr/bin/env python3
"""
地图距离/路径查询脚本 — 基于OSRM (OpenStreetMap Routing)
免费、免API Key、支持驾车/步行/骑行

用法：
  python3 query-distance.py <方式> <起点经度,纬度> <终点经度,纬度>
  
方式: driving | foot | cycling

示例：
  python3 query-distance.py driving 104.0611,30.6764 104.1040,30.6372
  # 春熙路→宽窄巷子 驾车

  python3 query-distance.py foot 104.0758,30.6340 104.0794,30.6328
  # 武侯祠→锦里 步行

坐标获取：
  - web_search "成都春熙路 经纬度"
  - 或使用高德地理编码API(需注册Key)
  - 或百度地图右键"有什么？"查看坐标

支持模式：
  driving  - 驾车（默认）
  foot     - 步行
  cycling  - 骑行
"""

import urllib.request, json, ssl, sys

ssl._create_default_https_context = ssl._create_unverified_context
HEADERS = {"User-Agent": "Mozilla/5.0"}

PROFILES = {
    "driving": "驾车", "foot": "步行", "cycling": "骑行"
}

def query_osrm(profile, from_coord, to_coord):
    """查询OSRM路由"""
    url = (f"https://router.project-osrm.org/route/v1/"
           f"{profile}/{from_coord};{to_coord}?overview=false&steps=true&alternatives=true")
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req, timeout=8)
        data = json.loads(resp.read().decode('utf-8'))
        return data, None
    except Exception as e:
        return None, f"OSRM查询失败: {type(e).__name__}: {e}"

def format_result(data, profile_name, from_coord, to_coord):
    lines = []
    routes = data.get('routes', [])
    if not routes:
        return "未找到路径"
    
    for i, r in enumerate(routes):
        dist_km = r['distance'] / 1000
        dur_min = r['duration'] / 60
        leg = r['legs'][0]
        steps = len(leg['steps'])
        label = "推荐" if i == 0 else f"备选{i+1}"
        lines.append(f"  🗺️ {label}路径 ({profile_name})")
        lines.append(f"     距离: {dist_km:.1f}km")
        lines.append(f"     耗时: {dur_min:.0f}分钟")
        lines.append(f"     途经: {steps}个路段")
        if i == 0 and steps > 0 and steps < 8:
            lines.append(f"     路线:")
            for s in leg['steps'][:5]:
                road = s.get('name', '无名路') or '无名路'
                s_dist = s['distance']
                s_dir = s.get('maneuver', {}).get('modifier', '直行')
                if s_dist > 0:
                    lines.append(f"       → 沿{road} {s_dist/1000:.1f}km" if s_dist > 500 
                                else f"       → 沿{road} {s_dist:.0f}m")
        lines.append("")
    return "\n".join(lines)

def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    
    profile = "driving"
    args = sys.argv[1:]
    
    if args[0] in PROFILE_KEYS:
        profile = args[0]
        args = args[1:]
    
    if len(args) < 2:
        print("❌ 请提供起点和终点坐标")
        print("示例: python3 query-distance.py driving 104.0611,30.6764 104.1040,30.6372")
        return
    
    from_coord, to_coord = args[0], args[1]
    profile_name = PROFILE_KEYS[profile]
    
    print(f"\n📍 路径查询: {profile_name}")
    print(f"   起点: {from_coord}")
    print(f"   终点: {to_coord}")
    
    data, err = query_osrm(profile, from_coord, to_coord)
    if data:
        print(format_result(data, profile_name, from_coord, to_coord))
    else:
        print(f"   ❌ {err}")

PROFILE_KEYS = {"driving": "驾车", "foot": "步行", "cycling": "骑行"}

if __name__ == "__main__":
    main()
