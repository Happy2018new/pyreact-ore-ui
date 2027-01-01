# Ore UI 三层转写准备索引

基线为国际基岩版 1.26.71 和仓库 `v2@303835e`。按已有清单覆盖 272 个基础组件、25 组中的 216 个界面条目。中间的 116 个模板由本次阅读源码后按输入、状态和回调归纳，同一页面可以组合多个模板，也可以直接调用控件。

## 从页面找到需要的实现

以游玩页为例。先查 `pages.play` 的入口 `index`、根符号 `xce` 和当前路由。选到 Realms 后，未登录分支会进入产品介绍，沿 `xce → qre → Vre → $re → AO` 找到 FAQ。此时再读 `accordion` 的默认值、标题事件与高度动画。网页样本 `33_logged_out` 有六个折叠标题，`33_faq` 点击第一个后仍在同一路由，内容区进入视口。已登录、已有 Realm 的样本走不同分支。

| 层次 | 从哪里查 | 读取方法 |
|---|---|---|
| 基础组件 | [组件源码](component_sources.json) · [T1 原始规格](elements_t1.json) · [资源](assets.json) | 以组件 ID 找 `components`，从 `anchors`、`registration_at`、`key_at` 回原件。对照原规格的 props、variants、states、CSS 和声音。用 `check` 找该项需核对的行为 |
| UI 模板 | [模板清单](ui_templates.json) | 以模板 ID 查 `inputs`、`components`、`state_and_callbacks`、代表性 `anchors` 和使用它的 `screens`。组件列表跨变体合并，具体分支按调用方选择 |
| 最终 UI | [页面规格](page_specs.json) · [T2 原清单](screens_t2.json) · [宿主协议](protocol_schema.json) | 以页面 ID 查 `open_and_check`、入口、声明、模板、控件、宿主候选和场景。原清单保留同 ID 的路由、前置条件、转场、494 项子标签或变体描述和全部查询 |
| 网页样本 | [入口和动作](web_scenarios.json) · [Play 专项](play.md) | 用页面的 `scenarios` 查 `fixtures`、`steps`、`observed`。用 `diagnostics` 查看异常与对照组。连续操作的 `play_scenarios` 指向 [Play 的 176 条专项场景](play.json) |

### 来源和依赖的读法

- `component_sources.files` 记录六个 JS 包、八份样式表、三份路由表、图集和 DDUI 归档的 SHA-256。入口名与文件名前缀对应。JS 位置从文件头按 UTF-16 代码单元从零计，`css_at` 定位入口样式表中首次出现的类选择器，按 Unicode 码点从零计。Play 专项早期 JS 位置沿用其文件内注明的码点单位。
- T1 包含菜单 106 项、局内 React 36 项、DDUI 34 项、Solid 42 项和 Editor 54 项。266 项有实现或声明锚点，另六项为 DDUI 点号组件，按对应 `mc-*` 注册位置查。144 项提取到直接默认值，35 个自定义元素有注册属性，202 项能把源码中的类名追到单独的入口 CSS。内嵌样式、共享令牌和运行时拼接的字段还要查 T1 原规格。
- `callbacks`、`lifecycle`、`bindings`、`operations` 按可定位的语句记录。75 项可直接或经主题令牌关联到资源，共 632 个不同的文件名。网页样本另读到 248 个资源名，两组都已和资源清单核对。实际取图要看条件、图集切片与数据绑定，不能按资源出现次数判断实例数。
- `inventory_components` 保留 T2 原有关系并统一为 T1 ID。`render_paths` 记录静态子元素调用到首个已识别控件的路径，`additional_nested_components` 补充更深的控件。`definition` 保存三棵原始 DDUI 布局树和 Solid 的演示、容器与背包布局，含行列、插槽、索引、属性和绑定。Editor 的 `#panel` 等片段用于标记面板，真正打开时从 `/editor` 触发事件或操作。
- 28 项 T1 没有出现在原 T2 的直接清单。11 项能从渲染路径找到，13 项从组合或注册映射找到，2 项由子控件依赖解释。`gameplay_react.panel_decoration` 和 `gameplay_react.ore_progress_bar` 只有声明或局部调用依据，尚未定位到具体页面消费它们的分支。保留入口供复查。
- `host_refs` 将 188 个条目关联到已有的 Facets、Queries 或命令组。另有 29 个 DDUI 条目带仓库既有的 IDA 地址。方法同名、数组 push 和路由 push 都可能出现，`navigation_candidates`、`protocol_candidates` 只用于定位语句。原始宿主注册与门控查 `cpp_router_and_facet_registries` 和 `ida_cpp_verification`。
- `sampled_component_signals` 取两轮都执行到的函数入口与当前页依赖的交集，并补入实际遇到的 Solid 标签。函数可能属于共享外壳、Provider 或 Hook。用对应 DOM、操作和调用参数确定具体表现。T1 的逐项复核要点和模板中的检查要求属于转写依据，网页实测范围由场景单独给出。

### 清单中的纠正

1. Play 旧页面清单合并后为 45 项，专项模板初稿为 40 项，交集 28 项。`play_review.differences` 给出全部 29 项单边引用的符号、引用位置和归属。未登录的 FAQ 和低存储量的进度条都有可达样本。响应式栏探针 `Woe → Eoe` 归入市场愿望单和查看更多，已从当前 Realms 组合中移出。
2. 两个 Editor 条目写作 `modal_dialog`。项目包的敏感词弹窗经 `rM → pA → Nb`，另一个 `pd` 返回值被丢弃。这里按菜单 `modal` 归一，局内 React 的同名能力单独追踪。
3. 局内 React 复选框旧证据混入了弹窗样式常量。交互从 `Dm`、`Nm` 追踪，灰色和白色勾图分别走 `Pm`、`_m`。
4. 从同一个模拟玩家进入权限页，世界列表的 `dG` 保留 `actorId`，好友列表的 `nH` 只在缺少其他标识时把它用作 `id` 的后备。两条入口分别请求 `loadPlayerPermissions("42")` 和 `loadPlayerPermissions("undefined")`。异常路径独立登记，移植前按目标玩家身份核对。局内邀请实测走 `inviteXboxPlayers`，参数为一个 XUID 数组。
5. 队伍列表的玩家主区进入资料页。创建或邀请队伍需要另外检查选择和确认。Editor 的结构面板要有 `structureList` 才有条目，选中后再读 `structureDataMap[id]` 才能进入完整详情。

## 网页证据的范围

官方 JS 由仓库离线 Harness 加载。用无头 Edge 在 1260×720、guiScale 2、zh_CN 下分别执行鼠标和触屏输入。每组从新文档进入两次。共 519 组输入方案，510 组常规和有意构造的边界样本，另有 9 组诊断。510 组中有 157 组含操作或事件，103 组在操作后记录了筛选保留的调用。相同观察合并为 `both`，54 组保留双端各自的结果。

| `web_scope` | 条目 | 证据 |
|---|---:|---|
| `sample` | 180 | 直接入口、页面或操作样本。以实际路由、文本、节点和请求为准。自动保存提示的直接入口只记录到路由 |
| `redirect` | 12 | 纯路由分发，记录目标和实际落点。另两个带界面的启动、故事跳转按有界面样本处理 |
| `outer` | 11 | 只到外层、提供器或相邻分支。见下方清单与每页 `limit` |
| `empty` | 3 | 调试抽屉和旧 React 容器、背包三个发行空入口 |
| `adapted` | 2 | Solid 新表单及其变体使用模拟查询转换。原始结构和转换规则同时保留，宿主映射另需实证 |
| `shared` | 4 | 操作栏、工具轨、状态栏和视口由编辑器工作区共同挂载。两种输入下均记录到相应根函数 |
| `source` | 4 | 两个局内错误页、编辑器敏感词提示、弃用加载弹窗只有源码依据 |

11 个外层样本涵盖加入失败和资格检查、两个入口的错误后备与弹窗管理器、输入图例、纹理预载、编辑器菜单退出、教程目标、非允许列表外链警告。实际结构帮助链接匹配 `cP`，直接调用 `navigateUri`。脚本错误分支 `215_tray` 则明确由测试动作触发。

静态清单中的 188 个已实现项、14 个跳转、4 个别名、5 个路由变体、5 个占位项描述官方发行包。200 项关联了模板，合计 284 条页面与模板关系。12 个纯跳转、3 个空入口和 1 个弃用声明没有增加模板。市场搜索已有标题壳和返回导航，因此保留外壳模板。

### 如何复用场景

- 从 `harness` 还原入口 HTML、查询参数和输入模式。先用 `createMockState` 建立默认数据，挂载前按 `fixture` 覆盖同名 Facet 或查询。键名括号限定查询首参，`each` 补到每个数组元素，`index` 覆盖指定下标。`editor_settings` 的内容作为对应设置键的 JSON 值。触屏沿用仓库中将 `core.input` 固定为 1 的初始化脚本。
- DDUI 按 `screenId` 选择原件。将 `{instanceId}` 替成 0 后把布局作为 `vanilla.CoreDataDrivenUIDefinitionQuery` 的 children。消息样本把 `fixture_notes.message_box` 的值写入对应实例。点号表单将 component 转为 tag，并把属性转换为带名称、类型和值的列表。
- `steps` 使用可见的 testid、精确文本或视口物理坐标，`nth` 从零开始。鼠标 click 与触屏 tap 分开执行。事件步骤中 `Editor::ServerUXEvents` 和 `ActionBar:Data` 的 payload 序列化为 JSON 字符串，其他事件按对象投递。`scroll_ancestors_to_end` 是准备滚动位置的步骤。
- `observed.routes` 含初始路由与每个动作后的落点，`after` 逐步记录增减的 ID、文字、CSS、请求和声音事件。ID、文字和样式为筛选后的短样本，`slots` 按容器给出最小索引、最大索引及数量。`(object)` 表示只知道对象参数存在。样本中的日期、随机图、动态 ID 和临时状态依赖数据。
- 以 `source_checks` 中 10 条有明确目标的规则为例，核对当前分支的内容区、参数、按钮提交路径或弹窗文本。设置页 `110_switch` 对应 `updateBoolean("gen-show-autosave", false)`。17 个容器和背包入口各点了一个可见槽位，鼠标依次下发 `handleSlotMousePress` 和 `handleSlotMouseRelease`，触屏下发 `handleSlotTouchRelease`。具体容器和索引从调用实参读取。
- `delivered_only` 出现在 6 组的个别步骤，包括带码加入、权限角色入口、切换快捷槽、日志可见性请求和两个脚本弹窗场景。这里仅能确认操作已投递。两轮有波动的字段列在 `runs.varying_fields`，包括待机和好友入口图片、时间戳、结构详情的节点次序与临时焦点占位。两轮结构覆盖确认和新标签标题均出现。
- 本机原始记录保存在 `.runtime/ore_preparation/capture` 与 `.runtime/ore_preparation/repeat`。后一次增加了命令组记录，故请求明细取后一次，两轮共同核对路由与结构信号。完整调用比对、动画时序、声音播放、真实宿主服务与网易引擎行为仍由对应验证环节裁决。网页启动参数关闭动画与声音播放，声音请求保留。

### 诊断样本与数据修正

| 样本 | 触发条件 | 对照 |
|---|---|---|
| `45_featured-creators` | 精选模板缺评分对象 | `45_data_featured_rating` |
| `45_owned-by-me` | 已拥有模板的内层对象缺名称和作者，出现 undefined | `45_data_owned` |
| `53_Saves` | 手动和自动备份缺资源包、行为包列表 | `53_data_save_packs` |
| `64_default` | 评论缺点赞数 | `64_data_liked_comments` |
| `86_dev-options` | Realm 开发页缺版本记录 | `86_data_developer_build` |
| `134_servers` | 旧版服务器列表为空值 | `134_data_legacy_lists` |
| `13_next` | 新手流程的三个实验都关闭 | `13_next_all` |
| `189_panel` | 操作帮助缺绑定分类数组 | `189_with_categories` |
| `137_game_peer_go` | 玩家列表入口丢失 actorId | `137_world_peer_go` |

## 模板目录

按组合职责划分。右列使用 [T2 原清单](screens_t2.md) 的条目号，具体 ID、代表性源码及使用方见[模板清单](ui_templates.json)。

| 模板 | 用途 | T2 条目号 |
|---|---|---|
| `main_home` | 主菜单与发现位 | 1 |
| `idle` | 待机覆盖层 | 2 |
| `social_legacy` | 旧版好友抽屉 | 3、138 |
| `social` | 社交抽屉与页签 | 3、18、31、33、87、137 |
| `friend_menu` | 玩家操作菜单 | 3、18、31、33、87、137 |
| `gifting_people` | 赠礼对象选择 | 4 |
| `gifting_purchase` | 赠礼确认与回执 | 5、6 |
| `achievement_catalog` | 成就进度与目录 | 7 |
| `achievement_detail` | 成就详情 | 8 |
| `onboarding_choices` | 新手模式与难度选择 | 9、12 |
| `account_summary` | 账号确认卡 | 10、41 |
| `onboarding_survey` | 教程反馈 | 11 |
| `onboarding_identity` | 角色与登录步骤 | 13、15 |
| `touch_choice` | 触屏操作方案 | 14、19、48 |
| `onboarding_summary` | 新手启动摘要 | 16 |
| `seed_picker` | 种子模板卡片 | 17 |
| `world_config` | 创建与编辑世界的设置骨架 | 18、86、87 |
| `world_packs` | 资源包与行为包管理 | 18、86、87 |
| `settings_items` | 设置值与动作行 | 18、86、87、110 |
| `world_start` | 进入世界与控制方式分流 | 19、33 |
| `realm_marketing` | Realms 产品介绍 | 20 |
| `market_shelf` | 市场商品与货架 | 21、116、119 |
| `realm_plans` | Realms 方案比较 | 22–25 |
| `realm_join` | 邀请码与加入请求 | 26、27、60 |
| `join` | 加入分流与联机警告 | 28–31、33、34、46、139、140 |
| `server_form` | 添加或编辑服务器 | 29、32、132、133 |
| `saved` | 已保存服务器与详情 | 30 |
| `servers` | 服务器目录和体验详情 | 31、33 |
| `play_shell` | 游玩页外壳 | 33 |
| `worlds` | 世界卡片、列表与分页 | 33 |
| `realms` | 游玩页 Realm 目录 | 33 |
| `pre_start_flow` | 启动步骤分发 | 35、39、40 |
| `pre_start_choices` | 首次启动偏好 | 36、38 |
| `safe_frame` | 安全区与数值校准 | 37、109 |
| `first_sign_in` | 首次登录引导 | 42、82 |
| `realm_reconcile` | 订阅恢复与过期提示 | 43、50 |
| `cloud_sync` | 云同步进度 | 44 |
| `world_catalog` | 从市场内容创建世界 | 45 |
| `system_prompt` | 移动流量与渲染距离提示 | 46、47 |
| `realm_target` | 订阅、槽位与上传目标 | 49、52、61、90 |
| `realm_help` | 帮助导航 | 51 |
| `realm_hub` | Realm 中心外壳 | 53 |
| `realm_saves` | 存档与覆盖管理 | 53、54 |
| `realm_members` | 成员、邀请与权限 | 53、55–57 |
| `stories_feed` | 故事动态与成员页 | 53、62、63 |
| `realm_checkout` | Realm 下单与完成页 | 58、59、91、92 |
| `stories_thread` | 评论与发布 | 64、69、70 |
| `stories_gate` | 故事入口门控 | 65–68、71 |
| `gallery` | 截图筛选与选择 | 70、88、96–99 |
| `inbox_content` | 消息详情与公告 | 72、85 |
| `stories_moderation` | 社区举报与管理 | 73、74、114、115 |
| `report` | 举报流程 | 73、76 |
| `network_error` | 断开、错误与封禁 | 75、94、95 |
| `sign_in_offer` | 功能登录提示 | 77–81 |
| `inbox` | 收件箱目录与偏好 | 83、84 |
| `world_realm` | Realm 世界编辑与版本 | 86 |
| `world_local` | 本地世界编辑操作 | 87–89、105 |
| `world_export` | 导出设置与确认 | 89 |
| `social_search` | 搜索与添加好友 | 93 |
| `profile_tabs` | 个人资料与社交关系 | 96 |
| `gallery_detail` | 截图详情与封面目标 | 100–102 |
| `account_unlink` | 账号解绑确认 | 103 |
| `social_permissions` | 世界玩家权限 | 104 |
| `storage_convert` | 世界迁移与结果 | 105、107、108 |
| `storage_browser` | 存储分类与批量选择 | 106 |
| `settings_groups` | 动态设置侧栏 | 110 |
| `settings_dialogs` | 设置副作用与重置 | 110 |
| `party_people` | 组队与邀请选择 | 111、112 |
| `party_prompt` | 派对提示分发 | 113 |
| `market_redeem` | 兑换与商品提示 | 117、120 |
| `market_search` | 市场搜索页壳 | 118 |
| `chat_menu` | 文字聊天操作菜单 | 121 |
| `editor_account` | 编辑器菜单账号与退出 | 132–134、147、148 |
| `editor_landing` | 编辑器项目与服务器选择 | 134 |
| `join_overlay` | 全局加入流程和失败提示 | 139、140 |
| `modal_host` | 全局弹窗栈与错误后备 | 141、142、145、146、153、156、214 |
| `global_chrome` | 全局提示与资源准备 | 143、144 |
| `death` | 死亡与复活进度 | 149 |
| `sleep` | 床上状态与离床操作 | 150 |
| `trade` | 交易等级与报价 | 151 |
| `trade_container` | 交易物品与面板布局 | 151、157 |
| `ddui_react` | 数据驱动节点解析 | 157–159 |
| `ddui_form` | 动态自定义表单 | 157、158 |
| `ddui_message` | 消息框按钮组 | 159 |
| `solid_form` | 新数据驱动表单 | 160、161 |
| `solid_demo` | 声明式控件示例面板 | 162 |
| `solid_shell` | 容器双面板与玩家物品区 | 162–179 |
| `solid_rename` | 铁砧输入与费用 | 163 |
| `solid_storage` | 可滚动储物容器 | 164、166、167、170、175、177 |
| `solid_smelting` | 熔炼与进度指示 | 165、171、176 |
| `solid_fixed` | 固定网格容器 | 168、169、173 |
| `solid_repair` | 砂轮加工 | 172 |
| `solid_loom` | 织布机与图案选择器 | 174 |
| `solid_crafting` | 合成格与配方书 | 178、179 |
| `solid_inventory` | 玩家装备与角色预览 | 179 |
| `editor_shell` | 编辑器工作区和启动门控 | 180、181、203 |
| `editor_viewport` | 视口与工具模式覆盖 | 180、182、200、202 |
| `editor_actions` | 操作托盘、工具轨和状态栏 | 180、184、186、187 |
| `editor_content` | 停靠区内容分发 | 180、188–196 |
| `editor_tutorial` | 教程遮罩和操作目标 | 180、199 |
| `editor_menu` | 脚本菜单与溢出区 | 183 |
| `editor_palette` | 快捷栏与调色板管理 | 185、192、193 |
| `editor_preferences` | 编辑器界面选项 | 188 |
| `editor_controls` | 操作帮助与快捷键设置 | 189、204 |
| `editor_logging` | 日志面板与通知 | 190、201 |
| `editor_structures` | 结构浏览与详情 | 191 |
| `editor_test` | 客户端调试面板与信息窗 | 194、198 |
| `editor_remote` | 远程属性与脚本面板 | 195 |
| `editor_windows` | 浮窗与介绍页 | 196–198 |
| `editor_picker` | 方块数据选择器 | 205 |
| `editor_script_modal` | 脚本请求弹窗 | 206 |
| `editor_update` | 更新信息窗 | 207 |
| `editor_palette_name` | 调色板命名 | 208 |
| `editor_structural_change` | 结构删除与覆盖 | 209、210 |
| `editor_tags` | 结构标签批量编辑 | 211、212 |
| `editor_guard` | 外链、敏感词与编辑器错误 | 213–215 |
