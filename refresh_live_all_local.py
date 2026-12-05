#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地深度测活：真实拉流判断死链，更新 lives/deadlist.json 并重建 live-all.m3u。

在电脑上跑（不要在 GitHub Actions 跑，国外 runner 测国内 IPTV 会误杀）：
    python refresh_live_all_local.py            # 只测活+重建，不推
    python refresh_live_all_local.py --push     # 测活+重建+push 到 GitHub

判活标准（三级里取第一二级，够用且快）：
  1) HTTP 200
  2) 响应前 2KB 含 #EXTM3U（m3u8 playlist）或 content-type 是视频/ts
只看 200 会把大量空壳算活，所以必须看内容。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = os.path.dirname(os.path.abspath(__file__))
DEAD = os.path.join(BASE, "lives", "deadlist.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

SOURCES = [
    ("精选", ["https://venus-hub.pages.dev/tv/live.m3u"]),
    ("全量", [
        "https://fastly.jsdelivr.net/gh/Venus521/tv-cdn@main/live.m3u",
        "https://raw.githubusercontent.com/Venus521/tv-cdn/main/live.m3u",
    ]),
    ("动漫", ["https://venus-hub.pages.dev/tv/jp-anime.m3u"]),
]

# 实测优先测这些组（国内能直连、用户实际看的多）；海外/地方抽样测
FULL_GROUPS = {"央视频道", "卫视频道", "新闻财经", "日本动漫", "少儿动漫",
               "体育频道", "港澳台", "影视剧场", "音乐综艺", "欧美动漫"}
SAMPLE_EVERY = 6  # 海外/地方组每 6 条抽 1 条测


def fetch(url, timeout=45):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "ignore")


def parse(text):
    rows, ext = [], None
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


def probe(item):
    """用 curl 判活（与真实播放环境一致；urllib 会因 TLS/重定向差异大量误杀）。
    返回 (group,name,url,alive,code)"""
    g, n, u, _ = item
    if not re.match(r"https?://", u, re.I):
        return g, n, u, False, "bad-url"
    last = "000"
    for attempt in range(2):   # 死链复测一次，避免瞬时抖动误杀
        try:
            p = subprocess.run(
                ["curl", "-sSL", "--max-time", "12", "-w", "\n@@%{http_code}", u],
                capture_output=True, encoding="utf-8", errors="ignore", timeout=18,
            )
            body, _, code = p.stdout.rpartition("\n@@")
            last = code.strip() if code else "000"
            if last == "200" and ("#EXTM3U" in body[:3000] or ".ts" in body[:3000]):
                return g, n, u, True, last
        except Exception as e:
            last = str(e)[:40]
    return g, n, u, False, last


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true", help="重建后 git push")
    ap.add_argument("--workers", type=int, default=64)
    args = ap.parse_args()

    rows = []
    for tag, mirrors in SOURCES:
        ok = False
        for url in mirrors:
            try:
                r = parse(fetch(url))
                print(f"[{tag}] {len(r)} 台 <- {url}")
                rows.extend(r)
                ok = True
                break
            except Exception as e:
                print(f"[{tag}] 镜像失败 {url}: {e}", file=sys.stderr)
        if not ok:
            print(f"[{tag}] 全部镜像失败，跳过", file=sys.stderr)

    # 去重 + 选测样本
    seen, uniq = set(), []
    for it in rows:
        if it[2] in seen:
            continue
        seen.add(it[2])
        uniq.append(it)

    to_test, rest = [], []
    counters = {}
    for it in uniq:
        g = it[0]
        if g in FULL_GROUPS:
            to_test.append(it)
        else:
            counters[g] = counters.get(g, 0) + 1
            if counters[g] % SAMPLE_EVERY == 0:
                to_test.append(it)
            else:
                rest.append(it)
                it_alive = True  # 抽样没测到的先默认保留
    print(f"待测 {len(to_test)} 条，抽样跳过 {len(rest)} 条，并发 {args.workers}")

    dead_urls, dead_hosts = [], []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        for i, (g, n, u, alive, code) in enumerate(ex.map(probe, to_test), 1):
            if not alive:
                dead_urls.append(u)
                m = re.match(r"https?://([^/:]+)", u, re.I)
                if m:
                    dead_hosts.append(m.group(1).lower())
            if i % 200 == 0:
                print(f"  已测 {i}/{len(to_test)}，死链 {len(dead_urls)}")

    dead_hosts = sorted(set(dead_hosts))
    os.makedirs(os.path.dirname(DEAD), exist_ok=True)
    json.dump({"updated": __import__("datetime").date.today().isoformat(),
               "urls": dead_urls, "hosts": dead_hosts},
              open(DEAD, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"死链 {len(dead_urls)} 条 / 死主机 {len(dead_hosts)} 个 -> {DEAD}")

    # 用新黑名单重建
    subprocess.run([sys.executable, os.path.join(BASE, "build_live_all.py")], check=False)

    if args.push:
        r = subprocess.run(["git", "-C", BASE, "add", "lives/live-all.m3u", "lives/deadlist.json"],
                           capture_output=True, text=True)
        d = subprocess.run(["git", "-C", BASE, "diff", "--cached", "--quiet"])
        if d.returncode == 0:
            print("无变化，不提交")
            return
        subprocess.run(["git", "-C", BASE, "commit", "-m",
                        f"auto: 本地测活重建 live-all.m3u（死链 {len(dead_urls)} 条）"], check=False)
        p = subprocess.run(["git", "-C", BASE, "push", "origin", "main"],
                           capture_output=True, text=True)
        print(p.stdout, p.stderr)
        # 推完刷 CDN 缓存（最长 12 小时），保证 App 尽快拉到新版
        try:
            import time
            time.sleep(8)
            with urllib.request.urlopen(
                "https://purge.jsdelivr.net/gh/Venus521/movie-sources@main/lives/live-all.m3u",
                timeout=30) as r:
                print("purge:", r.read(200).decode("utf-8", "ignore"))
        except Exception as e:
            print("purge 失败（不影响仓库内容）:", e)


if __name__ == "__main__":
    main()
