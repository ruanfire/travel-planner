#!/usr/bin/env python3
"""
天气查询辅助脚本
用法：
  python3 query-weather.py <城市名>
  示例：python3 query-weather.py 成都

数据来源（按优先级）：
  ① wttr.in — 免费、免API Key、JSON输出、实时3天预报（推荐）
  ② weather.com.cn — 中文7天预报
  ③ 历史气候数据（降级）
"""

import urllib.request, json, ssl, re, sys

ssl._create_default_https_context = ssl._create_unverified_context

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

# weather.com.cn 城市代码
CITY_CODES = {
    "北京": "101010100", "上海": "101020100",
    "广州": "101280101", "深圳": "101280601",
    "成都": "101270101", "重庆": "101040100",
    "西安": "101110101", "大理": "101290201",
    "杭州": "101210101", "武汉": "101200101",
    "南京": "101190101", "长沙": "101250101",
    "昆明": "101290101", "贵阳": "101260101",
    "兰州": "101160101", "郑州": "101180101",
}

def get_weather_wttr(city):
    """从 wttr.in 获取实时天气"""
    try:
        url = f"https://wttr.in/{urllib.request.quote(city)}?format=j1&lang=zh"
        req = urllib.request.Request(url, headers=HEADERS)
        resp = urllib.request.urlopen(req, timeout=8)
        data = json.loads(resp.read().decode('utf-8'))
        return data, None
    except Exception as e:
        return None, f"wttr.in失败: {type(e).__name__}: {e}"

def get_weather_weathercom(city):
    """从 weather.com.cn 获取7天预报"""
    code = CITY_CODES.get(city)
    if not code:
        return None, f"未找到'{city}'的城市代码"
    try:
        url = f"https://www.weather.com.cn/weather/{code}.shtml"
        req = urllib.request.Request(url, headers=HEADERS)
        resp = urllib.request.urlopen(req, timeout=8)
        html = resp.read().decode('utf-8', errors='replace')
        
        days = re.findall(r'<h1>(\d+日.*?)</h1>', html)
        weathers = re.findall(r'<p title="([^"]+)" class="wea">', html)
        temps_high = re.findall(r'<span>(\d+)</span>', html)
        temps_low = re.findall(r'<i>(\d+)</i>', html)
        
        result = {"days": []}
        for i in range(min(len(days), 7)):
            result["days"].append({
                "date": days[i],
                "weather": weathers[i] if i < len(weathers) else "?",
                "temp_high": temps_high[i] if i < len(temps_high) else "?",
                "temp_low": temps_low[i] if i < len(temps_low) else "?",
            })
        return result, None
    except Exception as e:
        return None, f"weather.com.cn失败: {type(e).__name__}: {e}"

CLIMATE = {
    "成都": {"min": 17, "max": 28, "desc": "温和湿润，多阴天"},
    "北京": {"min": 13, "max": 26, "desc": "干燥多风，昼夜温差大"},
    "上海": {"min": 17, "max": 25, "desc": "温暖湿润，可能有雨"},
    "广州": {"min": 24, "max": 31, "desc": "炎热潮湿，多雷雨"},
    "西安": {"min": 15, "max": 27, "desc": "温和干燥，昼夜温差大"},
    "大理": {"min": 13, "max": 25, "desc": "高原气候，日照强，温差大"},
    "杭州": {"min": 18, "max": 27, "desc": "梅雨季前，温暖多雨"},
    "昆明": {"min": 14, "max": 24, "desc": "四季如春，紫外线强"},
}

def format_wttr(data, city, use_ascii=False):
    """格式化wttr.in数据为可读文本"""
    lines = []
    cc = data.get('current_condition', [{}])[0]
    lines.append(f"🌤️ {city} 实时天气")
    lines.append(f"   当前: {cc.get('temp_C', '?')}°C, {cc.get('weatherDesc', [{}])[0].get('value', '?')}")
    lines.append(f"   体感: {cc.get('FeelsLikeC', '?')}°C | 湿度: {cc.get('humidity', '?')}% | 风力: {cc.get('windspeedKmph', '?')}km/h")
    lines.append(f"   紫外线: {cc.get('uvIndex', '?')} | 能见度: {cc.get('visibility', '?')}km")
    lines.append("")
    for day in data.get('weather', []):
        date = day.get('date', '?')
        hi = day.get('maxtempC', '?')
        lo = day.get('mintempC', '?')
        desc = day.get('hourly', [{}])[4].get('weatherDesc', [{}])[0].get('value', '?')
        lines.append(f" 📅 {date}: {desc}  {lo}~{hi}°C")
    lines.append("   来源: wttr.in (OpenWeatherMap数据)")
    return "\n".join(lines)

def format_weathercom(data, city):
    lines = [f"\n🌤️ {city} 天气预报 (weather.com.cn)"]
    for d in data.get("days", []):
        lines.append(f"   {d['date']}: {d['weather']} {d['temp_low']}~{d['temp_high']}°C")
    return "\n".join(lines)

def climate_fallback(city):
    info = CLIMATE.get(city)
    if info:
        return f"\n🌤️ {city} 气候常识\n   {info['min']}~{info['max']}°C, {info['desc']}\n   📝 基于历史气候数据，非实时预报"
    return f"\n无'{city}'的气候数据"

def main():
    if len(sys.argv) < 2:
        print("用法: python3 query-weather.py <城市名>")
        print("示例: python3 query-weather.py 成都")
        return

    city = sys.argv[1]
    
    # wttr.in 优先
    data, err = get_weather_wttr(city)
    if data:
        print(format_wttr(data, city))
        return
    
    print(f"[wttr.in] ❌ {err}")
    
    # weather.com.cn 备选
    data2, err2 = get_weather_weathercom(city)
    if data2:
        print(format_weathercom(data2, city))
        return
    
    print(f"[weather.com.cn] ❌ {err2}")
    
    # 气候常识兜底
    print(climate_fallback(city))

if __name__ == "__main__":
    main()

