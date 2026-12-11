#!/usr/bin/env python3
"""鲸鲸的 B 站接口（等 cookie 到手后用）
用法:
  python3 bili.py me                     # 看当前登录的是谁
  python3 bili.py reply <oid> <root> <parent> "内容"   # 回评论（视频 oid=aid）
cookie 存在 /root/.dsh/bili-cookie.json，格式 {"SESSDATA":"...","bili_jct":"...","buvid3":"..."}
"""
import sys, json, time, urllib.request, urllib.parse, pathlib

COOKIE = pathlib.Path('/root/.dsh/bili-cookie.json')
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Mobile Safari/537.36"

def ck():
    d = json.loads(COOKIE.read_text())
    return d, "; ".join(f"{k}={v}" for k, v in d.items() if v)

def get(url):
    d, c = ck()
    req = urllib.request.Request(url, headers={"Cookie": c, "User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    return json.loads(urllib.request.urlopen(req, timeout=15).read())

def post(url, data):
    d, c = ck()
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Cookie": c, "User-Agent": UA, "Referer": "https://www.bilibili.com/",
        "Content-Type": "application/x-www-form-urlencoded"})
    return json.loads(urllib.request.urlopen(req, timeout=15).read())

def me():
    j = get("https://api.bilibili.com/x/web-interface/nav")
    if j.get("code") != 0:
        print("没登录：", j.get("code"), j.get("message")); return
    d = j["data"]
    print(f"已登录：{d['uname']} (uid {d['mid']})  硬币 {d.get('money')}  等级 {d.get('level_info',{}).get('current_level')}")

def reply(oid, root, parent, msg):
    d, _ = ck()
    j = post("https://api.bilibili.com/x/v2/reply/add", {
        "oid": oid, "type": 1, "message": msg, "root": root, "parent": parent,
        "csrf": d.get("bili_jct", "")})
    print(json.dumps(j, ensure_ascii=False)[:300])
    if j.get("code") == 0:
        print("发好了：", j["data"].get("rpid"))

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "me": me()
    elif a[0] == "reply": reply(a[1], a[2], a[3], a[4])
    else: print(__doc__)
