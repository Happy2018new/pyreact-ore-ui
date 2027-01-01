# Play 转写前规格与真值索引

**来源范围**　Bedrock 1.26.71 的 `hbui/index.html`、JS、CSS、菜单主题、图集、路由表、仓库已有的宿主绑定记录，以及官方 Bundle 在离线 Harness 中的运行结果。对照基线为 `v2@303835e`。本轮的对象是 T2 中 `module_group=play` 的 12 项，另从 CreateNewWorld 和 EditWorld 进入共享社交抽屉。其余页面只追到被调用的接口或目标路由。

**交付状态**　已整理 40 种基础组件的引用、12 个模板和 42 组数据变体。176 条场景中，172 条从 Play 组的 12 个路由条目直接进入，4 条从创建和编辑世界进入共享抽屉。19 条使用触屏，22 条检查菜单标题与分组，34 条核对宿主方法调用次数和完整参数。各项可重叠。

**回放结果**　本次用无头 Edge 从清单逐条重开官方离线网页，最终 176/176 复现了各自的 `expect`。本机采集脚本与报告位于 `.runtime/play_source_study/verify.py` 和 `.runtime/play_source_study/replay.json`。该结果仅覆盖清单所列的网页断言。动效、声音和排印为独立样本。Pyreact、网易实机、真实账户和联机服务的运行结论需要各自的证据。

## 全仓复核补充

早期样本保留原来的 40 项组件引用和 176 条场景。全仓复核把旧 T2 与本样本的 29 项单边引用逐条定位。Realms 未登录分支挂载 FAQ 折叠栏，世界列表在存储空间紧张且可读容量时挂载进度条。早期列入 Realms 的响应式栏探针可追到市场愿望单与查看更多页面。转写时使用复核后的组合关系。见[准备索引](preparation.md)和 [play_review](ui_templates.json)。

[官方网页场景](web_scenarios.json)另补局内两项操作。世界页签经 `137_world_peer_go` 请求玩家 42 的权限。同样的身份从好友页签进入时，`nH` 没有透传 `actorId`，`137_game_peer_go` 记录了错误目标。邀请样本 `137_game_friend_go` 在两种输入下都向 `inviteXboxPlayers` 传递了单个目标的 XUID 数组。

## 如何查一条操作

用 `scenarios[].id` 找场景。以 `options_realms` 为例，从 Realms 进入时先确定当前 Realm，点社交，再点好友尾键。两步都保留 `/play/realms/realm-1?socialDrawerTab=people`。第二步必须出现目标玩家标题和有序菜单分组。这条路径可以区分“按钮有反馈”“打开资料”和“打开正确玩家的操作菜单”。[机器清单](play.json)

| 查什么 | 数据入口 |
|---|---|
| 官方源码与宿主 | `sources.hbui` 记录文件名和 SHA-256。按 `sources.symbols` 的唯一锚点或解码后 Unicode 字符偏移定位 JS。宿主地址来自 [既有 IDA 记录](protocol_schema.json) |
| 基础组件 | `templates.*.t1` 对接 [T1 清单](elements_t1.json) 的 Props、变体、CSS、声音。Play 特有取值在 `styles`、`typography`、`assets`、`layout_samples`、`social_geometry_px` |
| 模板与最终 UI | `templates` 按责任归纳共享结构，`screens` 按 [T2 路由 ID](screens_t2.json) 指向模板及源码。模板名用于检索，原始符号以锚点为准 |
| 数据条件与结果 | `fixtures`、`scenarios`、`menu_predicates`、`menu_options`。每个场景从独立浏览器上下文开始，保留显式步骤与期望 |
| 已有采集与缺口 | `batch1_states` 引用现有图节点，`cached_pc_controls` 标出复用记录，`open_items` 列出需进一步裁决的事项 |

### 复现约定

- 在 [官方离线 Harness](../../offline/harness/mock_data.js) 的 `createMockState` 返回后、挂载前应用场景指定的字段覆盖。Facet 和 core 直接更新，查询则更新指定参数对应的返回值。数组下标从零开始。`copy_index` 与 `rows` 表示复制指定样本后逐行覆盖，仅用于测试分页。
- 默认中文、1260×720、guiScale 2、局外、鼠标。触屏用 `input_method=1` 和真实浏览器触点。路由读取 `core:router:changed` 的栈顶，包含查询参数和片段。浏览器地址栏只反映初始 Harness URL。
- `click_testid` 和 `click_text` 使用可见目标的零基 `index`，默认首个，文本精确匹配。触屏执行 tap。`point` 是视口物理坐标，`fill` 指定输入框索引和值。`keyboard_changed` 在目标输入框仍然激活时执行 `window.engine.trigger("core:keyboard:changed", payload)`。后三者是采集动作，现有 StateSpec 执行器需要对应支持。
- `route_after_each_action` 按操作顺序核对中间路由。`expect` 描述最终的路由、标签、DOM 标识、分组顺序、禁用态或调用参数。`facet_call_once` 的前三项依次是接口、方法和第一个实参，后面的项依次是其他实参，零参调用只有前两项。宿主方法调用只证明请求发出。
- 在独立浏览器中改变输入数据，始终运行原版 Bundle。默认 Mock 的缺省值只代表该环境。要用相反的数据分支核实哪些行为会改变。

## 基础组件与视觉参数

| 对象 | 官方规则与采样 |
|---|---|
| 页面外壳 | `xce` 用 `R$` 挂好友抽屉入口，`rw.Column` 宽屏占 12 栏、窄屏 8 栏。主标签用 `Lte`，社交标签用 `FN`。选中态和未选中态分别取图标与皮肤 |
| 布局切换 | `Die` 用 `C_`，neutral60、bevel、高度参数 4.4、CSS 宽 4.8rem，两个 24×24 图标按列表状态切换。1260×720 时实测命中区 48×48 物理像素 |
| 好友行 | `YW` 的资料区与尾键分别响应。首行资料区 264×68，右侧尾键 68×68。离线头像灰化。用 `gamerTag` 和 `gamerIcon` 对接 SocialPlayer |
| 分组菜单 | `XU.Grouped` 去除空组，组内按生成顺序排列。内容 neutral80，分组 neutral60，滚动条非浮动。外边距见 CSS，内容内边距 0.8rem，组边框 0.2rem。单项 4.8rem，示例物理高度 48。超高时按整行减半行限制可视高度，尾部提示可滚动 |
| 抽屉 | `KS.Anchor.Right`，宽 37.6rem，单侧内边距 0.8rem。选中标签高 44，未选中 48。关闭后可能仍挂载，检查遮罩、命中与路由 |
| 文字和贴图 | `typography` 收录已有 Batch 1 五种页面状态的字号、行高、字距、颜色、阴影和字重样本。字体栅格差异按仓库约定处理。图集内条目按 `atlas.json` 的原坐标取值，独立图片按文件名查找。动态世界缩略图、头像、服务器图像取数据字段 |

动效按 `animations=1` 复采。抽屉开合平移 275 ms、ease-in-out，遮罩透明度 275 ms、ease-out。进入添加服务器时旧页 0 → −100%，新页 100% → 0，均为 400 ms。世界切到 Realms 时观察到 200 ms 的透明度动画。服务器多条 MOTD 每 5 秒轮换，数据改变时复位，卸载时清理定时器。声音读取 `soundLog`，开抽屉依次为 `random.click`、`ui.drawer_open`，点尾键和关闭菜单各有一次 `random.click`，点抽屉外部为 `ui.drawer_close`。静音采集记录请求，播放效果另验。[动效与声音样本](play.json)

## 共享模板和最终页面

### 社交抽屉与好友菜单

`_De` 按 `vanilla.parties` 在新版和旧版抽屉之间选择。新版由 `h$` 管理右侧抽屉和 `socialDrawerTab`，`b$` 持有当前玩家、标题与菜单开关。入口可由各页面提供。选中玩家时复制玩家数据并打开 `tG`，所有操作用本次选中对象。共享模板在不同页面必须有各自的入口测试。

1. 未明确选标签时，已在派对优先 Party，局内且启用世界玩家功能时可进入 World，其他情况进入 People。点标签以 replace 更新查询参数。搜索入口受登录状态控制，普通搜索去 `/add-friend/true`，空列表的搜索去 `/add-friend`。资料主操作带 xuid 或 platformId 到 `/profile/overview`。
2. `KH` 合并 Xbox、平台和好友的好友数据，筛选游玩历史。在线和离开归入在线，离线单列。具备加入条件的玩家可单独分组。按可加入、在线、离线的顺序合并分页，每页 15 条，计数来自切页前。在线组排序考虑游玩目标、收藏、派对及在线状态。换页滚回顶部，页数减少时回到有效页。
3. People 包含加载、空、离线、未登录、试用、受限、封禁、平台、订阅、临时网络和错误分支。加载超时阈值 10 秒。使用 16 条数据时第二页只剩 Test15。默认数据缺少 `relation`、`isBlocked`、`isMuted` 等关键字段。给 AlexCrafter 补 `relation=1` 后，“添加好友”变为“从收藏夹中移除”，同时出现“移除好友”。这与已有 C++ SocialPlayer 字段记录吻合。[绑定与 Mock 差异](protocol_schema.json)
4. `_j` 算出操作集合，非空且提供回调时显示尾键。`menu_options` 列出 16 个条件项，`activation_scenarios` 指向实际操作过该项的场景。这批样本记录了 14 项的操作。另两项局内操作见上方全仓复核补充。已满派对保留邀请项并禁用，非队长受限时隐藏，队长点队员可提升或移除。移除须再确认，传 `removeMember(xuid, block)`。点击举报带玩家标识和是否双向好友进入 `/player-report`。
5. `uH` 在尾键操作后写 `doNotShowFriendsListFTUE`。首次提示挡住第二个好友尾键中心时，点击该点命中提示。先开首行再关菜单，回到原坐标会打开第二人的选项。选择操作先关闭菜单。点菜单外部只关闭菜单，再点抽屉外部才回到底页。`menu_retargets_xuid` 先选 AlexCrafter，再选 NoorArchitect，检查拉黑调用只带第二人的 xuid。
6. 按行为而非按钮名绑定动作。原版 `unblock-option` 对应“拉黑”与 `block(xuid)`，`block-option` 对应解除屏蔽与 `unblock(xuid)`。好友举报提交前取消会返回原抽屉。

### 世界与启动

- `Oce` 用 replace 切换主标签。`/play` 重定向到 `/play/all`。本地只取 `allContentOwned`，可见顺序是 LAN、好友、本地。`dce`、`uce` 分别检查 LAN 权限、调试隐藏、封禁、多人权限与平台限制。标题使用过滤后的 LAN 和本地数量，加原始好友世界数。封禁夹具下标题为 5，卡片为 4，应分别记录。
- 网格依据容器实测宽度，取不到时回退窗口宽。扣除 0.8rem 后，四列门槛为 104.8rem，三列 78.2rem，两列 64.1rem。更窄时强制列表，切换键隐藏并禁用。其他宽度下偏好写回 `vanilla.screenSpecificOptions.playScreenWorldLayoutMode`。两种布局均每页 12 项，保留全局索引，翻页写入 `?page=` 并滚回顶部。第 13 个世界在第二页的索引为 12。
- 模板可用时，非试用账号点创建，联网进入 `/start-from-template/marketplace-pass`，离线进 `/start-from-template/owned-by-me`。试用账号直达创建页。模板不可用时，创建入口和从内容创建入口分开，后者显示不可用弹窗。Win32/UWP 非试用账号可导入，调用 `worldTransfer.importWorld.run()`，成功或用户中断后清理结果。
- 本地编辑先按需同步，清理任务状态，再携带编码后的世界 ID 跳转编辑页。启动按 `w1` 的优先顺序检查派对容量、发布设置、触屏方案、存储不足、跨平台皮肤、实验版本和升级提示。提醒取消不启动。继续时按需同步，清理旧结果后调用 `worldStartup.startLocalWorld(id)`。升级路径另有备份后启动。存储提示涉及双存储、旧版世界、容量和关闭偏好，链接可到 `/settings/storage`。
- 普通 LAN 与好友卡分别进入 `/online-play-warning/LAN/{id}` 和附带 `isFriendWorld=true` 的路径。已确认安全提示时可直接进入加入逻辑。好友的目标可能属于 Realm，须同步检查 `realmId` 和相应功能开关。

### Realms

- 共享 `N7` 先判断离线和试用，再看平台登录、MSA、家长控制、封禁、多人权限、订阅和平台限制。Realms 的分支由 `qre` 映射到错误、提示、禁用入口、展示页或内容页。加载失败与指定 ID 无效是两个状态。
- `Oae` 先考虑过期、关闭、所有权和在线玩家，再拆分自有与已加入列表。默认优先选自有首项，其次选已加入首项。切换选项用 replace 写回 ID，再次选中同项不跳转。宽布局左右占 4/8 栏，窄布局 3/5 栏。无 Realm 转到展示页，另有未使用订阅、预览和权益恢复提示。
- 邀请计数大于零才显示侧栏邀请按钮，目标为 `/inbox/invites`。添加或加入弹出选项，发行版提供订阅、加入和了解更多，预览版只提供后两项。分别请求 `/realms-plan-picker`、`/join-realms-server`、`/realms-pdp`。采集记录网页发出的请求，原生宿主如何按版本分流待核实。
- 详情 Hub 目标为 `/realms/{id}/hub`，故事未读量控制角标。自有详情的“了解更多”携带 `tab=Settings&item=Learn+More`。主操作依过期、关闭、满员和权限决定续订、重新开放、游玩或禁用。Pro 且仅编辑模式还可禁用游玩。默认夹具中自有满员仍能游玩，已加入且关闭则禁用。

### 服务器及表单

- `mc-servers-tab-v2` 决定动态布局或旧版。新版按 `mc-servers-tab-layout-id` 和布局查询的 FAB 顺序渲染。离线或试用替换内容，部分登录或权限提示与内容共存。布局加载失败或完成后为空时显示错误。允许手动添加时显示添加入口，已保存列表非空时再显示“我的服务器”。
- 首屏主操作进入第三方服务器加入流程。普通卡片需要非空 `experienceId` 与 `linksTo.id`。默认 OP SMP 缺少后者，点击保留原页。补入示例布局 ID 后跳转 `/play/servers/experience/{experienceId}/{layoutId}`。详情页取布局首个 FAB 的 `experiencePdp`，包含主图、描述、活动及 10:3 横幅。`server_card_linked` 只核对跳转。`server_pdp` 另提供详情数据，检查标题、创建者和首条每日消息。`server_pdp_go` 核对传给第三方联机警告的 ID。
- 已保存页选择首项并请求 `networkWorldDetails.loadNetworkWorldDetails(id, External)`。等待详情就绪后显示名称、可选描述、隐藏的地址和端口。点显示先确认，确认后显示，隐藏或切换服务器重设。编辑路径为 `/play/servers/{id}/external/edit`。
- 表单默认端口 19132。失焦时空或非数字回到 19132，大于 65535 收到 65535，数字 0 在该层保留。名称与地址经过内容过滤。窄屏把操作区放在页脚。新增读写待提交草稿，编辑读取网络详情。带修改返回时新增可丢弃或停留，编辑可丢弃或保存。删除先确认。编辑和删除将 ID 传入 `parseInt`，需要数值型测试 ID。
- `ju` 订阅 `core:keyboard:changed`，输入组件在当前输入框激活时读取值并触发变更回调。离线对照中，单独填入名称与地址可见文字，提交却得到 `addExternalServerWorld("", "", 19132)`。每次填入后向激活的输入框补发宿主事件，`input_bridge` 得到 `addExternalServerWorld("Test", "example.invalid", 19132)`，`input_bridge_back` 返回时出现放弃修改确认。转写时应检查实际提交参数和修改状态。
- 提交成功和错误分开处理。新增返回已添加 ID 时进入相应服务器，缺 ID 时回退。添加并开始再检查外部 IP 安全提示和流量条件。默认夹具的 `addedServerId=null` 会产生 `external/null`，不能作为有效连接目标。用预填草稿和 ID 42 检查实际提交参数与后续路由。

### 加入警告和系统页

`TAe` 区分 external、third-party、realm、LAN 与好友世界。external 使用 IP 安全偏好，其余使用线上安全偏好。确认后再判断移动数据。相同蜂窝网络条件下，本地 LAN 可继续，局外好友世界及 Realm 显示流量提示。选择仅此一次后交给加入流程，取消或卸载处理许可，防止重复加入。直接进入 `/join-experience/{experienceId}` 时先校验 UUID。

独立移动数据弹窗可写 `useMobileDataOnce` 或请求设置页。渲染距离警告提供恢复推荐或保留当前值，两者都会清掉提示标记。触屏方案页切换预览，确认写回方案并关闭下次提示。携带世界 ID 时还要检查世界所有权和启动前置条件。

## 已定位的交付缺口

| 位置 | 证据与影响 |
|---|---|
| 社交宿主 | 当前基线的行尾键把 `_friend_menu` 交给外部 `mut`，Play 只处理 `_toast`。抽屉自己已经持有菜单状态。每个宿主都应核对所选玩家和菜单结果。[共享抽屉](../../oreui/templates/_worlds_edit_social.py) · [Play 宿主](../../oreui/templates/play_screen.py) |
| 默认页面动作 | 创建入口默认打开通用创建页，Realm 邀请、Hub、加入、服务器等部分默认路径只给出提示。调用方可覆盖回调，默认接线仍需逐项对照。[世界](../../oreui/templates/_play_worlds.py) · [Realms](../../oreui/templates/_play_realms.py) · [服务器](../../oreui/templates/_play_servers.py) |
| 采集缓存 | PC 的 Realms、自有切换到已加入、服务器三个状态各复用三项顶部记录。缓存键忽略来源路由。独立重走时社交抽屉保留来源路径，点世界标签也确实发生切换。缓存只证明同名控件曾被探测。[因果采集器](../../tools/extract_checkpoint_a_oracle.py) |
| 机器断言 | 已有 EditWorld 来源的好友菜单采集。Batch 1 仍缺各宿主独立进入菜单的图节点。现有目标文案核对只面向部分 EditWorld 和 Settings 路径，目标变更需要独立断言。新增规格尚未注册为 Pyreact 回归门禁。[现有比对逻辑](../../tools/verify_closed_loop.py) |
| 数据与输入 | 离线执行器需要补发键盘变更事件。宿主对 `setPendingServer` 的跨页持久化效果待核实。关闭服务器新版开关时，默认数据触发读取 `null.length` 的异常。给 `creatorExperiences` 与 `featuredExperiences` 提供数组后异常消失。`server_legacy_data` 已核对推荐项 ID 为 1 时的详情请求，旧版其他分支待补。 |
| 需要宿主证据 | 网络、购买、真实账户持久化、云同步、原生路由分流、设备限制和局内专属权限尚有分支只追到 JS 接口。模拟输入与真实服务结果分开登记。 |

## 可复用的设计经验

从 Play 的复用关系可以归纳三条供新页面使用的经验。菜单状态和目标数据放在能同时管理列表与弹层的容器，页面提供外部动作。保留同一数据的不同布局时共享选择、分页和目标 ID。单个操作有多条合法去向时，把前置数据和终点一起提供给开发者。具体新页面是否沿用这些组合，由其交互需求决定。
