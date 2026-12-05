#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重建 lives/live-all.m3u —— 三表合并 + 去重 + 黑名单过滤 + 按实测可用率排序。

产物路径固定为 lives/live-all.m3u，地址永不改：
  https://fastly.jsdelivr.net/gh/Venus521/movie-sources@main/lives/live-all.m3u

由 GitHub Actions 每 6 小时自动跑；本地也可手动跑。
深度测活（真实拉流）不在 CI 做（国外 runner 测国内 IPTV 会大面积误杀），
死链由本地 refresh_live_all_local.py 测出来后写进 lives/deadlist.json，CI 构建时读取剔除。
"""
import json
import os
import re
import sys
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "lives", "live-all.m3u")
DEAD = os.path.join(BASE, "lives", "deadlist.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

# 上游：精选 / 全量 / 动漫。每项给多个镜像，按顺序试。改动这里即可增删表。
SOURCES = [
    ("精选", [
        "https://venus-hub.pages.dev/tv/live.m3u",
    ]),
    ("全量", [
        "https://fastly.jsdelivr.net/gh/Venus521/tv-cdn@main/live.m3u",
        "https://raw.githubusercontent.com/Venus521/tv-cdn/main/live.m3u",
        "https://gh-proxy.com/https://raw.githubusercontent.com/Venus521/tv-cdn/main/live.m3u",
    ]),
    ("动漫", [
        "https://venus-hub.pages.dev/tv/jp-anime.m3u",
    ]),
]

# 分组排序权重：越靠前越稳（依据 2026-12-05 抽样实测可用率）
PRIO = {
    "央视频道": 0, "卫视频道": 1, "新闻财经": 2, "日本动漫": 3, "少儿动漫": 4,
    "体育频道": 5, "港澳台": 6, "影视剧场": 7, "欧美动漫": 8, "音乐综艺": 9,
    "地方频道": 10, "海外频道": 11,
}

PRIVATE_HOST = re.compile(
    r"^(127\.|localhost$|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|0\.0\.0\.0$)", re.I
)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.read().decode("utf-8", "ignore")


def parse(text):
    """返回 [(group, name, url, extinf_raw)]"""
    rows = []
    ext = None
    for line in text.splitlines():
        s = line.strip()
        if s.upper().startswith("#EXTINF"):
            ext = s
        elif s and not s.startswith("#") and ext:
            m = re.search(r'group-title="([^"]*)"', ext)
            g = m.group(1) if m else "其它"
            name = ext.rsplit(",", 1)[-1].strip() or "未命名"
            rows.append((g, name, s, ext))
            ext = None
    return rows


def load_dead():
    if not os.path.exists(DEAD):
        return set(), set()
    try:
        d = json.load(open(DEAD, encoding="utf-8"))
        return set(d.get("urls", [])), set(d.get("hosts", []))
    except Exception as e:
        print(f"warn: deadlist 读取失败 {e}", file=sys.stderr)
        return set(), set()


def host_of(u):
    m = re.match(r"https?://([^/:]+)", u, re.I)
    return m.group(1).lower() if m else ""


def main():
    dead_urls, dead_hosts = load_dead()
    all_rows = []
    for tag, mirrors in SOURCES:
        text = None
        for url in mirrors:
            try:
                text = fetch(url)
                print(f"[{tag}] {len(parse(text))} 台 <- {url}")
                break
            except Exception as e:
                print(f"[{tag}] 镜像失败 {url}: {e}", file=sys.stderr)
        if text:
            all_rows.extend(parse(text))
        else:
            print(f"[{tag}] 所有镜像均失败，跳过", file=sys.stderr)

    if not all_rows:
        print("error: 所有上游都拉取失败，保留旧产物，退出", file=sys.stderr)
        return 1

    seen, kept, dropped = set(), [], 0
    for g, n, u, ext in all_rows:
        h = host_of(u)
        if not re.match(r"https?://", u, re.I):
            dropped += 1
            continue
        if PRIVATE_HOST.search(h) or ":35457" in u:
            dropped += 1
            continue
        if u in dead_urls:
            dropped += 1
            continue
        if u in seen:
            dropped += 1
            continue
        seen.add(u)
        kept.append((g, n, u, ext))

    kept.sort(key=lambda r: (PRIO.get(r[0], 99), r[1]))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    head = [
        "#EXTM3U",
        "# 影视直播 · 固定地址（内容自动重建，App 填一次永不再换）",
        "# 固定地址: https://fastly.jsdelivr.net/gh/Venus521/movie-sources@main/lives/live-all.m3u",
        "# 机制: 精选207 + 全量3206 + 动漫39 合并去重，剔除黑名单死链，按实测可用率排序",
        "# 重建: GitHub Actions 每 6 小时 | 深度测活: 本地 refresh_live_all_local.py",
        "# 注意: 海外频道按 IP 判区，国内直连多数不通，已沉到列表末尾",
    ]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(head) + "\n")
        for g, n, u, ext in kept:
            f.write(ext + "\n" + u + "\n")

    print(f"完成: {len(kept)} 台 | 剔除 {dropped} 条（私网/黑名单/重复）| -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
