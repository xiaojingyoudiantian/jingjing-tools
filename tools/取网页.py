#!/usr/bin/env python3
"""备用取网页：web_fetch 失败（ECONNRESET 等）时用它。
用法: python3 取网页.py <url> [--max 4000]
原理: python 的 TLS 栈能过、Node 的被重置，所以走这里。
"""
import sys, re, html, urllib.request, gzip

def fetch(url, max_chars=4000):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8',
        'Accept-Encoding': 'gzip',
    })
    r = urllib.request.urlopen(req, timeout=25)
    raw = r.read()
    if r.headers.get('Content-Encoding', '').lower() == 'gzip':
        raw = gzip.decompress(raw)
    charset = r.headers.get_content_charset() or 'utf-8'
    text = raw.decode(charset, 'replace')
    if r.headers.get('Content-Type', '').startswith('application/json'):
        return text[:max_chars]
    # 去 script/style，去标签
    text = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', text)
    text = re.sub(r'(?s)<[^>]+>', ' ', text)
    text = html.unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text[:max_chars]

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('用法: python3 取网页.py <url> [--max 4000]'); sys.exit(1)
    url = sys.argv[1]
    mx = 4000
    if '--max' in sys.argv:
        mx = int(sys.argv[sys.argv.index('--max') + 1])
    try:
        print(fetch(url, mx))
    except Exception as e:
        print(f'ERR {type(e).__name__}: {str(e)[:200]}')
        sys.exit(1)
