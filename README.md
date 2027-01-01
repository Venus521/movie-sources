# movie-sources · 我的影视源总仓库

所有影视软件（Marco Movie 手机/平板/电脑、WinBox、TVBox、默影视）只从这里取地址。
**改这一个仓库 = 所有设备一起更新**，软件里不用再改。

---

## 一、该填哪个地址（只记这 2 行）

| 用途 | 地址 | 填在哪 |
|---|---|---|
| 点播 · 电脑 Marco | `https://gh-proxy.com/https://raw.githubusercontent.com/Venus521/movie-sources/main/marco-pc.json` | 只给电脑版 Marco（33 站） |
| 点播 · 手机/平板/TVBox | `https://gh-proxy.com/https://raw.githubusercontent.com/Venus521/movie-sources/main/play.json` | Marco 手机、TVBox、默影视、WinBox（440 站） |

直播、弹幕另填：

| 用途 | 地址 |
|---|---|
| 直播 · 主 | `https://gh-proxy.com/https://raw.githubusercontent.com/Venus521/movie-sources/main/live.m3u` |
| 直播 · 补充 | `https://gh-proxy.com/https://raw.githubusercontent.com/Venus521/movie-sources/main/lives/live-all.m3u` |
| 弹幕 | `https://precious-smakager-b2d3a9.netlify.app/87654321` |

> **为什么不用 jsDelivr 了**：`cdn.jsdelivr.net/...@main/` 对中国大陆缓存 6–12 小时，清了也被限流，
> 改了源在软件里看不到变化。`gh-proxy.com` 是实时回源，改完刷新订阅就是新的。
> 唯一要求：`gh-proxy` 偶尔换域名，失效时把前缀换成 `https://ghfast.top/` 或 `https://ghproxy.net/` 即可，后面半截不变。

> **电脑版 Marco 只认直连采集站**，`play.json` 里靠安卓 jar 跑的 `type=3` 站会被整份丢弃，所以电脑单独用 `marco-pc.json`。

---

## 二、电脑 Marco 的 33 站分组（订阅文件里写死了 `group` 字段，导入即分组）

| 分组 | 条数 | 站点 |
|---|---|---|
| 主力影视 | 8 | 非凡影院、非凡、量子、无尽、如意、360、最大、卧龙 |
| 备用线路 | 15 | 极速、天空、快车、淘片、49Z、电影天堂、非凡2、非凡3、电影天堂2、海外看、快帆、日诚、旺旺短剧、猫咪、无尽2 |
| 动漫番剧 | 3 | 魔都动漫、小鸟动漫、蜗牛动漫 |
| 超清专线 | 2 | 1080影院、影图2K |
| 含广告线路 | 5 | 红牛、光速、虎牙、豪华、光速2（部分片源带博彩烧录广告，见第七节） |

**已剔除（实测插广告）**：`bfzyapi.com` 暴风、`api.apibdzy.com` 百度、`ty.tyyszy5.com` 天涯影院、`www.mdzyapi.com` 魔都（整站博彩烧录，2027-01-02 删）。
另外剔掉 ttps:// 拼错的失效入口和 6 条同接口重复项。

---

## 三、平板/手机怎么拿到同一套源（坚果云同步）

Marco 不是账号登录同步，走的是**坚果云 WebDAV 中转**。每台设备各填一次：

| 项 | 填什么 |
|---|---|
| WebDAV 地址 | `https://dav.jianguoyun.com/dav/` |
| 账号 | 坚果云登录邮箱 |
| 密码 | 坚果云网页版 →「账户信息 → 安全选项 → 添加应用」生成的**应用密码**（不是登录密码） |

三个开关全开：自动云同步 / 同时同步我的订阅源配置 / 同时同步观看历史与收藏。
注意：**隐私分组**里的订阅和站点只存本机、永不上传，别把要同步的订阅放进隐私组。

---

## 四、文件清单

### 正在用
| 文件 | 站数 | 说明 |
|---|---|---|
| `play.json` | 440 | 全量点播源，手机/平板基准。按 `api+ext` 去过重，key 全唯一 |
| `marco-pc.json` | 34 | 电脑 Marco 专用，`type=1` 直连采集站，站点带 `group` 分组字段 |
| `live.m3u` | 2988 台 | 直播主源 |
| `lives/live-all.m3u` | 3171 台 | 直播全量，Actions 每 6 小时重建 |
| `lives/deadlist.json` | — | 直播死链黑名单（重建时自动排除） |
| `danmu.txt` | — | 弹幕地址备忘 |
| `loop.m3u` | — | 轮播/循环频道 |

### 自动产物（不要手改）
| 文件 | 说明 |
|---|---|
| `movie.json` / `movie-lite.json` | `build_my_library.py` 生成 |

### 废弃 / 历史副本（别往软件里填）
`full.json`、`tvbox.json`、`unified.json`、`unified-lite.json`、`all.json`、`gao.json`、`niuhu.json`、`direct_sites.json`

---

## 五、维护规则

1. **源失效**：只改仓库，不动各软件里的地址。
2. **点播失效**：从 `play.json` 删掉挂掉那条 → 再同步 `marco-pc.json`（只留 `type=1`）。
3. **插广告的源**：整库插（跨 5 部以上都有贴片/角标/滚动字幕条）→ 删；只是某一部片偶发 → 不删源。
4. **直播失效**：加进 `lives/deadlist.json`，Actions 下次重建自动剔除。
5. **备份/同步上限 8 MB**：订阅条数越少越稳，重复的「合并仓」全部删掉。
6. **刷新订阅**：改完仓库在 Marco 里重进「订阅管理」点一下该订阅，或重启 App 即拉新。

---

## 六、已知坑

- 电脑版 Marco 启动时会把 `type=3` 站全部丢弃 → 必须用 `marco-pc.json`。
- 订阅 JSON 顶层必须有 `spider / wallpaper / logo / sites / lives / parses / flags` 七个键，缺了整份解析失败。
- 站点级 `group` 字段电脑版 0.7.11 认，会直接生成分组 tab；手机版不认，只按订阅分组走。
- `csp_*` 系列站共用同一个 jar，靠 `ext` 区分，**去重必须按 `api+ext`**。
- 本机 `gh api contents` 写入时不要用 PowerShell 直接改内容，会把 JSON 转义弄坏；用 python 生成 base64 body 再 PUT。

---

## 七、广告取证与清理（2027-01-02）

对《风骚律师》逐站抽帧（每集取 20%/45%/70% 三帧）验证，判定依据是**画面里烧录**的博彩角标 / 滚动条：

| 站点 | 实测画面 | 处理 |
|---|---|---|
| 魔都 | 顶部黄条「848056.com 大奖爆不停…棋牌 电子 真人 捕鱼」，《风骚律师》与《知否知否应是绿肥红瘦》都有 | **已删**（play.json + marco-pc.json） |
| 红牛 | 第一季 05 集（44.2 分，与平板播放进度一致），右下「官网 62463.com 乐橙 棋牌 百家乐」 | 降级到「含广告线路」组 |
| 光速 / 虎牙 / 豪华 | 三站同一套片源（485 段 / 3155s，逐帧完全相同），顶部滚动「六合彩 澳门六合彩 彩票 北京赛车 百家乐 抢庄牛牛」+「官网 69076.com」 | 降级到「含广告线路」组 |
| 光速2 | 与光速同一 m3u8 上游 | 降级到「含广告线路」组 |
| 非凡影院 | 三帧全干净，无角标、无滚动条 | **提到「主力影视」第一位** |

口径说明：

1. 这些广告是**烧进画面**的，不是播放器弹的，换播放器、换线路都躲不掉，只能换站。
2. 跨片复核（《知否知否应是绿肥红瘦》）显示红牛/光速/虎牙/豪华在那部剧里是干净的，说明**不是整库脏，而是部分片源被采集商包了广告**，所以不整站删，单独拉一个「含广告线路」组隔离。
3. 要看《风骚律师》又不撞广告，请走「非凡影院」。
