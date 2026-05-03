#!/usr/bin/env python3
"""
12306 余票查询辅助脚本
用法：
  python3 query-12306.py <日期> <出发站> <到达站>
  示例：python3 query-12306.py 2026-06-19 北京西 大理

依赖：
  Python3 标准库即可，无需第三方包

注意：
  12306 有反爬机制，本脚本仅供辅助参考。
  如返回 HTML 而非 JSON，请改用 browser 访问 12306.cn 官网查询。
"""

import urllib.request
import urllib.parse
import json
import ssl
import http.cookiejar
import sys
import re

def get_station_code(name):
    """从车站库中查找车站电报码"""
    ssl._create_default_https_context = ssl._create_unverified_context
    url = "https://kyfw.12306.cn/otn/resources/js/framework/station_name.js"
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        raw = resp.read()
        for enc in ['utf-8', 'gbk']:
            try:
                text = raw.decode(enc, errors='replace')
                break
            except:
                continue
        stations = re.findall(r'@([a-z]+)\|([^|]+)\|([A-Z]+)\|[a-z]+\|[a-z]+', text)
        for short, full, code in stations:
            if name in full:
                return code, full
        return None, None
    except Exception as e:
        print(f"[错误] 获取车站代码失败: {e}")
        return None, None

def query_tickets(date, from_station, to_station):
    """查询余票"""
    ssl._create_default_https_context = ssl._create_unverified_context
    cookie_jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cookie_jar)
    )

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://kyfw.12306.cn/otn/leftTicket/init",
    }

    # Step 1: 获取Session
    print("[1/2] 获取会话…", end="", flush=True)
    req1 = urllib.request.Request("https://kyfw.12306.cn/otn/leftTicket/init", headers=headers)
    opener.open(req1, timeout=10).read()
    print(f" ✅ ({len(cookie_jar)} cookies)")

    # Step 2: 查询余票
    print(f"[2/2] 查询 {date} {from_station}→{to_station} 余票…", flush=True)
    qs = urllib.parse.urlencode({
        "leftTicketDTO.train_date": date,
        "leftTicketDTO.from_station": from_station,
        "leftTicketDTO.to_station": to_station,
        "purpose_codes": "ADULT"
    })
    url = f"https://kyfw.12306.cn/otn/leftTicket/queryZ?{qs}"
    req2 = urllib.request.Request(url, headers={
        **headers,
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
    })

    try:
        resp = opener.open(req2, timeout=15)
        raw = resp.read().decode('utf-8-sig', errors='replace')
        data = json.loads(raw)

        if data.get('status') and data.get('httpstatus') == 200:
            results = data['data']['result']
            if not results:
                print("   未找到相关车次。")
                return
            print(f"\n   共 {len(results)} 个车次:\n")
            for r in results:
                f = r.split('|')
                tn = f[3]
                dep, arr, dur = f[8], f[9], f[10]
                edz, ydz, swz = f[30], f[31], f[32]
                print(f"    🚄 {tn} | {dep}→{arr} ({dur})")
                print(f"       二等座: {edz or '-'} | 一等座: {ydz or '-'} | 商务座: {swz or '-'}")
                print()
        else:
            print(f"   API 返回异常: {json.dumps(data, ensure_ascii=False)[:200]}")
    except json.JSONDecodeError:
        print("   ⚠️ 返回了HTML而非JSON（反爬机制），建议改用 browser 访问 12306.cn 官网查询")
    except Exception as e:
        print(f"   ❌ 查询失败: {type(e).__name__}: {e}")

def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return

    date = sys.argv[1]
    from_name = sys.argv[2]
    to_name = sys.argv[3]

    print(f"🔍 查询车站代码…")
    from_code, from_full = get_station_code(from_name)
    to_code, to_full = get_station_code(to_name)

    if not from_code or not to_code:
        print(f"❌ 未找到车站: {from_name} / {to_name}")
        print("   提示：使用全称如'北京西'、'北京南'、'大理'")
        return

    print(f"   {from_full} → {from_code}")
    print(f"   {to_full} → {to_code}")
    query_tickets(date, from_code, to_code)

if __name__ == "__main__":
    main()
