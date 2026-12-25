# movie-sources · 我的影视源总仓库

所有影视软件（Marco Movie 手机/平板/电脑、WinBox、TVBox、默影视）只从这里取地址。
**改这一个仓库 = 所有设备一起更新**，软件里不用再改。

---

## 一、该填哪个地址（只记这 4 行）

| 用途 | 地址 | 给谁 |
|---|---|---|
| 点播 · 手机/平板 | `https://cdn.jsdelivr.net/gh/Venus521/movie-sources@main/play.json` | Marco 手机、TVBox、默影视、WinBox |
| 点播 · 电脑 Marco | `https://cdn.jsdelivr.net/gh/Venus521/movie-sources@main/marco-pc.json` | 只给电脑版 Marco |
| 直播 · 主 | `https://cdn.jsdelivr.net/gh/Venus521/movie-sources@main/live.m3u` | 全部 |
| 直播 · 补充 | `https://cdn.jsdelivr.net/gh/Venus521/movie-sources@main/lives/live-all.m3u` | 全部（每 6 小时自动重建） |
| 弹幕 | `https://precious-smakager-b2d3a9.netlify.app/87654321` | Marco 手机、TVBox、WinBox |

> 电脑版 Marco 不认 `play.json` 里的 430 个 `type=3` 站（要靠安卓 jar 跑），填了会被整份丢弃、只剩网盘库，
> 所以电脑单独用 `marco-pc.json`（44 个直连采集站）。

---

## 二、文件清单

### 正在用
| 文件 | 站数 | 说明 |
|---|---|---|
| `play.json` | 447 | 全量点播源，手机/平板基准。按 `api+ext` 去过重（原 489，合并掉 42 条同源重复），key 全部唯一 |
| `marco-pc.json` | 44 | 电脑 Marco 专用，只含 `type=1` 直连采集站，顶层结构对齐 `unified.json`（spider/wallpaper/logo/sites/lives/parses/flags） |
| `live.m3u` | 2988 台 | 直播主源 |
| `lives/live-all.m3u` | 3171 台 | 直播全量，GitHub Actions 每 6 小时重建并清 jsdelivr 缓存 |
| `lives/deadlist.json` | — | 直播死链黑名单（重建时自动排除） |
| `danmu.txt` | — | 弹幕地址备忘（主 + 备） |
| `lives/sea_intl.m3u` | — | 海外源补充 |
| `loop.m3u` | — | 轮播/循环频道 |

### 自动产物（不要手改，改了会被覆盖）
| 文件 | 说明 |
|---|---|
| `movie.json` | `build_my_library.py` 生成 |
| `movie-lite.json` | `build_my_library.py` 生成（59 站精简版） |

### 废弃 / 历史副本（保留备查，别再往软件里填）
| 文件 | 说明 |
|---|---|
| `full.json` | 旧 489 站副本，内容同旧 play.json |
| `tvbox.json` | 旧 489 站副本（曾被误填成 Marco 的弹幕地址，会超时） |
| `unified.json` | 早期 21 站合并版，WinBox 曾用 |
| `unified-lite.json` | 早期 7 站版 |
| `all.json` / `gao.json` / `niuhu.json` / `direct_sites.json` | 早期分段源 |

---

## 三、维护规则

1. **源失效**：只改仓库，不动各软件里的地址。
2. **点播失效**：从 `play.json` 里删掉挂掉那条 → `marco-pc.json` 同步重生成（只留 `type=1`）。
3. **直播失效**：加进 `lives/deadlist.json`，Actions 下次重建自动剔除。
4. **弹幕失效**：`danmu.txt` 里记了主备两个，换能通的那个。
5. **备份/同步上限 8 MB**：订阅条数越少越稳，重复的「合并仓」全部删掉。
6. **jsdelivr 缓存**：`@main` 路径有 CDN 缓存（几分钟到几小时）。急着生效就访问
   `https://purge.jsdelivr.net/gh/Venus521/movie-sources@main/文件路径` 清缓存，或在地址后加 `?v=日期`。

---

## 四、已知坑

- 电脑版 Marco 启动时会把 `type=3` 站全部丢弃 → 必须用 `marco-pc.json`。
- 订阅 JSON 顶层必须有 `spider / wallpaper / logo / sites / lives / parses / flags` 七个键，缺了整份解析失败。
- `csp_*` 系列站共用同一个 jar，靠 `ext` 区分，**去重必须按 `api+ext`**，只按 `api` 会误删几十个站。
- `fastly.jsdelivr.net` 对已存在文件缓存特别顽固，`cdn.jsdelivr.net` 相对跟手。
