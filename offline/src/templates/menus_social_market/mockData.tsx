import React from 'react';
import { buildGeoItemUrl } from '../../core/assets';
import { MenusInputModeProvider, cx, Button, Spacing, Typography, Icon } from '../../components/menus_core';
import { Tag } from '../../components/menus_containers';
import type { MarketplaceItemData } from '../../components/menus_containers';
import type { T2TemplateRenderContext } from '../types';

export function isZhLocale(locale?: string): boolean {
  return !locale || locale.toLowerCase().startsWith('zh');
}

/* ==========================================================================
 * Verified Bedrock 1.26.71 Mock Data & Shared Helpers for Step 6D (36 screens)
 * Ground truth: offline/harness/mock_data.js + D:\Program\Minecraft\data\gui\dist\hbui\assets
 * ========================================================================== */

export const ASSETS = {
  // Avatars & dolls
  avatarSteve: '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
  avatarAlex: '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
  avatarNoor: '/hbui/assets/noor-thumb-f03991f3959e2116ae65.png',
  avatarKai: '/hbui/assets/kai-thumb-a4b5c8954b1528fa8269.png',
  avatarSunny: '/hbui/assets/sunny-thumb-e4107db28221d12df2d7.png',
  avatarMakena: '/hbui/assets/makena-thumb-ee0d4215868d32f20e31.png',
  avatarZuri: '/hbui/assets/zuri-thumb-a44d44507a7098d4a92a.png',
  avatarFallback: '/hbui/assets/no-player-profile-d13a75350a6a889e7e8b.png',

  // Achievements books & frames
  achBook0: '/hbui/assets/0-Achievement-Book-4892ed211f615067ecbb.png',
  achBook25: '/hbui/assets/25-Achievement-Book-9e9a73c2f06e79e3cb4a.png',
  achBook50: '/hbui/assets/50-Achievement-Book-cb611bcbeef8c3b7ffab.png',
  achBook75: '/hbui/assets/75-Achievement-Book-5bb7425bb0e4886e48df.png',
  achBook100: '/hbui/assets/100-Achievement-Book-c11e504be53351dc36df.png',
  achEmpty: '/hbui/assets/achievements_empty-f34cf248120a1da988fc.png',
  achNoInProgress: '/hbui/assets/no_achievements_in_progress-a4724dfdd2594583b3ab.png',
  achAllUnlocked: '/hbui/assets/all_achievements_unlocked-145c0069c2ef6346f397.png',
  achEnderDragonVerified: '/hbui/assets/DefeatEnderdragon-cc8e0a05a2869d1481b3.png',
  achWither: '/hbui/assets/DefeatWither-0783a59ace6384b01d8c.png',
  achPillager: '/hbui/assets/PillagerCaptainDefeated-3a8edebee8082b7588c0.png',
  achRewardLocked: '/hbui/assets/rewardLockedFrame-2d5903d060529e3b316a.png',
  achRewardUnlocked: '/hbui/assets/rewardUnlockedFrame-34e1b1721560c456acd1.png',
  achPlaceholderReward: '/hbui/assets/placeholderReward-5e6517f937a2abcc5ff0.png',

  // Screenshots (official bundled screenshots 1..8)
  shot1: '/hbui/assets/screenshot_1-48404d5a8f0097356091.jpg',
  shot2: '/hbui/assets/screenshot_2-7c721593cd419875cf29.jpg',
  shot3: '/hbui/assets/screenshot_3-9dd41022b2ee8d8c2c08.jpg',
  shot4: '/hbui/assets/screenshot_4-72ff980d133dc323944c.jpg',
  shot5: '/hbui/assets/screenshot_5-5636d6b539bf7f23759d.jpg',
  shot6: '/hbui/assets/screenshot_6-380c0205af54e86438ac.jpg',
  shot7: '/hbui/assets/screenshot_7-6cfec1e1e1009ea73447.jpg',
  shot8: '/hbui/assets/screenshot_8-b5f240429090c0ddd613.jpg',
  noShowcaseable: '/hbui/assets/No-Showcaseable-072605ef9808cdf8df05.png',

  // Social & Party empty / error states
  partiesEmpty: '/hbui/assets/Parties_Empty-265b7e6b01fd8fad868a.png',
  peopleEmpty: '/hbui/assets/People_Empty-00f7f3783db57fddfdd9.png',
  blockedFriends: '/hbui/assets/blocked-adding-friends-image-f34cf248120a1da988fc.png',
  permissionsMissing: '/hbui/assets/permissions-missing-fd3a240bebf300e89403.png',
  searchError: '/hbui/assets/search-error-image-320294d3b2376f2da601.png',

  // Marketplace & Gifting
  giftImage: '/hbui/assets/GiftImage-b247bfcacacd58c2b17c.png',
  giftsArt: '/hbui/assets/Gifts-f791877e843b515a50bf.png',
  mppLogo: '/hbui/assets/marketplace_pass_logo-d95cc3a36910a7cb4f5b.png',
  mppBanner: '/hbui/assets/mpp_banner_as_static-f73e9954ff387c2c5bed.png',
  mppPromoStatic: '/hbui/assets/marketplace-pass-promotion-static-b15b818c59e505d43eb9.png',
  mppBullet: '/hbui/assets/marketplace_card_bullet-7c0d65aba143488af76c.png',
  panoramaBg: '/hbui/assets/background-main-86595edd008e768d7b99.png',
  realmsLogo: '/hbui/assets/minecraft-realms-logo-5a44873eee8ad1c6e5aa.png',
  marketplaceError: '/hbui/assets/Marketplace-Error-8376f52eee1949549f26.png',
  genericError: '/hbui/assets/generic-error-art-8fa35da1a2442a3b4db5.png',
  genericEmpty: '/hbui/assets/empty-state-art-cd6d3b45f26eafa460d2.png',

  // Worlds & Editor Menu
  worldFancy: '/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg',
  worldDonkey: '/hbui/assets/world-preview-default-fancy-donkey-623ff659becc0a619cc9.jpeg',
  worldVV: '/hbui/assets/world-preview-default-vv-a53cef603a6274ab2592.jpeg',
  worldChicken: '/hbui/assets/world-preview-default-vv-chicken-7b23cd394a13441dee45.jpeg',
  noWorlds: '/hbui/assets/no-worlds-yet-art-446b1f244c652ef1c166.png',
  noProjects: '/hbui/assets/no-projects-yet-art-062f999615bc3bbd0850.png',
  noEditorServers: '/hbui/assets/server_editor_projects_empty-74883662fb5c2714971d.png',
} as const;

export interface MockPlayer {
  readonly xuid: string;
  readonly gamertag: string;
  readonly avatar: string;
  readonly status: 'online' | 'in_game' | 'offline' | 'away';
  readonly presenceText: string;
  readonly gamerscore: number;
  readonly isFavorite?: boolean;
  readonly isFriend?: boolean;
  readonly isFollower?: boolean;
  readonly isInWorld?: boolean;
  readonly isHost?: boolean;
  readonly permissionRole?: 'visitor' | 'member' | 'operator' | 'custom';
  readonly worldName?: string;
  readonly joinablePlayers?: string;
  readonly giftEligible?: boolean;
  readonly giftIneligibleReason?: string;
}

export const CURRENT_USER: MockPlayer = {
  xuid: '2535412345678901',
  gamertag: 'SteveBuilder',
  avatar: ASSETS.avatarSteve,
  status: 'in_game',
  presenceText: '正在玩 翡翠山谷生存',
  gamerscore: 1850,
  isHost: true,
  permissionRole: 'operator',
};

export const MOCK_FRIENDS: readonly MockPlayer[] = [
  {
    xuid: '2535498765432100',
    gamertag: 'AlexCrafter',
    avatar: ASSETS.avatarAlex,
    status: 'in_game',
    presenceText: '正在玩 翡翠山谷生存',
    gamerscore: 2420,
    isFavorite: true,
    isFriend: true,
    isFollower: true,
    isInWorld: true,
    permissionRole: 'member',
    worldName: 'Alex 的下界要塞探险',
    joinablePlayers: '3/8',
    giftEligible: true,
  },
  {
    xuid: '2535498765432101',
    gamertag: 'NoorArchitect',
    avatar: ASSETS.avatarNoor,
    status: 'online',
    presenceText: '正在建造红石城堡',
    gamerscore: 1610,
    isFavorite: false,
    isFriend: true,
    isFollower: true,
    isInWorld: true,
    permissionRole: 'operator',
    worldName: '星辉筑梦领域',
    joinablePlayers: '4/10',
    giftEligible: true,
  },
  {
    xuid: '2535498765432102',
    gamertag: 'KaiExplorer',
    avatar: ASSETS.avatarKai,
    status: 'offline',
    presenceText: '离线 · 2 小时前在线',
    gamerscore: 980,
    isFavorite: false,
    isFriend: true,
    isFollower: false,
    isInWorld: false,
    permissionRole: 'visitor',
    giftEligible: false,
    giftIneligibleReason: '该好友已拥有此内容',
  },
  {
    xuid: '2535498765432103',
    gamertag: 'SunnyMiner',
    avatar: ASSETS.avatarSunny,
    status: 'online',
    presenceText: '在主菜单中',
    gamerscore: 1240,
    isFavorite: false,
    isFriend: false,
    isFollower: true,
    isInWorld: false,
    permissionRole: 'visitor',
    giftEligible: true,
  },
  {
    xuid: '2535498765432104',
    gamertag: 'MakenaRedstone',
    avatar: ASSETS.avatarMakena,
    status: 'in_game',
    presenceText: '正在玩 机械蒸汽之城',
    gamerscore: 3110,
    isFavorite: true,
    isFriend: true,
    isFollower: true,
    isInWorld: false,
    permissionRole: 'member',
    giftEligible: true,
  },
];

export interface MockPartyChatMessage {
  readonly id: string;
  readonly sender: string;
  readonly avatar?: string;
  readonly text: string;
  readonly time: string;
  readonly isSystem?: boolean;
}

export const INITIAL_PARTY_MESSAGES: readonly MockPartyChatMessage[] = [
  {
    id: 'sys-1',
    sender: '系统',
    text: '你加入了一个队伍（开放派对 · 3/15）',
    time: '19:40',
    isSystem: true,
  },
  {
    id: 'msg-1',
    sender: 'AlexCrafter',
    avatar: ASSETS.avatarAlex,
    text: '大家准备好去下界要塞刷烈焰棒了吗？',
    time: '19:41',
  },
  {
    id: 'msg-2',
    sender: 'NoorArchitect',
    avatar: ASSETS.avatarNoor,
    text: '带好了防火药水和两把锋利 V 钻石剑！',
    time: '19:42',
  },
  {
    id: 'msg-3',
    sender: 'SteveBuilder',
    avatar: ASSETS.avatarSteve,
    text: '马上开启星辉筑梦领域，派对成员可以直接跟随传送。',
    time: '19:43',
  },
];

export interface MockAchievement {
  readonly id: string;
  readonly name: string;
  readonly description: string;
  readonly gamerScore: number;
  readonly isLocked: boolean;
  readonly progress: number;
  readonly hasReward: boolean;
  readonly isRewardOwned: boolean;
  readonly rewardTitle?: string;
  readonly rewardImageUrl?: string;
  readonly trackedByUser: boolean;
  readonly category: string;
  readonly categoryZh: string;
  readonly unlockedDate?: string;
  readonly imageUrl: string;
  readonly iconMode: 'item' | 'cover';
}

export const MOCK_ACHIEVEMENTS: readonly MockAchievement[] = [
  {
    id: 'ach-1',
    name: '打开物品栏',
    description: '打开你的物品栏。',
    gamerScore: 10,
    isLocked: false,
    progress: 100,
    hasReward: true,
    isRewardOwned: true,
    rewardTitle: '探险家工作服（上衣）',
    rewardImageUrl: ASSETS.shot1,
    trackedByUser: false,
    category: 'gettingstarted',
    categoryZh: '开始',
    unlockedDate: '2026-11-20',
    imageUrl: ASSETS.shot1,
    iconMode: 'cover',
  },
  {
    id: 'ach-2',
    name: '钻石！',
    description: '用你的铁镐获取钻石。',
    gamerScore: 20,
    isLocked: false,
    progress: 100,
    hasReward: false,
    isRewardOwned: false,
    trackedByUser: false,
    category: 'mining',
    categoryZh: '采矿',
    unlockedDate: '2026-12-12',
    imageUrl: buildGeoItemUrl('diamond', { width: 64, height: 64 }),
    iconMode: 'item',
  },
  {
    id: 'ach-5',
    name: '整装待发',
    description: '装备全套钻石盔甲。',
    gamerScore: 50,
    isLocked: false,
    progress: 100,
    hasReward: true,
    isRewardOwned: true,
    rewardTitle: '钻石胸甲饰品',
    rewardImageUrl: buildGeoItemUrl('diamond_chestplate', { width: 64, height: 64 }),
    trackedByUser: false,
    category: 'gearup',
    categoryZh: '整装待发',
    unlockedDate: '2026-12-21',
    imageUrl: buildGeoItemUrl('diamond_chestplate', { width: 64, height: 64 }),
    iconMode: 'item',
  },
  {
    id: 'ach-3',
    name: '狙击手对决',
    description: '在 50 米外用箭杀死一只骷髅。',
    gamerScore: 30,
    isLocked: true,
    progress: 60,
    hasReward: true,
    isRewardOwned: false,
    rewardTitle: '神射手护目镜',
    rewardImageUrl: buildGeoItemUrl('bow_standby', { width: 64, height: 64 }),
    trackedByUser: true,
    category: 'combat',
    categoryZh: '对战',
    imageUrl: buildGeoItemUrl('bow_standby', { width: 64, height: 64 }),
    iconMode: 'item',
  },
  {
    id: 'ach-6',
    name: '铁道大亨',
    description: '乘矿车沿直线行驶至少 500 米。',
    gamerScore: 20,
    isLocked: true,
    progress: 40,
    hasReward: false,
    isRewardOwned: false,
    trackedByUser: true,
    category: 'redstone',
    categoryZh: '红石',
    imageUrl: buildGeoItemUrl('redstone_dust', { width: 64, height: 64 }),
    iconMode: 'item',
  },
  {
    id: 'ach-4',
    name: '解放末地',
    description: '祝你好运。',
    gamerScore: 50,
    isLocked: true,
    progress: 0,
    hasReward: true,
    isRewardOwned: false,
    rewardTitle: '末影龙角头饰',
    rewardImageUrl: buildGeoItemUrl('ender_eye', { width: 64, height: 64 }),
    trackedByUser: false,
    category: 'theend',
    categoryZh: '下界与末地',
    imageUrl: ASSETS.achEnderDragonVerified,
    iconMode: 'cover',
  },
];

export interface MockPlayerStat {
  readonly id: string;
  readonly label: string;
  readonly icon: 'Time' | 'Pickaxe' | 'Sword' | 'Boots';
  readonly selfValue: number;
  readonly selfDisplay: string;
  readonly otherValue: number;
  readonly otherDisplay: string;
}

export const MOCK_PLAYER_STATS: readonly MockPlayerStat[] = [
  {
    id: 'MinutesPlayed',
    label: '游戏时间',
    icon: 'Time',
    selfValue: 238,
    selfDisplay: '238 小时',
    otherValue: 312,
    otherDisplay: '312 小时',
  },
  {
    id: 'BlocksBrokenTotal',
    label: '破坏方块',
    icon: 'Pickaxe',
    selfValue: 86420,
    selfDisplay: '86,420',
    otherValue: 72150,
    otherDisplay: '72,150',
  },
  {
    id: 'MobKilled',
    label: '击杀怪物',
    icon: 'Sword',
    selfValue: 3145,
    selfDisplay: '3,145',
    otherValue: 4020,
    otherDisplay: '4,020',
  },
  {
    id: 'DistanceTravelled',
    label: '探索距离',
    icon: 'Boots',
    selfValue: 412.9,
    selfDisplay: '412.9 km',
    otherValue: 365.4,
    otherDisplay: '365.4 km',
  },
];

export interface MockScreenshot {
  readonly id: string;
  readonly title: string;
  readonly worldName: string;
  readonly captureTime: string;
  readonly imageUrl: string;
  readonly featured: boolean;
  readonly showcased: boolean;
  readonly sizeLabel: string;
}

export const MOCK_SCREENSHOTS: readonly MockScreenshot[] = [
  {
    id: 'shot-1',
    title: '翡翠山谷主城日出',
    worldName: '翡翠山谷生存',
    captureTime: '2026-12-27 09:15',
    imageUrl: ASSETS.shot1,
    featured: true,
    showcased: true,
    sizeLabel: '1.8 MB',
  },
  {
    id: 'shot-2',
    title: '下界冰道枢纽',
    worldName: '星辉筑梦领域',
    captureTime: '2026-12-26 21:40',
    imageUrl: ASSETS.shot2,
    featured: false,
    showcased: true,
    sizeLabel: '1.5 MB',
  },
  {
    id: 'shot-3',
    title: '樱花林村庄全景',
    worldName: '樱花山谷村庄',
    captureTime: '2026-12-24 16:08',
    imageUrl: ASSETS.shot3,
    featured: false,
    showcased: false,
    sizeLabel: '2.1 MB',
  },
  {
    id: 'shot-4',
    title: '红石自动化工坊',
    worldName: '红石实验场',
    captureTime: '2026-12-20 14:32',
    imageUrl: ASSETS.shot4,
    featured: false,
    showcased: false,
    sizeLabel: '1.6 MB',
  },
  {
    id: 'shot-5',
    title: '深暗之域远古城市',
    worldName: '极限生存挑战',
    captureTime: '2026-12-18 22:55',
    imageUrl: ASSETS.shot5,
    featured: false,
    showcased: true,
    sizeLabel: '1.9 MB',
  },
  {
    id: 'shot-6',
    title: '海滨灯塔夜景',
    worldName: '海盗群岛奇航',
    captureTime: '2026-12-15 19:02',
    imageUrl: ASSETS.shot6,
    featured: false,
    showcased: false,
    sizeLabel: '1.4 MB',
  },
];

export const MOCK_MARKETPLACE_ITEMS: readonly MarketplaceItemData[] = [
  {
    id: 'wish-1',
    title: '奇幻龙裔冒险包',
    creator: 'Noxcrew',
    imageSrc: ASSETS.shot1,
    rating: 4.8,
    priceCoins: 830,
    salePriceCoins: 550,
    saleCountdown: '2天 14小时',
    isNew: true,
    isMarketplacePass: true,
    customTopLeftBadge: '世界模板',
  },
  {
    id: 'wish-2',
    title: '星际空间站扩展 (Add-On)',
    creator: 'BlockWorks',
    imageSrc: ASSETS.shot2,
    rating: 4.7,
    priceCoins: 660,
    isAddOn: true,
    isMarketplacePass: true,
  },
  {
    id: 'wish-3',
    title: '中世纪城堡高清材质包',
    creator: 'PixelHeads',
    imageSrc: ASSETS.shot3,
    rating: 4.9,
    priceCoins: 490,
    salePriceCoins: 330,
    saleCountdown: '5小时 20分',
    isMarketplacePass: false,
  },
  {
    id: 'wish-4',
    title: '机械蒸汽之城',
    creator: 'Jigarbov Productions',
    imageSrc: ASSETS.shot4,
    rating: 4.6,
    priceCoins: 990,
    isNew: true,
    isAddOn: false,
    isMarketplacePass: true,
  },
  {
    id: 'wish-5',
    title: '家具与建筑扩展 2.0',
    creator: 'Oreville Studios',
    imageSrc: ASSETS.shot5,
    rating: 4.9,
    priceCoins: 660,
    salePriceCoins: 440,
    isAddOn: true,
    isMarketplacePass: true,
  },
  {
    id: 'wish-6',
    title: '樱花温泉小镇世界',
    creator: 'KuroBuild',
    imageSrc: ASSETS.shot6,
    rating: 4.8,
    priceCoins: 310,
    isMarketplacePass: false,
  },
  {
    id: 'wish-7',
    title: '动态光影与粒子附加包',
    creator: 'Spark Universe',
    imageSrc: ASSETS.shot7,
    rating: 4.7,
    priceCoins: 830,
    isAddOn: true,
    isNew: true,
  },
  {
    id: 'wish-8',
    title: '海底神殿遗迹探索',
    creator: 'Team Visionary',
    imageSrc: ASSETS.shot8,
    rating: 4.5,
    priceCoins: 490,
    salePriceCoins: 290,
    isMarketplacePass: true,
  },
];

export interface MockLocalWorld {
  readonly id: string;
  readonly name: string;
  readonly gameMode: string;
  readonly dateText: string;
  readonly sizeText: string;
  readonly imageSrc: string;
  readonly isHardcore?: boolean;
  readonly isExperimental?: boolean;
  readonly cloudSynced?: boolean;
}

export const MOCK_LOCAL_WORLDS: readonly MockLocalWorld[] = [
  {
    id: 'world-1',
    name: '翡翠山谷生存',
    gameMode: '生存',
    dateText: '2026-12-27',
    sizeText: '48.6 MB',
    imageSrc: ASSETS.worldFancy,
    cloudSynced: true,
  },
  {
    id: 'world-2',
    name: '红石自动化工坊',
    gameMode: '创造',
    dateText: '2026-12-25',
    sizeText: '22.1 MB',
    imageSrc: ASSETS.worldDonkey,
    isExperimental: true,
    cloudSynced: true,
  },
  {
    id: 'world-3',
    name: '极限深渊挑战',
    gameMode: '生存',
    dateText: '2026-12-22',
    sizeText: '31.4 MB',
    imageSrc: ASSETS.worldVV,
    isHardcore: true,
    cloudSynced: false,
  },
  {
    id: 'world-4',
    name: '樱花温泉小镇模板',
    gameMode: '冒险',
    dateText: '2026-12-18',
    sizeText: '64.0 MB',
    imageSrc: ASSETS.worldChicken,
    cloudSynced: true,
  },
];

export interface MockEditorServer {
  readonly id: string;
  readonly name: string;
  readonly type: 'external' | 'third-party' | 'realm' | 'LAN';
  readonly address: string;
  readonly port: string;
  readonly description: string;
  readonly playersOnline: number;
  readonly capacity: number;
  readonly ping: 'high' | 'medium' | 'low' | 'none';
}

export const MOCK_EDITOR_SERVERS: readonly MockEditorServer[] = [
  {
    id: 'ext-1',
    name: '本地测试基岩编辑服',
    type: 'external',
    address: '127.0.0.1',
    port: '19132',
    description: '用于多端实时脚本热重载与地形协同编辑的专用 Bedrock 编辑器服务器。',
    playersOnline: 2,
    capacity: 20,
    ping: 'high',
  },
  {
    id: 'ext-2',
    name: '工作室协同地图构建服',
    type: 'external',
    address: 'editor.builders.local',
    port: '19134',
    description: '团队建筑蓝图评审与结构模板导出环境。',
    playersOnline: 5,
    capacity: 16,
    ping: 'medium',
  },
  {
    id: 'lan-1',
    name: '局域网 · Alex 的编辑器项目',
    type: 'LAN',
    address: '192.168.1.42',
    port: '19132',
    description: '同局域网可见的实时编辑器会话。',
    playersOnline: 2,
    capacity: 8,
    ping: 'high',
  },
];

/* ==================== Shared Frame & Redirect Template ==================== */

export function isEffectiveNarrow(ctx: T2TemplateRenderContext): boolean {
  return ctx.narrow || ctx.mockPreset === 'narrow';
}

export function TemplateViewport({
  ctx,
  className,
  children,
}: {
  readonly ctx: T2TemplateRenderContext;
  readonly className?: string;
  readonly children: React.ReactNode;
}): React.ReactElement {
  const narrow = isEffectiveNarrow(ctx);
  return (
    <MenusInputModeProvider
      inputMode={ctx.inputMode}
      className={cx('ore-t2-sm-root ore-mc-scope', narrow && 'is-narrow', className)}
    >
      {children}
    </MenusInputModeProvider>
  );
}

export function RedirectTemplateCard({
  ctx,
  sourceRoute,
  targetRoute,
  entryHtml,
  keepQuery,
  zhTitle,
  explanation,
}: {
  readonly ctx: T2TemplateRenderContext;
  readonly sourceRoute: string;
  readonly targetRoute: string;
  readonly entryHtml: string;
  readonly keepQuery: boolean;
  readonly zhTitle: string;
  readonly explanation: string;
}): React.ReactElement {
  return (
    <TemplateViewport ctx={ctx}>
      <div className="ore-t2-sm-backdrop-scene" style={{ padding: '2rem', justifyContent: 'center' }}>
        <div className="ore-t2-sm-redirect-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.8rem' }}>
              <Icon name="ArrowRight" role="primaryTint" />
              <Typography type="header5A">{zhTitle}</Typography>
            </div>
            <Tag role="informative" bordered>
              JS 自动重定向
            </Tag>
          </div>

          <Typography type="body" variant="dimmer">
            {explanation}
          </Typography>

          <div className="ore-t2-sm-route-chain">
            <Tag role="neutral100">{entryHtml}</Tag>
            <span style={{ color: '#ffe866' }}>{sourceRoute}</span>
            <Icon name="ArrowRight" role="neutral" />
            <span style={{ color: '#6cc349' }}>{targetRoute}</span>
            {keepQuery && <Tag role="primaryTint">保留查询参数 keepQuery</Tag>}
          </div>

          <Spacing size={1} />
          <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
            <Button
              variant="primary"
              Icon="Enter"
              onClick={() => ctx.onNavigate?.(targetRoute)}
            >
              立即跳转至目标路由
            </Button>
            <Button
              variant="secondary"
              onClick={() => ctx.onNavigate?.('/play')}
            >
              返回上级
            </Button>
          </div>
        </div>
      </div>
    </TemplateViewport>
  );
}
