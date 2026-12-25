# Collection Room 历史目录补录

2026-12-25 · 本地分支 `feat/catalog-backfill-20261225` · 起点 `2e21013` · 第二轮起点 `764af90`

**824 件非唱片已全部核查。** 第二轮逐件检索 332 件，核实 50 件，可能匹配 141 件，未确认 141 件，跳过 0 件。两轮共核实 259 件，其中 165 件向主目录补入 205 个字段。随后按藏品所有者批准的清单更新 19 个已有字段，累计写入 173 件、224 个字段，剩余 147 处差异。第二轮没有新增详情图，累计新增 31 件商品实拍、62 个 WebP 文件。

## 核查范围与结果

按第二轮起点的目录 ID 排除 24 张唱片，再减去 [研究附表](research.json) 已有的 492 个 ID，余下 **332** 个不同 ID。起点待办 618 件，其中这 332 件全部只缺研究和来源，均已有详情图。第 13 批进度与重算结果相同。新旧记录无交集，旧记录内容保持不变。

| 核查状态 | 第一轮 | 第二轮 | 合计 |
|---|---:|---:|---:|
| 已核实 verified | 209 | 50 | 259 |
| 可能匹配 probable | 103 | 141 | 244 |
| 未能确认 unresolved | 180 | 141 | 321 |
| 合计 | 492 | 332 | 824 |

对照藏品自身图片、品牌、名称和可辨识的细节搜索商品页、零售或转售资料。可取得图片时以缩略图核对，另在备注中记录不一致的部位或证据缺口。附表共有 910 个不同参考网页，含被排除的候选及背景资料。仅 `verified` 下带字段级 `evidence` 的资料可写入。仅能确认品牌或系列时，款名、年份、尺寸留空。例见 [BODE 官方款名](https://bode.com/products/sideline-sweatshirt-black) 与 [罗芙奥第 096 拍品](https://ravenel.com/ravenel-backend/res/userfiles/files/HO1903.pdf#page=94) 的年份及高宽。

- 244 件可能匹配。相似款仍有色差、门襟、背面、图案、组合或版本问题，需要货号、标签或其他角度照片。
- 321 件未确认。常见原因包括无品牌、同类款式过多、未找到同图版、缺独立商品页或个人陈列组合。两类记录的研究字段保持空白。24 张唱片另有展示方式，排除在任务范围外。
- [待办](pending.json) 剩 568 件。426 件缺研究与来源，69 件同时缺研究、来源与图，64 件仅缺来源，6 件缺来源和图，3 件仅缺图。待办中的 research 表示尚无有效研究字段，核查记录已全部建立。

| 非唱片指标 | 起点 | 第一轮后 | 第二轮后 |
|---|---:|---:|---:|
| 已有研究信息 | 194 | 279 | 329 |
| 缺研究信息 | 630 | 545 | 495 |
| 有字段来源 | 0 | 209 | 259 |
| 缺字段来源 | 824 | 615 | 565 |
| 有详情图 | 715 | 746 | 746 |
| 缺详情图 | 109 | 78 | 78 |

研究覆盖沿用既有口径，计入有非占位款名、系列、年份或尺寸的历史条目及有核实字段的条目。原有 194 件中 70 件仍无字段级来源。全量 848 件及分类数据见 [起点](audit_before.json) 与 [最新统计](audit_after.json)。

## 主目录写入和差异

前两轮逐字段比对 `764af90`，仅补空值和 `Unknown` 品牌占位。第一轮 115 件、第二轮 50 件实际有新增。另 94 件已核实但没有可补空位，其中 26 件已有值全部一致，68 件至少一项有差异。所有 259 件都参加了比对。

以 `f34ff91` 为起点，按批准清单更新 19 件藏品的 19 个字段，其中 11 件此前已补过其他字段。品牌更新包括 9 处联名、子系列或拼写修正和 3 处品牌归属修正。另更新 3 个正式名称和 4 个系列。保留 `batch2-144` 的品牌和 `toys-103` 的尺寸。

| 字段 | 前两轮补入 | 本次更新 | 累计写入 | 已一致 | 保留不同原值 |
|---|---:|---:|---:|---:|---:|
| brand | 27 | 12 | 39 | 120 | 72 |
| officialName | 122 | 3 | 125 | 24 | 27 |
| series | 31 | 4 | 35 | 14 | 41 |
| year | 16 | 0 | 16 | 33 | 0 |
| size | 9 | 0 | 9 | 4 | 7 |
| 合计 | 205 | 19 | 224 | 191 | 147 |

原有 128 件、166 处逐字差异。本次更新后，[逐字段差异表](conflicts.md) 剩余 111 件、147 处，均保留原值。原始展示名、故事、图片、坐标、ID 和语言文案均未改。前端直接读取目录，详情字段已有多语言标签，搜索使用目录中的展示名、名称、品牌和分类。没有独立索引需要同步。已同步更新缓存版本。

### 第一轮需继续复核的展示差异

| 条目 | 复核原因 |
|---|---|
| `batch2-386` | 横款 Phone Sacoche 90 与旧款名及尺寸存在差异。 |
| `batch2-340` | 零售页用 Bugging，原名含 Snoozing。 |
| `today-412` | 图片和原款名指向 Petite Malle，展示名另有 Souple。 |
| `toys-018`、`toys-019` | 篮球的字母版与头像版说明可能互换。 |
| `today-496` | 商品页 M03681 为 Mini Trunk Pouch，目录写作 Mini Soft Trunk Coin Card Holder。 |
| `batch2-157` | 胸前特写为 Good Ape，目录写作 GoodBee。 |
| `today-093` | 卡片与图层为黑色带花饰上衣，既有详情图为海军蓝色翻领上衣。保留原图待复核。 |

## 详情图范围

| 目录分类 | 起点缺图 | 新增 | 仍缺 |
|---|---:|---:|---:|
| accessories | 5 | 2 | 3 |
| bottoms | 1 | 1 | 0 |
| hats | 98 | 28 | 70 |
| jackets | 1 | 0 | 1 |
| records | 24 | 0 | 24 |
| shirts | 1 | 0 | 1 |
| sweaters | 1 | 0 | 1 |
| totes | 1 | 0 | 1 |
| tshirts | 1 | 0 | 1 |

起点缺图的 11 件非帽类商品由 5 件配饰和夹克、衬衫、毛衣、T 恤、下装、托特包各 1 件组成。24 张唱片使用网站专设占位界面，保留在全量统计中，排除在补图及待办范围外。

- 非帽类补图为 `batch2-131`、`batch2-133` 两条头带及 `cr-005` 短裤。每件均将实拍与该条目自身图片对照，部分零售照片为模特佩戴图。按原比例置于白色方形画布，个别原图裁掉周边空白或无关区域，输出 800 和 400 像素两档 RGB 静态 WebP。
- [逐件补图记录](photo_review.csv) 覆盖原始 109 件。剩余 78 件中，70 顶为帽子，8 件属其他类别。按资料状态分，3 件已核实，18 件可能匹配，57 件未能确认。例如 `batch2-063` 仅见多件合图，`batch2-150` 单品照五金色不确定，`batch2-213` 是新闻配图。三件都可核实资料，均保留缺图。没有用卡片、图层、房间截图或生成图补位。
- [研究附表](research.json) 以 ID 为键，另有 [CSV](research.csv)。`sources` 含网页地址、标题、查阅日期及比对图，`evidence` 列出每个已填字段的依据。年份若为活动或系列年份，以备注说明为准。未从转售尺码、装框规格或其他版本推定藏品尺寸。`detail_image` 含原始图片 URL、商品页、下载原件 SHA-256、站内路径与两档输出摘要。已逐件复算原件摘要，未将原件纳入版本库。旧商品页可能下架或跳转。

## 基线与验证

[写入基线](../baseline/verified_metadata.json) 只列获批补入或更新的 ID、字段和值，摘要固定在 [核查程序](../verified.py)。`detail-diff` 只给旧目录应用这份增量，保留原有 `stable_catalog` 比较。新增 `verified_metadata` 在没有图片变化时也执行，独立从起点 `764af90`、核实状态、原值和逐字段来源推导可填集合，另按固定基线核对获批覆盖字段的核实值和来源，再比对完整目录。原 ID 和故事快照不变。

每批均运行以下前三条命令，第 14 至 21 批各 25 项慢检全部通过。写入后慢检 26/26 通过，0 失败，0 跳过。专检通过 824 条研究记录与 1492 个详情文件。为降低内存占用，限制取图和解码并发，保留全量检查。

```sh
python3 tools/checks/backfill_audit.py
python3 tools/checks/backfill_check.py
python3 tools/check_all.py --slow
python3 -m unittest -v tools.checks.test_verified
```

- 回归测试 6/6 通过。正例接受现有目录。反例在内存中分别给可能匹配条目加年份、改无关名称、删已批准尺寸、同步篡改目录及附表年份、移除年份证据，五次均拒绝。
- 本次更新后，独立 Playwright 在 1440×900 核查首页、精选、分室总览、图鉴、穿搭推荐、搜索、68 个区域和 19 个详情弹窗，共 93 个视图。19 个目标字段均逐字匹配核实值，控制台错误、页面错误、破图和 HTTP 错误均为 0。脚本与结果见 `/workspace/uploads/20261222-batch3/work/verify19.py` 和同目录下的 `verify19.json`。
- 第二轮慢检覆盖 848 个弹窗和 68 个区域。独立 Playwright 在 1440×900 核查首页、图鉴、68 个区域和 165 件写入条目的弹窗，共 235 个视图。控制台错误、页面错误、破图、HTTP 错误、字段显示差异均为 0。缺实拍时按网站既有逻辑检查回退图。
- 复核输出在 `/workspace/uploads/20261222-batch3/work/backfill_round2_verify/`，含每批日志、检索词及参考页、负例日志、最终慢检、Playwright 脚本、JSON 和截图。仅本地提交，无推送或部署。

## 第二轮批次

| 批次 | 提交 | 核查 | 核实 | 可能 | 未确认 | 累计核实 |
|---:|---|---:|---:|---:|---:|---:|
| 14 | `8527be0` | 44 | 5 | 15 | 24 | 214 |
| 15 | `bc63194` | 46 | 1 | 19 | 26 | 215 |
| 16 | `da35ec7` | 37 | 6 | 16 | 15 | 221 |
| 17 | `0039b29` | 42 | 4 | 20 | 18 | 225 |
| 18 | `fdb20d7` | 40 | 7 | 18 | 15 | 232 |
| 19 | `9ffbcf2` | 40 | 13 | 19 | 8 | 245 |
| 20 | `71ae9bb` | 33 | 4 | 19 | 10 | 249 |
| 21 | `bbf751f` | 50 | 10 | 15 | 25 | 259 |

[进度记录](progress.json) 含 21 批完整提交号和累计检查结果。

## 第一轮批次

| 批次 | 本地提交 | 原提交说明 | 累计有来源 | 累计补图 |
|---:|---|---|---:|---:|
| 1 | `4f4f966` | Backfill sample: verify 15 items, add 9 real detail photos and audit checks | 15 | 9 |
| 2 | `4cc38a4` | Review 48 more items and add 16 cap and hat photos and one shorts photo | 33 | 26 |
| 3 | `da5b97b` | Review 46 remaining photo gaps and add three matched hats | 37 | 29 |
| 4 | `378619e` | Verify 32 shoe and collectible references and flag seven uncertain matches | 69 | 29 |
| 5 | `55b6604` | Document 44 verified releases and six pending identifications across 50 items | 113 | 29 |
| 6 | `64084d0` | Match 18 bags, accessories and other items and flag 21 inconclusive references | 131 | 29 |
| 7 | `b159fcb` | Review 49 shoe, home and art references and verify 13 matches | 144 | 29 |
| 8 | `abba31e` | Check 35 apparel and home references and confirm 15 more catalog sources | 159 | 29 |
| 9 | `dd00207` | Review 34 items, add the Amundsen headband photo and complete visual citations | 166 | 30 |
| 10 | `1ae7c2e` | Check 35 references, verify 14 items and add the Michigan State Rose Bowl cap photo | 180 | 31 |
| 11 | `08480dd` | Review 34 event, clothing and collectible references and verify eight matches | 188 | 31 |
| 12 | `3ff6c93` | Check 47 references including 11 photo gaps and confirm nine more products | 197 | 31 |
| 13 | `7079b93` | Review 38 apparel references and verify 12 more catalog items | 209 | 31 |
