/* ==========================================================================
 * Bedrock 1.26.71 Ore UI — Realms T2 Mock Data & Verified Asset Catalog
 * Grounded in offline/harness/mock_data.js & D:\Program\Minecraft\data\gui\dist\hbui
 * ========================================================================== */

import type { T2MockPreset } from '../types';

export const REALMS_ASSETS = {
  splashHero: '/hbui/assets/RealmsSplashImage-b1b9273db014c55c54a2.jpg',
  realmsLogo: '/hbui/assets/minecraft-realms-logo-5a44873eee8ad1c6e5aa.png',
  realmsTitleImage: '/hbui/assets/RealmsTitleImage-517ec17acdae298fbccc.png',
  realmsKeyArt: '/hbui/assets/realms_key_art-d0a3f9fcc7bd4a97c658.png',
  coreBanner: '/hbui/assets/realms-core-banner-image-d960f675ab3066286119.png',
  plusBanner: '/hbui/assets/realms-plus-banner-image-74c840233d67065e784d.png',
  proBanner: '/hbui/assets/realms-pro-banner-image-1e6b243af752382ba658.png',
  promoPersistent: '/hbui/assets/PersistentMultiplayerWorlds-880a4c87505453a232a5.png',
  promoFreeMembers: '/hbui/assets/MembersPlayFree-265a91b2dbbf57048dec.png',
  promoPlusContent: '/hbui/assets/AdditionalContentWithRealmsPlus-2567d0ea8095b484c6e8.jpg',
  promoPerks: '/hbui/assets/AdditionalPerksIncludedWithRealms-1153c4cfd063f6dbea4d.jpg',
  realmCreated: '/hbui/assets/RealmCreated-10a261101b087061a8da.png',
  realmsBadgeArt: '/hbui/assets/realms-204a4dbad50fb7a66c4a.png',
  realmsDefaultThumb: '/hbui/assets/realms_default_image-e7bc094bdf77e622b703.jpg',
  realmsEmpty: '/hbui/assets/Realms-Empty-714f9275b786d6ffa804.png',
  realmsMissing: '/hbui/assets/Realms-Missing-84884319b654eeae4011.png',
  membersEmpty: '/hbui/assets/members-empty-320294d3b2376f2da601.png',
  noSavesArt: '/hbui/assets/no-saves-found-art-13b1c9a798799322e5d1.png',
  noWorldsArt: '/hbui/assets/no-worlds-yet-art-446b1f244c652ef1c166.png',
  noInternetArt: '/hbui/assets/no-internet-art-53f294e4a76adfdada67.png',
  slotSwitch: '/hbui/assets/SlotSwitch-f6f21bc26b908762b2ba.png',
  emptySlotBig: '/hbui/assets/emptyRealmSlotBig-174b3e1ac62d8732ed96.png',
  slot0: '/hbui/assets/slot0_placeholder-114381ff0572a6e6e9c3.png',
  slot1: '/hbui/assets/slot1_placeholder-d4f66fd53755f5b92769.png',
  slot2: '/hbui/assets/slot2_placeholder-34477fbf9bb7f572d99b.png',
  timelineOptIn: '/hbui/assets/timeline-opt-in-cf8cede534faf5afd81b.png',
  mppLogoSlim: '/hbui/assets/mpp_banner_logo_slim-dafc89cfc6a10f26b269.png',
  previewLogo: '/hbui/assets/minecraft-preview-logo-2d9460066a7d2fddd17b.png',
  hardcoreHeart: '/hbui/assets/hardcore-heart-4e8a8866426c2f94f270.png',
  worldFancy: '/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg',
  worldOverworld: '/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg',
  worldWater: '/hbui/assets/preset-WaterWorld-d22e6408bc068ec18f20.jpeg',
  steveThumb: '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
  alexThumb: '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
  defaultAvatar: '/hbui/assets/no-player-profile-d13a75350a6a889e7e8b.png',
  screenshots: [
    '/hbui/assets/screenshot_1-48404d5a8f0097356091.jpg',
    '/hbui/assets/screenshot_2-7c721593cd419875cf29.jpg',
    '/hbui/assets/screenshot_3-9dd41022b2ee8d8c2c08.jpg',
    '/hbui/assets/screenshot_4-72ff980d133dc323944c.jpg',
    '/hbui/assets/screenshot_5-5636d6b539bf7f23759d.jpg',
    '/hbui/assets/screenshot_6-380c0205af54e86438ac.jpg',
    '/hbui/assets/screenshot_7-6cfec1e1e1009ea73447.jpg',
    '/hbui/assets/screenshot_8-b5f240429090c0ddd613.jpg',
  ],
} as const;

export interface MockRealmSummary {
  readonly id: string;
  readonly name: string;
  readonly slotName: string;
  readonly description: string;
  readonly friendlyId: string;
  readonly inviteCode: string;
  readonly ownerName: string;
  readonly isOwner: boolean;
  readonly tier: 'core' | 'plus' | 'pro';
  readonly isPreview?: boolean;
  readonly isHardcore?: boolean;
  readonly closed: boolean;
  readonly expired: boolean;
  readonly daysLeft: number;
  readonly activePlayers: number;
  readonly maxPlayers: number;
  readonly unreadStoryCount: number;
  readonly gameMode: string;
  readonly thumbnail: string;
}

export const MOCK_REALMS: readonly MockRealmSummary[] = [
  {
    id: 'realm-1',
    name: '星辉筑梦领域',
    slotName: '翡翠山谷主城',
    description: '10人协作生存与红石工程常驻领域 · Realms Plus',
    friendlyId: 'STAR-1001',
    inviteCode: 'realms.gg/STAR-1001-X9K',
    ownerName: 'SteveBuilder',
    isOwner: true,
    tier: 'plus',
    isHardcore: false,
    closed: false,
    expired: false,
    daysLeft: 24,
    activePlayers: 3,
    maxPlayers: 10,
    unreadStoryCount: 2,
    gameMode: '生存',
    thumbnail: REALMS_ASSETS.screenshots[0],
  },
  {
    id: 'realm-2',
    name: '好友生存联机服',
    slotName: '下界冒险第三季',
    description: '周末联机探险与村庄建造 · 好友共筑家园',
    friendlyId: 'FRND-2048',
    inviteCode: 'realms.gg/FRND-2048-M2P',
    ownerName: 'AlexCrafter',
    isOwner: false,
    tier: 'plus',
    isHardcore: false,
    closed: false,
    expired: false,
    daysLeft: 14,
    activePlayers: 2,
    maxPlayers: 10,
    unreadStoryCount: 1,
    gameMode: '生存',
    thumbnail: REALMS_ASSETS.screenshots[1],
  },
  {
    id: 'realm-3',
    name: '极限深渊挑战领域',
    slotName: '孤岛极限生存',
    description: '单条命极限模式 · 考验团队配合与谨慎探索',
    friendlyId: 'HARD-7777',
    inviteCode: 'realms.gg/HARD-7777-HC1',
    ownerName: 'NoorArchitect',
    isOwner: true,
    tier: 'core',
    isHardcore: true,
    closed: false,
    expired: false,
    daysLeft: 18,
    activePlayers: 1,
    maxPlayers: 2,
    unreadStoryCount: 0,
    gameMode: '极限',
    thumbnail: REALMS_ASSETS.screenshots[3],
  },
];

export const MOCK_PREVIEW_REALMS: readonly MockRealmSummary[] = [
  {
    id: 'preview-realm-1',
    name: '星辉筑梦领域 · Preview 测试服',
    slotName: '快照 1.26.80 新特性验证',
    description: '与星辉筑梦领域绑定的免费 Preview / Beta 测试领域',
    friendlyId: 'PREV-1001',
    inviteCode: 'realms.gg/PREV-1001-BETA',
    ownerName: 'SteveBuilder',
    isOwner: true,
    tier: 'plus',
    isPreview: true,
    closed: false,
    expired: false,
    daysLeft: 24,
    activePlayers: 1,
    maxPlayers: 10,
    unreadStoryCount: 0,
    gameMode: '创造',
    thumbnail: REALMS_ASSETS.worldOverworld,
  },
];

export interface MockRealmSlot {
  readonly id: number;
  readonly label: string;
  readonly worldName: string;
  readonly gameMode: string;
  readonly difficulty: string;
  readonly sizeText: string;
  readonly lastPlayed: string;
  readonly isActive: boolean;
  readonly isEmpty: boolean;
  readonly isHardcore?: boolean;
  readonly thumbnail: string;
}

export const MOCK_REALM_SLOTS: readonly MockRealmSlot[] = [
  {
    id: 0,
    label: '世界槽位 1',
    worldName: '翡翠山谷主城',
    gameMode: '生存模式',
    difficulty: '普通',
    sizeText: '48.6 MB',
    lastPlayed: '刚刚',
    isActive: true,
    isEmpty: false,
    thumbnail: REALMS_ASSETS.screenshots[0],
  },
  {
    id: 1,
    label: '世界槽位 2',
    worldName: '红石工坊实验室',
    gameMode: '创造模式',
    difficulty: '和平',
    sizeText: '24.2 MB',
    lastPlayed: '2 天前',
    isActive: false,
    isEmpty: false,
    thumbnail: REALMS_ASSETS.screenshots[2],
  },
  {
    id: 2,
    label: '世界槽位 3',
    worldName: '远古遗迹冒险剧本',
    gameMode: '冒险模式',
    difficulty: '困难',
    sizeText: '61.8 MB',
    lastPlayed: '1 周前',
    isActive: false,
    isEmpty: false,
    thumbnail: REALMS_ASSETS.screenshots[4],
  },
];

export type MockMemberRole = 'owner' | 'admin' | 'player';
export type MockMemberPermission = 'visitor' | 'member' | 'operator';

export interface MockRealmMember {
  readonly xuid: string;
  readonly gamertag: string;
  readonly avatar: string;
  readonly status: 'in_game' | 'online' | 'offline';
  readonly statusLabel: string;
  readonly role: MockMemberRole;
  readonly permission: MockMemberPermission;
  readonly optedInStories: boolean;
  readonly lastSeen: string;
  readonly playTimeHours: number;
}

export const MOCK_REALM_MEMBERS: readonly MockRealmMember[] = [
  {
    xuid: '2535412345678901',
    gamertag: 'SteveBuilder',
    avatar: REALMS_ASSETS.steveThumb,
    status: 'in_game',
    statusLabel: '正在领域中游玩',
    role: 'owner',
    permission: 'operator',
    optedInStories: true,
    lastSeen: '当前在线',
    playTimeHours: 142,
  },
  {
    xuid: '2535498765432100',
    gamertag: 'AlexCrafter',
    avatar: REALMS_ASSETS.alexThumb,
    status: 'in_game',
    statusLabel: '正在领域中游玩',
    role: 'admin',
    permission: 'operator',
    optedInStories: true,
    lastSeen: '1 分钟前',
    playTimeHours: 98,
  },
  {
    xuid: '2535498765432101',
    gamertag: 'NoorArchitect',
    avatar: REALMS_ASSETS.steveThumb,
    status: 'online',
    statusLabel: '在线 · 主菜单',
    role: 'player',
    permission: 'member',
    optedInStories: true,
    lastSeen: '18 分钟前',
    playTimeHours: 64,
  },
  {
    xuid: '2535498765432102',
    gamertag: 'KaiExplorer',
    avatar: REALMS_ASSETS.alexThumb,
    status: 'offline',
    statusLabel: '离线',
    role: 'player',
    permission: 'member',
    optedInStories: false,
    lastSeen: '12 小时前',
    playTimeHours: 31,
  },
  {
    xuid: '2535498765432103',
    gamertag: 'SunnyRedstone',
    avatar: REALMS_ASSETS.defaultAvatar,
    status: 'offline',
    statusLabel: '离线',
    role: 'player',
    permission: 'visitor',
    optedInStories: false,
    lastSeen: '3 天前',
    playTimeHours: 9,
  },
];

export interface MockStoryPost {
  readonly id: string;
  readonly authorXuid: string;
  readonly authorGamertag: string;
  readonly authorAvatar: string;
  readonly authorRole: MockMemberRole;
  readonly body: string;
  readonly image?: string;
  readonly timeAgo: string;
  readonly likes: number;
  readonly liked: boolean;
  readonly commentCount: number;
  readonly isNew?: boolean;
  readonly isMilestoneEvent?: boolean;
  readonly milestoneBadge?: string;
}

export const MOCK_REALM_STORIES: readonly MockStoryPost[] = [
  {
    id: 'story-1',
    authorXuid: '2535412345678901',
    authorGamertag: 'SteveBuilder',
    authorAvatar: REALMS_ASSETS.steveThumb,
    authorRole: 'owner',
    body: '今天和 AlexCrafter 一起完成了翡翠山谷主城钟楼和全自动村民交易所！欢迎大家来广场打卡领附魔书。',
    image: REALMS_ASSETS.screenshots[0],
    timeAgo: '30 分钟前',
    likes: 6,
    liked: true,
    commentCount: 3,
    isNew: true,
  },
  {
    id: 'story-event-1',
    authorXuid: '2535498765432100',
    authorGamertag: 'AlexCrafter',
    authorAvatar: REALMS_ASSETS.alexThumb,
    authorRole: 'admin',
    body: '领域里程碑达成：击败末影龙并点亮主城第一座满级信标！',
    image: REALMS_ASSETS.screenshots[5],
    timeAgo: '3 小时前',
    likes: 9,
    liked: true,
    commentCount: 2,
    isNew: true,
    isMilestoneEvent: true,
    milestoneBadge: '领域事件 · 里程碑',
  },
  {
    id: 'story-2',
    authorXuid: '2535498765432100',
    authorGamertag: 'AlexCrafter',
    authorAvatar: REALMS_ASSETS.alexThumb,
    authorRole: 'admin',
    body: '下界蓝冰高速枢纽已全线贯通，从主城传送门到末地要塞只需 45 秒！注意拐弯减速。',
    image: REALMS_ASSETS.screenshots[1],
    timeAgo: '4 小时前',
    likes: 4,
    liked: false,
    commentCount: 1,
  },
  {
    id: 'story-3',
    authorXuid: '2535498765432101',
    authorGamertag: 'NoorArchitect',
    authorAvatar: REALMS_ASSETS.steveThumb,
    authorRole: 'player',
    body: '东区河岸搭建了全自动甘蔗与骨粉农场，产出直接通向仓库一楼木桶，需要纸张和烟花的自取。',
    image: REALMS_ASSETS.screenshots[2],
    timeAgo: '1 天前',
    likes: 5,
    liked: true,
    commentCount: 0,
  },
];

export interface MockStoryComment {
  readonly id: string;
  readonly storyId: string;
  readonly authorGamertag: string;
  readonly authorAvatar: string;
  readonly body: string;
  readonly timeAgo: string;
}

export const MOCK_STORY_COMMENTS: readonly MockStoryComment[] = [
  {
    id: 'cmt-1',
    storyId: 'story-1',
    authorGamertag: 'AlexCrafter',
    authorAvatar: REALMS_ASSETS.alexThumb,
    body: '钟楼夜景配光影太震撼了，我把屋顶铜块也做了打蜡防氧化！',
    timeAgo: '15 分钟前',
  },
  {
    id: 'cmt-2',
    storyId: 'story-1',
    authorGamertag: 'NoorArchitect',
    authorAvatar: REALMS_ASSETS.steveThumb,
    body: '今晚上线帮你们接上整点红石音符盒报时电路！',
    timeAgo: '6 分钟前',
  },
  {
    id: 'cmt-3',
    storyId: 'story-1',
    authorGamertag: 'KaiExplorer',
    authorAvatar: REALMS_ASSETS.alexThumb,
    body: '刚采了一箱海晶灯，等下送去广场照明用。',
    timeAgo: '2 分钟前',
  },
];

export interface MockTimelineSession {
  readonly xuid: string;
  readonly gamertag: string;
  readonly avatar: string;
  readonly isOnline: boolean;
  readonly blocks: readonly { readonly startPct: number; readonly widthPct: number; readonly label: string }[];
}

export const MOCK_TIMELINE_SESSIONS: readonly MockTimelineSession[] = [
  {
    xuid: '2535412345678901',
    gamertag: 'SteveBuilder',
    avatar: REALMS_ASSETS.steveThumb,
    isOnline: true,
    blocks: [
      { startPct: 34, widthPct: 16, label: '08:15 - 12:00' },
      { startPct: 72, widthPct: 22, label: '17:20 - 当前' },
    ],
  },
  {
    xuid: '2535498765432100',
    gamertag: 'AlexCrafter',
    avatar: REALMS_ASSETS.alexThumb,
    isOnline: true,
    blocks: [
      { startPct: 40, widthPct: 14, label: '09:30 - 12:50' },
      { startPct: 76, widthPct: 18, label: '18:10 - 当前' },
    ],
  },
  {
    xuid: '2535498765432101',
    gamertag: 'NoorArchitect',
    avatar: REALMS_ASSETS.steveThumb,
    isOnline: false,
    blocks: [
      { startPct: 54, widthPct: 15, label: '13:00 - 16:30' },
    ],
  },
];

export interface MockAdminLogEntry {
  readonly id: string;
  readonly timestamp: string;
  readonly actor: string;
  readonly category: 'realm' | 'member' | 'world' | 'moderation';
  readonly action: string;
  readonly detail: string;
}

export const MOCK_ADMIN_LOGS: readonly MockAdminLogEntry[] = [
  {
    id: 'log-1',
    timestamp: '今天 18:12',
    actor: 'SteveBuilder',
    category: 'world',
    action: '创建了手动世界备份',
    detail: '存档「翡翠山谷主城 · 钟楼完工点」 (48.6 MB)',
  },
  {
    id: 'log-2',
    timestamp: '今天 16:40',
    actor: 'AlexCrafter',
    category: 'member',
    action: '更新了成员权限',
    detail: '将 NoorArchitect 权限设置为「成员 (Member)」',
  },
  {
    id: 'log-3',
    timestamp: '今天 14:05',
    actor: 'SteveBuilder',
    category: 'realm',
    action: '开启了领域服务器',
    detail: '区域：东亚节点 · 渲染距离 12 区块',
  },
  {
    id: 'log-4',
    timestamp: '昨天 22:18',
    actor: 'AlexCrafter',
    category: 'moderation',
    action: '审核处理了 1 条动态举报',
    detail: '已忽略误报评论 #cmt-84',
  },
];

export interface MockBackupSave {
  readonly id: string;
  readonly name: string;
  readonly kind: 'manual' | 'auto';
  readonly sizeMb: number;
  readonly timestamp: string;
  readonly worldSlot: string;
  readonly gameVersion: string;
}

export const MOCK_BACKUP_SAVES: readonly MockBackupSave[] = [
  {
    id: 'man-bk-1',
    name: '翡翠山谷主城 · 钟楼完工存档点',
    kind: 'manual',
    sizeMb: 48.6,
    timestamp: '今天 18:12',
    worldSlot: '槽位 1',
    gameVersion: '1.26.71',
  },
  {
    id: 'man-bk-2',
    name: '击败末影龙前安全备份',
    kind: 'manual',
    sizeMb: 45.2,
    timestamp: '3 天前',
    worldSlot: '槽位 1',
    gameVersion: '1.26.71',
  },
  {
    id: 'auto-bk-1',
    name: '自动云备份 · 10 分钟前',
    kind: 'auto',
    sizeMb: 48.6,
    timestamp: '10 分钟前',
    worldSlot: '槽位 1',
    gameVersion: '1.26.71',
  },
  {
    id: 'auto-bk-2',
    name: '自动云备份 · 2 小时前',
    kind: 'auto',
    sizeMb: 48.1,
    timestamp: '2 小时前',
    worldSlot: '槽位 1',
    gameVersion: '1.26.71',
  },
  {
    id: 'auto-bk-3',
    name: '自动云备份 · 昨天 21:00',
    kind: 'auto',
    sizeMb: 46.9,
    timestamp: '昨天 21:00',
    worldSlot: '槽位 1',
    gameVersion: '1.26.71',
  },
];

export interface MockReportedFeedItem {
  readonly id: string;
  readonly isComment: boolean;
  readonly authorGamertag: string;
  readonly authorAvatar: string;
  readonly body: string;
  readonly image?: string;
  readonly timeAgo: string;
  readonly primaryReason: string;
  readonly notifiers: readonly {
    readonly gamertag: string;
    readonly avatar: string;
    readonly reason: string;
    readonly note: string;
    readonly reportedAt: string;
  }[];
}

export const MOCK_REPORTED_ITEMS: readonly MockReportedFeedItem[] = [
  {
    id: 'rep-1',
    isComment: false,
    authorGamertag: 'KaiExplorer',
    authorAvatar: REALMS_ASSETS.alexThumb,
    body: '我在主城北门外偷偷放了一堆 TNT 准备搞恶作剧，大家快来围观！',
    image: REALMS_ASSETS.screenshots[6],
    timeAgo: '1 小时前',
    primaryReason: '骚扰或破坏行为',
    notifiers: [
      {
        gamertag: 'AlexCrafter',
        avatar: REALMS_ASSETS.alexThumb,
        reason: '骚扰或破坏行为',
        note: '领域规则禁止在主城附近放置爆炸物。',
        reportedAt: '45 分钟前',
      },
      {
        gamertag: 'NoorArchitect',
        avatar: REALMS_ASSETS.steveThumb,
        reason: '垃圾内容或不当引导',
        note: '建议管理员核查并移除该动态。',
        reportedAt: '28 分钟前',
      },
    ],
  },
  {
    id: 'rep-2',
    isComment: true,
    authorGamertag: 'SunnyRedstone',
    authorAvatar: REALMS_ASSETS.defaultAvatar,
    body: '发个第三方外挂链接大家免费领钻石：example.invalid/free-diamonds',
    timeAgo: '3 小时前',
    primaryReason: '垃圾广告 / 欺诈',
    notifiers: [
      {
        gamertag: 'SteveBuilder',
        avatar: REALMS_ASSETS.steveThumb,
        reason: '垃圾广告 / 欺诈',
        note: '疑似钓鱼与作弊外链。',
        reportedAt: '2 小时前',
      },
    ],
  },
];

export interface MockScreenshotItem {
  readonly id: string;
  readonly title: string;
  readonly worldName: string;
  readonly dateText: string;
  readonly src: string;
}

export const MOCK_SCREENSHOTS: readonly MockScreenshotItem[] = [
  { id: 'shot-1', title: '翡翠山谷主城钟楼', worldName: '翡翠山谷主城', dateText: '今天 17:42', src: REALMS_ASSETS.screenshots[0] },
  { id: 'shot-2', title: '下界蓝冰高速枢纽', worldName: '翡翠山谷主城', dateText: '今天 14:15', src: REALMS_ASSETS.screenshots[1] },
  { id: 'shot-3', title: '东区全自动甘蔗农场', worldName: '翡翠山谷主城', dateText: '昨天 20:30', src: REALMS_ASSETS.screenshots[2] },
  { id: 'shot-4', title: '深暗之域古城探险', worldName: '好友生存联机服', dateText: '2 天前', src: REALMS_ASSETS.screenshots[3] },
  { id: 'shot-5', title: '樱花山谷日落小屋', worldName: '翡翠山谷主城', dateText: '3 天前', src: REALMS_ASSETS.screenshots[4] },
  { id: 'shot-6', title: '末地城鞘翅首飞合影', worldName: '星辉筑梦领域', dateText: '4 天前', src: REALMS_ASSETS.screenshots[5] },
  { id: 'shot-7', title: '海底神殿排水工程', worldName: '红石工坊实验室', dateText: '5 天前', src: REALMS_ASSETS.screenshots[6] },
  { id: 'shot-8', title: '繁茂洞穴美西螈栖息地', worldName: '好友生存联机服', dateText: '1 周前', src: REALMS_ASSETS.screenshots[7] },
];

export interface MockLocalWorld {
  readonly id: string;
  readonly title: string;
  readonly gameMode: string;
  readonly dateText: string;
  readonly sizeText: string;
  readonly version: string;
  readonly isHardcore?: boolean;
  readonly isExperimental?: boolean;
  readonly imageSrc: string;
}

export const MOCK_LOCAL_WORLDS: readonly MockLocalWorld[] = [
  {
    id: 'local-1',
    title: '翡翠山谷主城 · 本地开发版',
    gameMode: '生存',
    dateText: '2026/12/27',
    sizeText: '48.6 MB',
    version: '1.26.71',
    imageSrc: REALMS_ASSETS.screenshots[0],
  },
  {
    id: 'local-2',
    title: '红石自动化研究所',
    gameMode: '创造',
    dateText: '2026/12/25',
    sizeText: '24.2 MB',
    version: '1.26.71',
    isExperimental: true,
    imageSrc: REALMS_ASSETS.screenshots[2],
  },
  {
    id: 'local-3',
    title: '深渊孤岛极限挑战',
    gameMode: '极限',
    dateText: '2026/12/21',
    sizeText: '19.4 MB',
    version: '1.26.71',
    isHardcore: true,
    imageSrc: REALMS_ASSETS.screenshots[3],
  },
];

export interface MockHelpGuideItem {
  readonly value: 'changingWorld' | 'invitingMembers' | 'inviteLinks' | 'admins' | 'editor' | 'liveMetrics';
  readonly label: string;
  readonly badge?: string;
  readonly summary: string;
  readonly paragraphs: readonly string[];
  readonly tips: readonly string[];
}

export const MOCK_HELP_GUIDES: readonly MockHelpGuideItem[] = [
  {
    value: 'changingWorld',
    label: '切换或上传领域世界',
    summary: '在 3 个独立世界槽位之间随时切换，或将本地存档一键上传到云端领域。',
    paragraphs: [
      '每个 Realms 订阅都内置 3 个世界槽位。你可以在“世界 → 世界槽位”中一键切换当前启用的世界，而不会丢失其他槽位中的建筑与存档进度。',
      '如需导入本地存档，请点击“上传世界”并选择本地世界列表中的存档。上传完成后，所有受邀好友下次进入领域时将自动同步新世界及绑定的资源包。',
    ],
    tips: ['切换世界前系统会自动生成云端还原点', '上传带有附加包的存档时，成员进入会自动提示下载依赖包'],
  },
  {
    value: 'invitingMembers',
    label: '邀请好友加入领域',
    summary: '通过好友列表、Xbox 玩家代号或专属邀请码轻松管理领域成员名单。',
    paragraphs: [
      '领域服主与拥有权限的管理员可在“成员 → 邀请成员”中直接勾选好友、关注者或最近一起游玩过的玩家发送邀请。',
      '受邀玩家只需在主菜单“好友/加入领域”中接受邀请即可免费加入，无需单独购买 Realms 订阅。',
    ],
    tips: ['Realms Core 支持服主 + 2 名好友同时在线', 'Realms Plus 支持服主 + 10 名好友同时在线'],
  },
  {
    value: 'inviteLinks',
    label: '使用与重置邀请链接',
    summary: '分享邀请码或二维码让跨平台好友秒速加入，并可随时撤销旧链接保护隐私。',
    paragraphs: [
      '邀请链接（realms.gg/...）非常适合在群聊或跨平台主机之间快速分发。任何持有有效链接的受信任玩家均可申请加入你的领域。',
      '如果邀请链接意外泄露，请立即前往“成员设置”点击“重置邀请链接”，旧链接会即刻失效，但现有成员不会受到影响。',
    ],
    tips: ['可通过扫描二维码在手机/主机端免输入加入', '关闭邀请链接开关即可临时暂停新成员通过链接进入'],
  },
  {
    value: 'admins',
    label: '管理员角色与权限管理',
    summary: '为值得信赖的成员授予管理员（Admin）角色或精细配置游戏内操作权限。',
    paragraphs: [
      '在 Bedrock 1.26.71 Realms Hub 中，你可以为每位成员分别设置“游戏内权限”（访客 / 成员 / 管理员）与“领域管理角色”（普通玩家 / 领域管理员）。',
      '领域管理员可以协助管理世界备份、开启或关闭领域、查看管理员操作日志以及审核 Realms Stories 社区动态。',
    ],
    tips: ['仅向完全信任的伙伴授予领域管理员角色', '所有管理操作都会实时记录在“管理员日志”中便于审计'],
  },
  {
    value: 'editor',
    label: '领域编辑器集成 (Realms Pro)',
    badge: 'Pro 专属',
    summary: '结合 Bedrock Editor 在云端领域中与协作者实时进行大型地形与结构创作。',
    paragraphs: [
      '使用 Realms Pro 服务器模式时，可将领域切换为「编辑器协作模式」，直接通过 Bedrock Editor 工具集进行笔刷塑形、结构粘贴与批量替换。',
      '完成后一键切回「仅游玩模式」，成员即可在标准生存/冒险模式下体验新地图。',
    ],
    tips: ['切换服务器模式需要重启领域实例', '建议在大规模编辑前先手动创建一个命名备份'],
  },
  {
    value: 'liveMetrics',
    label: '实时性能指标监控 (Realms Pro)',
    badge: 'Pro 专属',
    summary: '实时追踪领域 TPS、区块加载、内存占用与网络延迟，保障高负载红石稳定运行。',
    paragraphs: [
      '在“设置 → 服务器设置”中可实时调整渲染距离、模拟距离与并发玩家上限，并通过实时性能面板定位高耗能实体或红石高频回路。',
      '当模拟距离或实体数量接近阈值时，系统会给出优化建议并在管理员日志中留存记录。',
    ],
    tips: ['适当将模拟距离维持在 6-8 区块可显著降低红石卡顿', '定期清理掉落物与闲置区块加载器可提升帧率'],
  },
];

export const MOCK_PDP_FAQS = [
  {
    id: 'faq-what',
    title: '什么是 Minecraft Realms 领域服务器？',
    body: 'Minecraft Realms 是由官方托管的 24/7 全天候专属云端私人服务器。即使服主离线，受邀好友依然可以随时跨平台（PC、主机、移动设备）登录同一世界继续建造与冒险。',
  },
  {
    id: 'faq-diff',
    title: 'Realms Core（2人）与 Realms Plus（10人）有什么区别？',
    body: 'Realms Core 适合小规模私密联机（服主 + 2 位好友同时在线，含 3 个世界槽位与自动云备份）；Realms Plus 支持服主 + 10 位好友同时在线，并免费附赠 150+ 款持续轮换的 Marketplace 市场扩展包、皮肤与世界模板！',
  },
  {
    id: 'faq-free',
    title: '我的好友加入我的领域需要付费吗？',
    body: '不需要！只要服主拥有有效订阅，受邀加入的所有好友均完全免费游玩，且在 Realms Plus 领域中还能直接体验服主启用的市场附加包与世界模板。',
  },
  {
    id: 'faq-stories',
    title: '什么是 Realms Stories 领域故事？',
    body: 'Realms Stories 是领域专属的私密社交动态流与 24 小时活跃时间线。成员可以上传游戏内精美截图、点赞评论、自动记录里程碑事件，并查看好友常在线时段约好一起联机。',
  },
] as const;

export const MOCK_REPORT_REASONS = [
  { value: 'harassment', label: '骚扰或霸凌行为' },
  { value: 'spamoradvertising', label: '垃圾广告或恶意推广' },
  { value: 'hatespeech', label: '仇恨言论或歧视内容' },
  { value: 'cheating', label: '作弊、外挂或恶意破坏存档' },
  { value: 'fraud', label: '欺诈或钓鱼链接' },
  { value: 'profanity', label: '粗俗语言或不文明用语' },
  { value: 'sexuallyinappropriate', label: '色情或不当内容' },
  { value: 'violenceorgore', label: '暴力血腥或危险引导' },
  { value: 'other', label: '其他违反社区准则的行为' },
] as const;

export function isPresetEmpty(preset?: T2MockPreset): boolean {
  return preset === 'empty';
}

export function isPresetError(preset?: T2MockPreset): boolean {
  return preset === 'error';
}
