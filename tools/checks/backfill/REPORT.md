# Collection Room 历史目录补录

2026-12-25 · 本地分支 `feat/catalog-backfill-20261225` · 起点 `2e21013`（`feat/add-12-items-20261222`）

**新增 31 件商品实拍，共 62 个 WebP 文件。** 98 顶缺图帽子补了 28 顶，其他 11 件补了 3 件。共为 209 件藏品核实了至少一个字段及其网页来源。所有原始非唱片缺图项都有逐件结论，仍有 78 件缺少可以确认同款同色的商品实拍。

从第 8 批 `abba31e` 恢复后又完成 5 批。核查记录从 322 件增至 492 件，已核实来源从 159 件增至 209 件，研究覆盖从 245 件增至 279 件。新增的两张实拍分别用于 `batch2-131` 头带和 `batch2-110` 帽子。

## 数量与口径

| 指标 | 全部 848 件，起点 | 全部，完成后 | 非唱片 824 件，起点 | 非唱片，完成后 |
|---|---:|---:|---:|---:|
| 已有研究信息 | 194 | 279 | 194 | 279 |
| 缺研究信息 | 654 | 569 | 630 | 545 |
| 有可追溯来源 | 0 | 209 | 0 | 209 |
| 缺可追溯来源 | 848 | 639 | 824 | 615 |
| 已有详情图 | 715 | 746 | 715 | 746 |
| 缺详情图 | 133 | 102 | 109 | 78 |

- **已有研究信息**按 ID 计数。历史目录的 `officialName`、`series`、`year` 或 `size` 至少一项有非占位值，或本次有带证据的 `verified` 字段（含品牌），即计入。历史单独品牌、标题或故事不计。这个指标不能证明每个历史字段均已核实。
- **有可追溯来源**要求目录条目有有效的 HTTP(S) `source`、`source_url` 或 `url`，或附表至少一个已验证字段通过 `evidence` 引用本条的网页。候选链接、活动背景和本地图片均不计。起点的 194 是曾补过信息的件数，其中没有条目附有上述网页字段。旧估算的约 450 件未研究、约 194 件无来源与该口径不符。
- **核查覆盖**按 ID 去重后共 492 件，附表共记录 562 个不同的参考页面（含未采用的候选）。已核实 209 件，可能匹配 103 件，未能确认 180 件。后两类共 283 件，附表研究字段均留空。原有 194 件均已复查，其中 124 件获得字段证据，70 件仍缺可信来源。另有 332 件非唱片未形成核查记录。共 618 件非唱片仍缺至少一项，研究、来源和照片任务有交集，不宜相加。
- **剩余工作**受可辨识的实物信息限制。其余不少条目只有品牌和通用描述，或缺可辨识的标签、图案和型号。没有把未逐件核查的条目当作已排除。下一轮可优先提供洗标、货号、帽内标或购买链接。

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

起点逐行检查 `detail_images`，没有找到第 12 件其他非唱片缺图项。11 件由 5 件配饰和夹克、衬衫、毛衣、T 恤、下装、托特包各 1 件组成。24 张唱片使用网站专设占位界面，保留在全量统计中，排除在补图及待办范围外。

- 非帽类补图为 `batch2-131`、`batch2-133` 两条头带及 `cr-005` 短裤。每件均将实拍与该条目自身图片对照，部分零售照片为模特佩戴图。按原比例置于白色方形画布，个别原图裁掉周边空白或无关区域，输出 800 和 400 像素两档 RGB 静态 WebP。
- [逐件补图记录](photo_review.csv) 覆盖原始 109 件。剩余 78 件中，70 顶为帽子，8 件属其他类别。按资料状态分，3 件已核实，18 件可能匹配，57 件未能确认。例如 `batch2-063` 仅见多件合图，`batch2-150` 单品照五金色不确定，`batch2-213` 是新闻配图。三件都可核实资料，均保留缺图。没有用卡片、图层、房间截图或生成图补位。
- [研究附表](research.json) 以 ID 为键，另有 [CSV](research.csv)。`sources` 含网页地址、标题、查阅日期及比对图，`evidence` 列出每个已填字段的依据。年份若为活动或系列年份，以备注说明为准。未从转售尺码、装框规格或其他版本推定藏品尺寸。`detail_image` 含原始图片 URL、商品页、下载原件 SHA-256、站内路径与两档输出摘要。已逐件复算原件摘要，未将原件纳入版本库。旧商品页可能下架或跳转。

## 目录限制与需复核的差异

现有 `tools/checks/scope.py` 的 `detail_diff` 在详情资源变动时检查路径和目录内容。针对本分支的 12 月新增项，检查会将对比点调整为 `2009827`。对原有藏品，`stable_catalog()` 保留名称、品牌、系列、年份和尺寸，忽略 `detail_images`。试改原有条目的 `officialName` 会产生差异。因此相对本次起点，目录只给 31 件新增了 `detail_images`，前端仅同步资源版本号。**将研究信息合入目录需要所有者决定。**

普通新增路径（含 `reports/`、`data/backfill/` 和 `tools/` 根目录下的新脚本）不在该差异检查的放行范围内。因此在允许的 `tools/checks/` 下新增独立审计和核查脚本，将资料与报告放在本目录。既有检查、故事、占位文案、基线均未修改。

| 条目 | 复核原因 |
|---|---|
| `batch2-386` | 横款 Phone Sacoche 90 与旧款名及尺寸存在差异。 |
| `batch2-340` | 零售页用 Bugging，原名含 Snoozing。 |
| `today-412` | 图片和原款名指向 Petite Malle，展示名另有 Souple。 |
| `toys-018`、`toys-019` | 篮球的字母版与头像版说明可能互换。 |
| `today-496` | 商品页 M03681 为 Mini Trunk Pouch，目录写作 Mini Soft Trunk Coin Card Holder。 |
| `batch2-157` | 胸前特写为 Good Ape，目录写作 GoodBee。 |
| `today-093` | 卡片与图层为黑色带花饰上衣，既有详情图为海军蓝色翻领上衣。保留原图待复核。 |

## 批次与验证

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

[进度记录](progress.json) 包含以上 13 个工作批次的完整提交号、累计数量和逐项结果。第 8 批后机器内存不足造成中断，恢复后保留原有进度，按小组顺序取图并缩小后比对。网页图片搜索曾短暂限流，没有触发 ChatGPT 用量限制。保留本地 Git 已配置的作者 Toni Tang。全部提交仅在本地，未推送或部署。

每批均运行下列三项检查并通过。可在仓库根目录复跑。

```sh
python3 tools/checks/backfill_audit.py
python3 tools/checks/backfill_check.py
python3 tools/check_all.py --slow
```

- 专项核查通过。检查 ID、状态、逐字段来源、CSV 一致性、原有目录保护、复用、输出摘要及图片规格。新增 31 对，全部 1492 个详情文件均可解码。
- 网站慢检 25/25 通过。图鉴 18 区、824 张图片，破图、控制台错误和页面错误均为 0。68 个房间区域共 848/848 个弹窗通过。824 件非唱片可加载图片，含缺详情图时的既有回退图，另有 24 个唱片占位。848 个故事快照一致，含 809 个明确占位。
- [起点](audit_before.json) 可用审计脚本加 `--before` 重算。[完成后](audit_after.json) 与 [按 ID 待办](pending.json) 可用 `--backlog` 重算。待办只列非唱片。
