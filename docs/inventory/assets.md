# 步骤 1：国际版 Bedrock 1.26.71 Ore UI 全量资产、代码与 C++ 资源协议盘点报告

> **数据来源**：本机国际基岩版 `D:\Program\Minecraft`（`Version 1.26.7101.0`）全量静态提取（含 `.brarchive` 归档解包） + `Minecraft.Windows.exe.i64` IDA Pro 二进制逆向验证。
> **完整机读明细**：见同目录 [assets.json](assets.json)，由 [tools/extract_step1_assets.py](../../tools/extract_step1_assets.py) 确定性生成。

---

## 一、全量规模总览

| 资产 / 代码类别 | 数量 / 体积 | 关键说明 |
| --- | --- | --- |
| `hbui` 前端入口 HTML | **6** 个 | `index.html`, `gameplay.html`, `gameplay-react.html`, `gameplay-solid.html`, `editor-menu.html`, `editor-project.html` |
| `hbui` JS Bundle | **6** 个（5.82 MiB） | 覆盖菜单、Gameplay、React/Solid 局内、Bedrock Editor |
| `hbui` CSS / 主题样式表 | **8** 个（897.0 KiB） | 含 `menus-theme`（987 变量）与 `gameplay-theme`（915 变量） |
| 声明路由总数 (`routes*.json`) | **136** 条 | `routes.json` 130 + `routes-react.json` 2 + `routes-solid.json` 4 |
| `hbui/assets/` 独立视觉资产 | **631** 个（SHA-256 去重 **600**） | PNG 582, JPG/JPEG 28, GIF 16, SVG 2, WebM 3 |
| `hbui/atlas.json` 图集子图 | **662** 个（RGBA 去重 **612**） | `menus-atlas` 273 + `gameplay-atlas` 389；与独立目录 **0 重叠** |
| **`hbui` 视觉资产合计** | **1293** 项 | 独立资产 + 图集子图全部精确收录 |
| CSS `border-image` 九宫格规则与主题令牌 | **240** 条规则 + **1446** 项主题九宫格变量（涉及 **332** 张九宫格贴图） | 主题文件另含 **465** 项带 `url()` 的视觉令牌 |
| `hbui/fonts/` 字体文件 | **22** 个（**132** 条 `@font-face`） | 启动时全部经 `ui://hbui/fonts/<file>` 预注册到 Cohtml；不使用 `Mojangles.ttf` |
| 外部包 `resource_packs/oreui` | **29** 门语言 `.lang`（每门 **6287** 条词条） | 另含 `pack_icon.png` 与 `texts.brarchive` |
| 外部包 `resource_packs/script_ui` | **3** 个 DDUI 根模板 | 打包于 `ddui/root.brarchive`（`custom_form`, `mc_custom_form`, `message_box`） |
| 外部包 `resource_packs/editor` | **156** 张纹理/动图 + 29 `.lang` | 含 `textures/editor/` 103 项（含 `Workbench.gif`、`Data-Empty.png`）与 `brushes/` 7 项 |
| C++ 硬编码 `vanilla` UI 纹理 | **50** 张已精确解析 | 全部位于 `vanilla/__brarchive/textures/ui*.brarchive`（含新建世界缩略图、45 张心形 HUD、商城错误动图） |
| 生效 C++ 自定义 URL 协议 | **9** 个 | `ui://`, `pack://`, `id://`, `qr://`, `profile-img://`, `structure://`, `minimap://`, `geo-item://`, `paperdoll://` |

---

## 二、`data/gui/dist/hbui/` 全部代码、清单与样式文件

| 文件名 | 类别 | 大小 (Bytes) | 备注 |
| --- | --- | ---: | --- |
| `atlas.json` | `atlas_manifest` | 66,356 |  |
| `editor-menu-4634bf3632956ea939ae.js` | `js_bundle` | 808,079 |  |
| `editor-menu-4634bf3632956ea939ae.js.LICENSE.txt` | `license_notice` | 1,166 |  |
| `editor-menu-f4756edf749f353376ea.css` | `css_bundle` | 89,573 | 406 CSS 变量, 74 独立 URL |
| `editor-menu.html` | `html_entry` | 605 |  |
| `editor-project-30210ddd4aa19215e7ad.js` | `js_bundle` | 1,241,949 |  |
| `editor-project-30210ddd4aa19215e7ad.js.LICENSE.txt` | `license_notice` | 2,830 |  |
| `editor-project-c952e4286c5f9be2cb20.css` | `css_bundle` | 154,379 | 287 CSS 变量, 74 独立 URL |
| `editor-project.html` | `html_entry` | 611 |  |
| `gameplay-5676b62d55c3faa505e6.js` | `js_bundle` | 690,673 |  |
| `gameplay-5676b62d55c3faa505e6.js.LICENSE.txt` | `license_notice` | 1,166 |  |
| `gameplay-83f9972e658c3959acc6.css` | `css_bundle` | 88,070 | 460 CSS 变量, 71 独立 URL |
| `gameplay-atlas-45b4687cef3591385315.png` | `atlas_image` | 105,258 | 668x644 (RGBA) |
| `gameplay-react-7bc62d837e3a195bc6cc.css` | `css_bundle` | 82,677 | 460 CSS 变量, 71 独立 URL |
| `gameplay-react-b834e454e638f910f359.js` | `js_bundle` | 651,045 |  |
| `gameplay-react-b834e454e638f910f359.js.LICENSE.txt` | `license_notice` | 1,166 |  |
| `gameplay-react.html` | `html_entry` | 611 |  |
| `gameplay-solid-984d3ed77c6bade192ca.js` | `js_bundle` | 200,065 |  |
| `gameplay-solid-984d3ed77c6bade192ca.js.LICENSE.txt` | `license_notice` | 53 |  |
| `gameplay-solid-c229a04869e8c06efcf4.css` | `css_bundle` | 13,240 | 86 CSS 变量, 21 独立 URL |
| `gameplay-solid.html` | `html_entry` | 611 |  |
| `gameplay-theme-73c7801c2b4664cb356a.css` | `css_theme` | 148,927 | 915 CSS 变量, 297 独立 URL |
| `gameplay.html` | `html_entry` | 599 |  |
| `index-9694a7298a901e20d2f8.css` | `css_bundle` | 275,372 | 878 CSS 变量, 83 独立 URL |
| `index-a4f182116a64afbf2657.js` | `js_bundle` | 2,511,197 |  |
| `index-a4f182116a64afbf2657.js.LICENSE.txt` | `license_notice` | 1,202 |  |
| `index.html` | `html_entry` | 593 |  |
| `menus-atlas-1bae67cfb1a6d2b6e120.png` | `atlas_image` | 169,485 | 608x582 (RGBA) |
| `menus-theme-1cbf519b33a90decf96e.css` | `css_theme` | 66,257 | 987 CSS 变量, 129 独立 URL |
| `MGE` | `marker` | 0 | 0 字节标记文件（C++ 无专用加载器） |
| `NOTICE.txt` | `license_notice` | 38,796 |  |
| `routes-react.json` | `route_manifest` | 354 |  |
| `routes-solid.json` | `route_manifest` | 433 |  |
| `routes.json` | `route_manifest` | 11,328 |  |

### 图集清单 (`atlas.json`)

| 图集路径 | 物理尺寸 | 子图数 | 文件大小 | SHA-256 (前 12 位) |
| --- | --- | ---: | ---: | --- |
| `hbui/menus-atlas-1bae67cfb1a6d2b6e120.png` | 608×582 | 273 | 169,485 | `88c028e7f4b2` |
| `hbui/gameplay-atlas-45b4687cef3591385315.png` | 668×644 | 389 | 105,258 | `94aec79b76d9` |

### 字体清单 (`hbui/fonts/`)

> IDA 逆向确认（`sub_1466AD1E0`）：Cohtml 初始化时枚举 `data/gui/dist/hbui/fonts` 下所有文件并以 `ui://hbui/fonts/<filename>` 预注册；`DefaultStyleFontFamily = "Noto Sans"`，且启用了 **`--disableSDFonGPU`**（关闭 GPU SDF 字体渲染，这对离线逐像素对齐至关重要）。`data/fonts/Mojangles.ttf` 未注册进 Cohtml。

| 逻辑字体名 | 文件名 | 大小 (Bytes) | CSS 引用数 |
| --- | --- | ---: | ---: |
| `Minecraft-Five.otf` | `Minecraft-Five-48bb31479b149c60fce1.otf` | 20,480 | 6 |
| `Minecraft-Five-Bold.otf` | `Minecraft-Five-Bold-4ded82e93c412b44214c.otf` | 21,276 | 6 |
| `Minecraft-Seven.otf` | `Minecraft-Seven-66398119c2c20ee73019.otf` | 30,784 | 6 |
| `Minecraft-Seven-Pixel-Perfect-Bold.ttf` | `Minecraft-Seven-Pixel-Perfect-Bold-441887ea484ca8dd21be.ttf` | 59,504 | 6 |
| `Minecraft-Seven-Pixel-Perfect.ttf` | `Minecraft-Seven-Pixel-Perfect-c4a40eeafe74262cf141.ttf` | 68,032 | 6 |
| `Minecraft-Seven-Pixel-Perfect-Italic.ttf` | `Minecraft-Seven-Pixel-Perfect-Italic-6cf36e02e955c42a6e47.ttf` | 75,324 | 6 |
| `Minecraft-Seven-v4.ttf` | `Minecraft-Seven-v4-c172545dc1c7c7ec7951.ttf` | 60,240 | 0 |
| `Minecraft-Ten.otf` | `Minecraft-Ten-ed29a1bbe6a620b83378.otf` | 19,960 | 6 |
| `MinecraftFiveV3.ttf` | `MinecraftFiveV3-419aa83c75290901939c.ttf` | 55,020 | 6 |
| `MinecraftLegacyEmoji.ttf` | `MinecraftLegacyEmoji-fe50b0a2c6b54b0419ec.ttf` | 155,196 | 6 |
| `NotoSans-Bold.ttf` | `NotoSans-Bold-14d47103ac29b8628156.ttf` | 674,528 | 6 |
| `NotoSans-BoldItalic.ttf` | `NotoSans-BoldItalic-30174723424bca176f74.ttf` | 471,004 | 6 |
| `NotoSans-Italic.ttf` | `NotoSans-Italic-11442dc5b07ca48a17a5.ttf` | 470,472 | 6 |
| `NotoSansArabic-Regular.ttf` | `NotoSansArabic-Regular-9137a5e6b12b190e2757.ttf` | 250,880 | 6 |
| `NotoSansJP-Regular.otf` | `NotoSansJP-Regular-aaed512b00984a945133.otf` | 4,479,576 | 6 |
| `NotoSansKR-Regular.otf` | `NotoSansKR-Regular-8625bb7c3e1813759ad0.otf` | 4,559,524 | 6 |
| `NotoSansMerged-Regular.ttf` | `NotoSansMerged-Regular-5df70ade1ecaa8cdc5e2.ttf` | 5,431,900 | 6 |
| `NotoSansMongolian-Regular.ttf` | `NotoSansMongolian-Regular-f42004bf16291de5cc95.ttf` | 183,016 | 6 |
| `NotoSansSC-Regular.otf` | `NotoSansSC-Regular-a4317c614d07055b56ed.otf` | 8,368,828 | 6 |
| `NotoSansSyriac-Regular.ttf` | `NotoSansSyriac-Regular-1bff620a11af90ce5ddf.ttf` | 230,836 | 6 |
| `NotoSansTamilSupplement-Regular.ttf` | `NotoSansTamilSupplement-Regular-a407d551d98e42633a73.ttf` | 15,780 | 6 |
| `NotoSansTC-Regular.otf` | `NotoSansTC-Regular-2eeafb04c562f274e44b.otf` | 5,648,604 | 6 |

---

## 三、C++ Cohtml / Gameface 资源协议与加载机制（IDA 二进制真值）

总分发器为 `OreUI::ResourceHandler`（`cohtml::IAsyncResourceHandler`，vtable `0x1505B34D0` / `0x1505B3510`，注册入口 `sub_147358AB0`；已全局校验 `registerResourceHandler` 无任何外部调用点，且与 `OreUI::ImageQuery::_resolveImage` `0x14F0C8220` 一致）。

### 3.1 全部 9 个生效 URL 协议

| 协议 | Handler Vtable | `OnResourceRequest` | Stream 支持 | 解析与渲染规则 |
| --- | --- | --- | --- | --- |
| `ui://` | `0x1505ddad0` | `0x1479c52a0` | `0x1479c6340` | 1) Preloaded atlas lookup (hbui/atlas.json FNV-1a 64-bit map); 2) Trusted in-package active resource packs; 3) <appPackagePath>/gui/dist/<path> (HTTP Range 200/206/416). Supports ?filtering=point, GPU decode for jpg/jpeg/png/tga/bmp, Image-Origin header for gif. |
| `pack://` | `0x1505ddb30` | `0x1479c76a0` | `0x1479c98a0` | Special-cases pack://styling/data-driven-style.css (synthesized in memory from ddui/styling via 0x1479d64c0). Otherwise searches active ResourcePackStack (loose + .brarchive + subpacks), optionally filtered by ?packId=<uuid> and ?filtering=point. |
| `id://` | `0x1505ddbc0` | `0x1479ccf30` | `0x1479ce290` | Base-10 allowlist index into OreUI::ResourceAllowList: Tag 0 AppPackage file (sync + stream), Tag 1 UserData file (sync + stream; world thumbnails/screenshots/cached marketplace images), Tag 2 PackResourcePath (async image decode only). Supports ?filtering=point. |
| `qr://` | `0x1505ddb90` | `0x1479cbac0` | 否（返回 1） | Base-10 allowlist index into registered QR payload strings; parses ?foregroundColor=#RRGGBB & ?backgroundColor=#RRGGBB, rasterizes RGBA8 with Point filtering. |
| `profile-img://` | `0x1505ddb60` | `0x1479ca660` | 否（返回 1） | Base-10 allowlist index into profile descriptors; asynchronously fetches gamerpic/avatar and delivers RGBA GPU texture with Point filtering. |
| `structure://` | `0x1505ddbf0` | `0x1479d1460` | 否（返回 1） | Async Editor structure thumbnail renderer; rejects 'empty'; falls back to pack texture 'textures/editor/Data-Empty.png' with Point filtering. |
| `minimap://` | `0x1505ddb00` | `0x1479c6b30` | 否（返回 1） | Format minimap://<uuid>[_<width>x<height>]; truncates to 36-char UUID and binds live shared GPU render target via TextureManager (tag 1). |
| `geo-item://` | `0x1505b35c0` | `0x147362170` | 否（返回 1） | 3D offscreen item/block icon renderer (TextureManager tag 2). Params: width (default 50), height (default 50), id (default 0), bag (URL-encoded JSON PropertyBag), cache=retain (4 MiB LRU cache, 60-tick sweep, 600-tick idle TTL; disabled when id is set). |
| `paperdoll://` | `0x1505b35c0` | `0x147362170` | 否（返回 1） | 3D offscreen PaperDoll renderer (TextureManager tag 2, uncached). Params: width (default 50), height (default 50), id (default 0), reference_height (optional float > 0), bag (URL-encoded JSON PropertyBag; forces shrink_to_fit=true). |

### 3.2 已验证禁用或不存在的协议

| 协议 / 标识 | 状态 | 二进制核验证据 |
| --- | --- | --- |
| `http://` | `disabled` | Factory slot explicitly zeroed in sub_147242200 |
| `https://` | `disabled` | Factory slot explicitly zeroed in sub_147242200; remote OreUI::ImageQuery fetches outside Cohtml |
| `coui://` | `absent` | 0 occurrences in binary |
| `editor-event://` | `js_only_not_resource_handler` | 0 occurrences in C++ ResourceHandler; handled inside editor-project JS |
| `file://` | `not_resource_handler` | Only hyperlink formatting template in 0x15094aa7c |
| `MGE` | `no_dedicated_loader` | 0-byte marker file in hbui/; 0 occurrences in binary |

### 3.3 Cohtml 关键渲染、缩放与文件打包真值（步骤 4/5/6/7 逐像素对齐必备）

1. **字体与光栅化**：`DefaultStyleFontFamily = "Noto Sans"`，`DeveloperOptions = "--disableSDFonGPU"`，`PathTessellationThresholdRatio = 2.5f`，ICU 69 断行/双向文本由 `data/icu/partial.dat`（2.64 MB）驱动。
2. **缩放与视口**：`OreUI::View::resize` 直接按原始物理像素调用 `cohtml::View::Resize(w, h)`，不依赖 Cohtml zoom；逻辑缩放由 JS 读取 `core.device.display`（`displayWidth`, `displayHeight`, `guiScaleModifier`, `guiScaleBase`, `pixelsPerMillimeter`, `guiAccessibilityScaling`）与 `core.safeZone`（`safeAreaX/Y`, `screenPositionX/Y`）驱动根 `rem` 计算。
3. **图像上传与过滤**：`jpg/jpeg/png/tga/bmp` 在 C++ 侧经 `cg::ImageBuffer` 解码为预加载 `UserImageData`（默认 `Linear`，带 `?filtering=point` 时为最近邻 `Point`）；`gif` 透传原字节并附带 `Image-Origin: TopLeft/BottomLeft` 响应头；不使用 Cohtml `LiveViews`。
4. **`.brarchive` 透明归档格式（`sub_144ED8830`）**：16 字节头（`magic = 0x267052A0B125277D`、`uint32 count`、`uint32 version = 1`）+ `count × 256` 字节 TOC（`+0x00 uint8 nameLen`、`+0x01 name`、`+0xF8 uint32 offset`、`+0xFC uint32 size`）。`ui://` 与 `pack://` 均自动透明读取松散文件与 `.brarchive`。
5. **受信任包覆盖边界**：`ui://` 覆盖、`hbui/atlas.json` 与 `hbui/routes*.json` 合并仅允许 `*(uint8_t*)(ResourcePack + 152) == 1`（应用内置受信任包）；`pack://` 则允许全部激活资源包（并支持 `?packId=<uuid>`）。
6. **DDUI 动态样式表**：请求 `pack://styling/data-driven-style.css` 不读磁盘，由 `sub_1479D64C0` 从 `ddui/styling` 实时合成 `.ddui-style-id-<id>` CSS 变量规则（含 `url("pack://{}")` 与九宫格切片）。
7. **音频与本地化**：无 `core.sound` Facet，音频通过 `__commands__` 下的 `soundCommandGroup`（`play` / `fadeOut` / `isPlaying`）调用 `SoundEngine`（定义来自 `sounds.json` 与 `sounds/sound_definitions.json`，共 584 项定义）；本地化通过 `core.locale` + `coreTranslateCommandGroup`（`translate` / `formatDate` / `getHowLongAgoAsString`）读取资源包栈内 `texts/<lang>.lang`。

---

## 四、外部资源包与 C++ 硬编码纹理资产

### 4.1 专用外部资源包

| 资源包 | 路径 | 包含关键内容 |
| --- | --- | --- |
| `oreui` | `data/resource_packs/oreui` | 29 门语言 `.lang`（每门 6287 条 Ore UI 词条）+ `pack_icon.png` |
| `script_ui` | `data/resource_packs/script_ui` | `ddui/root.brarchive` 内 3 个 DDUI 根定义：`custom_form.json`, `mc_custom_form.json`, `message_box.json` |
| `editor` | `data/resource_packs/editor` | **156** 张编辑器纹理/GIF（`textures/editor/` 103 项含 `Workbench.gif`、`Data-Empty.png`，`brushes/` 7 项，`compass/` 9 项，`entity/` 5 项，`particles/` 1 项）+ 29 `.lang` |
| `editor-annotations` | `data/resource_packs/editor-annotations` | 29 门语言 `.lang` + `materials/ui.material` |

### 4.2 C++ 硬编码馈入 Ore UI 的 `pack://` 纹理（均已在 `vanilla` / `editor` `.brarchive` 中定位）

| 虚拟路径 / 模式 | C++ 地址 | 用途 |
| --- | --- | --- |
| `textures/ui/CreateNewProject.png` | `0x14ee7c470` | Create New World / Editor Project default thumbnail fallback |
| `textures/ui/CreateNewProject-Flat.png` | `0x14ee7c470` | Create New World / Editor Project flat template thumbnail fallback |
| `textures/ui/CreateNewProject-Void.png` | `0x14ee7c470` | Create New World / Editor Project void template thumbnail fallback |
| `textures/editor/Data-Empty.png` | `0x1479d0440` | structure:// empty/fallback thumbnail |
| `textures/editor/minimap/` | `0x147288e20` | Editor minimap marker/texture base prefix (no files shipped in 1.26.71 default packs) |
| `textures/ui/*heart*.png & textures/ui/hardcore/*heart*.png` | `0x14e676140` | Gameplay HUD hearts (normal/poison/wither/freeze/absorption + flash + half + hardcore variants) |
| `textures/ui/marketplace_error_graphic_anim_tree.png` | `0x1466271b0` | Marketplace error animated graphic (tree) |
| `textures/ui/marketplace_error_graphic_anim_water.png` | `0x146628c10` | Marketplace error animated graphic (water) |

### 4.3 `vanilla` 资源包可供 `pack://` / `geo-item://` 访问的纹理池统计（含 `.brarchive`）

| 目录前缀 | 总条目数 | 图片数 | JSON 数 |
| --- | ---: | ---: | ---: |
| `textures/ui/` | 2,038 | 1,649 | 383 |
| `textures/items/` | 472 | 471 | 0 |
| `textures/blocks/` | 703 | 703 | 0 |
| `textures/gui/` | 193 | 193 | 0 |
| `textures/entity/` | 399 | 399 | 0 |

---

## 五、完整性校验结论（步骤 1 验收）

- `hbui/assets/`（631，仅 6 张未被引用的示例图标：`hbui/assets/anvil-add2fae1bb2aec10dd8b.png, hbui/assets/bamboo_mosaic-2f99062ecea02c890eb0.png, hbui/assets/bundle-cceb96d6b9961063251f.png, hbui/assets/golden_apple-076f5d1505b5982f2139.png, hbui/assets/grass_block-fbea7d7f754c51b4ea00.png, hbui/assets/iron_ingot-41e74c8c257a33058d83.png`）与 `atlas.json`（662，**100% 全部被引用**）**零重叠**，共计 **1293** 项视觉资产，全部带有 SHA-256 与像素尺寸/切片元数据；
- 8 份 CSS 中全部 511 条独立 `url(...)` 引用（含 21 条 `ui://hbui/fonts/*`）均 100% 解析到对应文件或图集子图，**零悬空引用**；
- JS 中唯一非 `hbui` 本地资产路径 `styling/data-driven-style.css` 已通过 IDA 确认由 `pack://` 处理器动态合成，非缺失文件；
- C++ 全部 9 个自定义 URL 协议及硬编码外部纹理均已定位到具体地址与 `.brarchive`/松散文件路径，步骤 1 验收通过。
