import React from 'react';
import { useSound, type VerifiedOreSoundId } from '../../core/sound';
import {
  Button,
  MenusInputModeProvider,
  SemanticTokenProvider,
  Typography,
  type MenusInputMode,
} from '../../components/menus_core';
import { Tag } from '../../components/menus_containers';
import type { T2MockPreset, T2TemplateRenderContext } from '../types';
import './styles.css';

/* ==================== Verified Bedrock 1.26.71 Asset URLs ==================== */

export const ASSETS = {
  backgroundMain: '/hbui/assets/background-main-86595edd008e768d7b99.png',
  minecraftLogo: '/hbui/assets/minecraft-logo-c907bcc6d2cfac6f58fa.png',
  realmsLogo: '/hbui/assets/minecraft-realms-logo-5a44873eee8ad1c6e5aa.png',
  marketplacePassLogo: '/hbui/assets/marketplace_pass_logo-d95cc3a36910a7cb4f5b.png',
  marketplaceIcon: '/hbui/assets/marketplace-icon-7f96f4cc707cc09a7b56.png',
  marketplacePassPromo: '/hbui/assets/marketplace-pass-promotion-static-b15b818c59e505d43eb9.png',
  importWorldIcon: '/hbui/assets/import-world-icon-4e8aa37086d435c7b044.png',

  tabWorlds: '/hbui/assets/UI_Menu_WorldsTab-dfd408c83c4cf07814b8.png',
  tabRealms: '/hbui/assets/Realms-c7419af9abd527149fcc.png',
  tabServers: '/hbui/assets/UI_Menu_ServerTab-e7c3c035b7d6ba5a414b.png',

  worldGeneralIcon: '/hbui/assets/general-icon-8ce31666e00cf3491940.png',
  worldAdvancedIcon: '/hbui/assets/advanced-icon-1b6c5b572a777772a78e.png',
  worldMultiplayerIcon: '/hbui/assets/multiplayer-icon-d7d04b2a5d3ae87f5ed5.png',
  worldCheatsIcon: '/hbui/assets/cheats-icon-33f132756175c43752b8.png',
  worldResourcePacksIcon: '/hbui/assets/resource-packs-icon-e08f710fbdadb2f3a5a5.png',
  worldBehaviorPacksIcon: '/hbui/assets/behaviour-packs-icon-2f4af74c62b42f1fb412.png',
  worldExperimentalIcon: '/hbui/assets/experimental-features-icon-dca93f83a503a8e269eb.png',
  worldDebugIcon: '/hbui/assets/debug-icon-1cb529ecd005cdafa5e2.png',

  serverSnowballHero: '/id/server-snowball-hero',
  worldThumbLighthouse: '/id/world-1',

  worldFancy: '/hbui/assets/world-preview-default-fancy-244ff8a43e3f54c321e0.jpeg',
  worldDonkey: '/hbui/assets/world-preview-default-fancy-donkey-623ff659becc0a619cc9.jpeg',
  worldVv: '/hbui/assets/world-preview-default-vv-a53cef603a6274ab2592.jpeg',
  worldChicken: '/hbui/assets/world-preview-default-vv-chicken-7b23cd394a13441dee45.jpeg',

  presetOverworld: '/hbui/assets/preset-Overworld-100a433571a272bb55b7.jpeg',
  presetClassicFlat: '/hbui/assets/preset-ClassicFlat-2d2609c39fd1e95fa49f.jpeg',
  presetDesert: '/hbui/assets/preset-Desert-ae6eabfb5d9cc84234c0.jpeg',
  presetRedstoneReady: '/hbui/assets/preset-RedstoneReady-29f1e7dc98f8f52745b9.jpeg',
  presetSnowyKingdom: '/hbui/assets/preset-SnowyKingdom-95b108816be1e5d0d355.jpeg',
  presetWaterWorld: '/hbui/assets/preset-WaterWorld-d22e6408bc068ec18f20.jpeg',
  presetTunnelersDream: '/hbui/assets/preset-TunnelersDream-3e70538459cc5fc6df39.jpeg',
  presetTheVoid: '/hbui/assets/preset-TheVoid-9f4ceca4ec5fbc3d5564.jpeg',

  screenshot1: '/hbui/assets/screenshot_1-48404d5a8f0097356091.jpg',
  screenshot2: '/hbui/assets/screenshot_2-7c721593cd419875cf29.jpg',
  screenshot3: '/hbui/assets/screenshot_3-9dd41022b2ee8d8c2c08.jpg',
  screenshot4: '/hbui/assets/screenshot_4-72ff980d133dc323944c.jpg',
  screenshot5: '/hbui/assets/screenshot_5-5636d6b539bf7f23759d.jpg',
  screenshot6: '/hbui/assets/screenshot_6-380c0205af54e86438ac.jpg',
  screenshot7: '/hbui/assets/screenshot_7-6cfec1e1e1009ea73447.jpg',
  screenshot8: '/hbui/assets/screenshot_8-b5f240429090c0ddd613.jpg',

  hardcoreHeart: '/hbui/assets/hardcore-heart-4e8a8866426c2f94f270.png',
  hardcoreHeartDead: '/hbui/assets/hardcore-heart-dead-7809197628d8fcebb566.png',

  realmsPlusBanner: '/hbui/assets/realms-plus-banner-image-74c840233d67065e784d.png',
  realmsCoreBanner: '/hbui/assets/realms-core-banner-image-d960f675ab3066286119.png',
  realmsKeyArt: '/hbui/assets/realms_key_art-d0a3f9fcc7bd4a97c658.png',
  realmsDefaultImg: '/hbui/assets/realms_default_image-e7bc094bdf77e622b703.jpg',
  realmsEmpty: '/hbui/assets/Realms-Empty-714f9275b786d6ffa804.png',

  noWorldsArt: '/hbui/assets/no-worlds-yet-art-446b1f244c652ef1c166.png',
  noWorldHereArt: '/hbui/assets/no-world-here-yet-13b1c9a798799322e5d1.png',
  emptyStateArt: '/hbui/assets/empty-state-art-cd6d3b45f26eafa460d2.png',
  texturePackIcon: '/hbui/assets/minecraft-texture-pack-4c96be5bfdd5a55edf09.png',
  cloudSyncIcon: '/hbui/assets/cloud-sync-default-c5ac686895fcd8b97a26.png',
  onlineSafetyArt: '/hbui/assets/online-safety-dc71d57973878591b475.png',

  nintendoLogo: '/hbui/assets/nintendo_logo-07f29d160877f988690f.png',
  psnLogo: '/hbui/assets/psn_logo-ea3e6a8b6b7961ab12f7.png',
  autoSaveSprite: '/hbui/assets/auto_save-3274189c23f3bfd2ec84.png',
  autoSaveSingle: '/hbui/assets/auto_save_single-5a3e0f463f3bdcd49cb5.png',
  welcomeGraphic: '/hbui/assets/welcome_graphic-a7b874bb72ee6c080154.png',
  signInLaunchPng: '/hbui/assets/Sign-in_Prompts_Launch-7712e185dbed4a9664e6.png',
  signInLaunchGif: '/hbui/assets/Sign-in_Prompts_Launch%20Animated-d5ba8e1b5c77b2593ba6.gif',
  signInFriendsPng: '/hbui/assets/Sign-in_Prompts_Friends-01fb9220b4efc1f23dc4.png',
  signInAchievementsPng: '/hbui/assets/Sign-in_Prompts_Achievements-8e8d27a8f60564156ebc.png',
  signInSavePurchasesPng: '/hbui/assets/Sign-in_Prompts_Save_Purchases-f506d129e9c460e408f7.png',

  modeSurvival: '/hbui/assets/survival-6ff33cd49c5229966a12.png',
  modeCreative: '/hbui/assets/creative-34775cddadd6c45f9ebd.png',
  survivalTutorial: '/hbui/assets/survival_tutorial-d0bb4e6b3594dc854b66.png',
  diffPeaceful: '/hbui/assets/peaceful-329cb92ee2393a9605b4.png',
  diffEasy: '/hbui/assets/easy-8c5d9d00b69fd1b1a5cc.png',
  diffNormal: '/hbui/assets/normal-2da8db1b0c08ee2a3e87.png',
  diffHard: '/hbui/assets/hard-9efeb679ca0433233dd1.png',
  steveIsland: '/hbui/assets/steve-island-d0eb3b90094f2d4de49b.png',
  noPlayerProfile: '/hbui/assets/no-player-profile-d13a75350a6a889e7e8b.png',

  charSteveDoll: '/hbui/assets/steve-doll-ae6ffc3931ec3e0f5e22.png',
  charSteveThumb: '/hbui/assets/steve-thumb-c5651120c5dcdcdfff92.png',
  charAlexDoll: '/hbui/assets/alex-doll-e10977ba32e09f9089c3.png',
  charAlexThumb: '/hbui/assets/alex-thumb-3f5f2d190e561da8a73c.png',
  charNoorDoll: '/hbui/assets/noor-doll-7c17a8fd813dca572667.png',
  charNoorThumb: '/hbui/assets/noor-thumb-f03991f3959e2116ae65.png',
  charSunnyDoll: '/hbui/assets/sunny-doll-2d60f4c2f241123fbbdc.png',
  charSunnyThumb: '/hbui/assets/sunny-thumb-e4107db28221d12df2d7.png',
  charAriDoll: '/hbui/assets/ari-doll-53034ef319ad5fd34c6b.png',
  charAriThumb: '/hbui/assets/ari-thumb-dc3aac9f2d6c5f32ca56.png',
  charZuriDoll: '/hbui/assets/zuri-doll-ae75bddfaccfd746c651.png',
  charZuriThumb: '/hbui/assets/zuri-thumb-a44d44507a7098d4a92a.png',
  charMakenaDoll: '/hbui/assets/makena-doll-d5ff0102deba47874c48.png',
  charMakenaThumb: '/hbui/assets/makena-thumb-ee0d4215868d32f20e31.png',
  charKaiDoll: '/hbui/assets/kai-doll-68b6b14ff5965e1fb372.png',
  charKaiThumb: '/hbui/assets/kai-thumb-a4b5c8954b1528fa8269.png',
  charEfeDoll: '/hbui/assets/efe-doll-481bda44390a9a45e3fe.png',
  charEfeThumb: '/hbui/assets/efe-thumb-84401a228bab5ccfe3ee.png',
} as const;

/* ==================== Shared Props & Helpers ==================== */

export interface TemplateCommonProps {
  readonly activeTab?: string;
  readonly variant?: string;
  readonly mockPreset?: T2MockPreset;
  readonly inputMode?: MenusInputMode;
  readonly narrow?: boolean;
  readonly locale?: string;
  readonly onNavigate?: (route: string) => void;
}

export function propsFromCtx(ctx: T2TemplateRenderContext): TemplateCommonProps {
  return {
    activeTab: ctx.activeTab,
    variant: ctx.variant,
    mockPreset: ctx.mockPreset ?? 'default',
    inputMode: ctx.inputMode,
    narrow: ctx.narrow || ctx.mockPreset === 'narrow',
    locale: ctx.locale,
    onNavigate: ctx.onNavigate,
  };
}

export function isEnglishLocale(locale?: string): boolean {
  return Boolean(locale && locale.toLowerCase().startsWith('en'));
}

export function makeL(locale?: string): (zh: string, en: string) => string {
  const en = isEnglishLocale(locale);
  return (zh, enText) => (en ? enText : zh);
}

export function useTemplateSound(): (soundId: VerifiedOreSoundId | (string & {})) => void {
  const { play } = useSound();
  return React.useCallback(
    (soundId: VerifiedOreSoundId | (string & {})) => {
      play(soundId);
    },
    [play],
  );
}

export interface TemplateViewportProps {
  readonly inputMode?: MenusInputMode;
  readonly narrow?: boolean;
  readonly mockPreset?: T2MockPreset;
  readonly collection?: string;
  readonly className?: string;
  readonly children: React.ReactNode;
}

export function TemplateViewport({
  inputMode = 'mouse',
  narrow = false,
  mockPreset = 'default',
  collection = 'vanilla',
  className,
  children,
}: TemplateViewportProps): React.ReactElement {
  const isNarrow = narrow || mockPreset === 'narrow';
  return (
    <MenusInputModeProvider
      inputMode={inputMode}
      style={{ width: '100%', height: '100%', display: 'flex' }}
    >
      <SemanticTokenProvider
        collection={collection}
        style={{ width: '100%', height: '100%', display: 'flex' }}
      >
        <div
          className={['ore-t2-screen', isNarrow ? 'is-narrow' : '', className]
            .filter(Boolean)
            .join(' ')}
          data-t2-narrow={isNarrow ? 'true' : 'false'}
          data-t2-preset={mockPreset}
          data-t2-input={inputMode}
        >
          {children}
        </div>
      </SemanticTokenProvider>
    </MenusInputModeProvider>
  );
}

/* ==================== Redirect Wrapper Template ==================== */

export interface RedirectRouteTemplateProps extends TemplateCommonProps {
  readonly sourceRoute: string;
  readonly targetRoute: string;
  readonly titleZh: string;
  readonly titleEn: string;
  readonly descriptionZh?: string;
  readonly descriptionEn?: string;
  readonly preview: React.ReactNode;
}

export function RedirectRouteTemplate({
  sourceRoute,
  targetRoute,
  titleZh,
  titleEn,
  descriptionZh,
  descriptionEn,
  preview,
  locale,
  onNavigate,
}: RedirectRouteTemplateProps): React.ReactElement {
  const L = makeL(locale);
  const playSound = useTemplateSound();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', width: '100%', height: '100%', minWidth: 0, overflow: 'hidden' }}>
      <div className="ore-t2-redirect-strip" data-testid="redirect-route-banner">
        <div className="ore-t2-redirect-meta">
          <Tag role="informative" bordered>
            {L('路由重定向', 'ROUTE REDIRECT')}
          </Tag>
          <Typography type="body" style={{ fontWeight: 'bold' }}>
            {L(titleZh, titleEn)}
          </Typography>
          <span className="ore-t2-code-pill">{sourceRoute}</span>
          <Typography type="captionShort" variant="dimmer">
            →
          </Typography>
          <span className="ore-t2-code-pill">{targetRoute}</span>
          {(descriptionZh || descriptionEn) && (
            <Typography type="captionShort" variant="dimmer">
              {L(descriptionZh ?? '', descriptionEn ?? '')}
            </Typography>
          )}
        </div>
        <Button
          variant="primary"
          Icon="ArrowRight"
          onClick={() => {
            playSound('random.click');
            onNavigate?.(targetRoute);
          }}
        >
          {L('跳转目标页', 'Go to Target')}
        </Button>
      </div>
      <div style={{ flex: 1, minHeight: 0, display: 'flex' }}>{preview}</div>
    </div>
  );
}

/* ==================== Shared Mock Data ==================== */

export interface MockWorldRecord {
  readonly id: string;
  readonly titleZh: string;
  readonly titleEn: string;
  readonly gameModeZh: string;
  readonly gameModeEn: string;
  readonly dateZh: string;
  readonly dateEn: string;
  readonly sizeText: string;
  readonly version: string;
  readonly imageSrc: string;
  readonly isHardcore?: boolean;
  readonly playerHasDied?: boolean;
  readonly isExperimental?: boolean;
  readonly cloudSynced?: boolean;
  readonly isMultiplayerWorld?: boolean;
  readonly amountOfPlayersOnline?: number;
  readonly capacity?: number;
  readonly worldKind?: 'local' | 'lan' | 'friend';
  readonly ownerSubtitleZh?: string;
  readonly ownerSubtitleEn?: string;
}

export const LAN_AND_FRIEND_WORLDS: readonly MockWorldRecord[] = [
  {
    id: 'lan-1',
    titleZh: '局域网 · 建筑联机世界',
    titleEn: 'LAN · Builders Co-op',
    gameModeZh: '创造',
    gameModeEn: 'Creative',
    dateZh: 'AlexCrafter 的世界',
    dateEn: "AlexCrafter's World",
    ownerSubtitleZh: 'AlexCrafter 的世界',
    ownerSubtitleEn: "AlexCrafter's World",
    sizeText: '',
    version: '1.26.71',
    imageSrc: ASSETS.worldFancy,
    worldKind: 'lan',
    isMultiplayerWorld: true,
    amountOfPlayersOnline: 2,
    capacity: 8,
  },
  {
    id: 'fw-1',
    titleZh: 'Alex 的下界要塞探险',
    titleEn: "Alex's Nether Fortress",
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: 'AlexCrafter 的世界',
    dateEn: "AlexCrafter's World",
    ownerSubtitleZh: 'AlexCrafter 的世界',
    ownerSubtitleEn: "AlexCrafter's World",
    sizeText: '',
    version: '1.26.71',
    imageSrc: ASSETS.worldVv,
    worldKind: 'friend',
    isMultiplayerWorld: true,
    amountOfPlayersOnline: 3,
    capacity: 8,
  },
];

export const DEFAULT_WORLDS: readonly MockWorldRecord[] = [
  {
    id: 'world-1',
    titleZh: '翡翠山谷 · 生存冒险',
    titleEn: 'Emerald Valley · Survival',
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: '2026年12月27日',
    dateEn: 'Dec 27, 2026',
    sizeText: '42.6 MB',
    version: '1.26.71',
    imageSrc: ASSETS.worldThumbLighthouse,
    cloudSynced: true,
    isMultiplayerWorld: true,
    amountOfPlayersOnline: 2,
    capacity: 8,
    worldKind: 'local',
  },
  {
    id: 'world-2',
    titleZh: '极限荒岛挑战',
    titleEn: 'Hardcore Island Challenge',
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: '2026年12月26日',
    dateEn: 'Dec 26, 2026',
    sizeText: '18.9 MB',
    version: '1.26.71',
    imageSrc: ASSETS.worldThumbLighthouse,
    isHardcore: true,
    playerHasDied: false,
    cloudSynced: true,
    worldKind: 'local',
  },
  {
    id: 'world-3',
    titleZh: '红石机械工坊',
    titleEn: 'Redstone Engineering Lab',
    gameModeZh: '创造',
    gameModeEn: 'Creative',
    dateZh: '2026年12月24日',
    dateEn: 'Dec 24, 2026',
    sizeText: '64.2 MB',
    version: '1.26.71',
    imageSrc: ASSETS.worldDonkey,
    cloudSynced: true,
    worldKind: 'local',
  },
  {
    id: 'world-4',
    titleZh: '苍白花园实验服',
    titleEn: 'Pale Garden Experiments',
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: '2026年12月20日',
    dateEn: 'Dec 20, 2026',
    sizeText: '29.4 MB',
    version: '1.26.71',
    imageSrc: ASSETS.worldChicken,
    isExperimental: true,
    cloudSynced: false,
    worldKind: 'local',
  },
];

export interface WinterServerExperience {
  readonly id: string;
  readonly title: string;
  readonly creator: string;
  readonly motdZh: string;
  readonly motdEn: string;
  readonly playersOnline: number;
  readonly imageSrc: string;
}

export const WINTER_WONDERLAND_EXPERIENCES: readonly WinterServerExperience[] = [
  {
    id: 'winter-mega-smp',
    title: 'MEGA SMP · Season 4',
    creator: 'Lifeboat Network',
    motdZh: '全新冬日赛季生存多人服',
    motdEn: 'All-new Winter Season Survival SMP',
    playersOnline: 8420,
    imageSrc: '/id/world-1',
  },
  {
    id: 'winter-op-smp',
    title: 'OP SMP',
    creator: 'Galaxite',
    motdZh: '史诗装备与自定义附魔空岛',
    motdEn: 'Epic gear & custom enchanted realms',
    playersOnline: 6150,
    imageSrc: '/id/world-2',
  },
  {
    id: 'winter-wars',
    title: 'WINTER WARS',
    creator: 'CubeCraft Games',
    motdZh: '冬季限时雪球与冰雪战区',
    motdEn: 'Limited-time Winter snowball battles',
    playersOnline: 9380,
    imageSrc: '/id/world-3',
  },
  {
    id: 'winter-bedwars',
    title: 'BEDWARS · Season 5',
    creator: 'The Hive',
    motdZh: '起床战争、捉迷藏、死亡跑酷',
    motdEn: 'BedWars, Hide & Seek, DeathRun',
    playersOnline: 18420,
    imageSrc: '/id/world-4',
  },
];

export const POPULATED_EXTRA_WORLDS: readonly MockWorldRecord[] = [
  {
    id: 'world-5',
    titleZh: '雪域城堡要塞',
    titleEn: 'Snowy Citadel Keep',
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: '2026/12/18',
    dateEn: 'Dec 18, 2026',
    sizeText: '112.4 MB',
    version: '1.26.71',
    imageSrc: ASSETS.presetSnowyKingdom,
    cloudSynced: true,
  },
  {
    id: 'world-6',
    titleZh: '极限下界试炼 (已阵亡)',
    titleEn: 'Hardcore Nether Trial (Fallen)',
    gameModeZh: '生存',
    gameModeEn: 'Survival',
    dateZh: '2026/12/15',
    dateEn: 'Dec 15, 2026',
    sizeText: '31.7 MB',
    version: '1.26.71',
    imageSrc: ASSETS.presetDesert,
    isHardcore: true,
    playerHasDied: true,
    cloudSynced: true,
  },
  {
    id: 'world-7',
    titleZh: '空岛工业纪元',
    titleEn: 'Skyblock Industrial Era',
    gameModeZh: '冒险',
    gameModeEn: 'Adventure',
    dateZh: '2026/12/11',
    dateEn: 'Dec 11, 2026',
    sizeText: '51.0 MB',
    version: '1.26.71',
    imageSrc: ASSETS.presetWaterWorld,
    isExperimental: true,
    cloudSynced: true,
  },
];

export interface MockRealmRecord {
  readonly id: string;
  readonly nameZh: string;
  readonly nameEn: string;
  readonly slotNameZh: string;
  readonly slotNameEn: string;
  readonly owner: string;
  readonly isOwner: boolean;
  readonly activePlayers: number;
  readonly maxPlayers: number;
  readonly unreadStories: number;
  readonly daysLeft: number;
  readonly imageSrc: string;
}

export const DEFAULT_REALMS: readonly MockRealmRecord[] = [
  {
    id: 'realm-1',
    nameZh: '星辉筑梦领域',
    nameEn: 'Starlight Builders Realm',
    slotNameZh: '翡翠山谷主城',
    slotNameEn: 'Emerald Valley Citadel',
    owner: 'SteveBuilder',
    isOwner: true,
    activePlayers: 3,
    maxPlayers: 10,
    unreadStories: 2,
    daysLeft: 24,
    imageSrc: ASSETS.realmsDefaultImg,
  },
  {
    id: 'realm-2',
    nameZh: '好友生存联机服',
    nameEn: 'Friends Survival Realm',
    slotNameZh: '下界冒险第三季',
    slotNameEn: 'Nether Adventure S3',
    owner: 'AlexCrafter',
    isOwner: false,
    activePlayers: 2,
    maxPlayers: 10,
    unreadStories: 1,
    daysLeft: 14,
    imageSrc: ASSETS.screenshot2,
  },
];

export interface MockServerRecord {
  readonly id: string;
  readonly name: string;
  readonly nameZh?: string;
  readonly address: string;
  readonly port: number;
  readonly descriptionZh: string;
  readonly descriptionEn: string;
  readonly playersOnline: number;
  readonly maxPlayers: number;
  readonly ping: 'high' | 'medium' | 'low';
  readonly imageSrc: string;
  readonly featured?: boolean;
  readonly tagsZh?: readonly string[];
  readonly tagsEn?: readonly string[];
}

export const FEATURED_SERVERS: readonly MockServerRecord[] = [
  {
    id: 'hive',
    name: 'The Hive',
    address: 'geo.hivebedrock.network',
    port: 19132,
    descriptionZh: '热门小游戏：起床战争、躲猫猫、死亡跑酷与空岛寻宝',
    descriptionEn: 'Popular minigames: BedWars, Hide & Seek, DeathRun, and SkyWars.',
    playersOnline: 18420,
    maxPlayers: 50000,
    ping: 'high',
    imageSrc: ASSETS.screenshot1,
    featured: true,
    tagsZh: ['起床战争', '躲猫猫', '死亡跑酷'],
    tagsEn: ['BedWars', 'Hide & Seek', 'DeathRun'],
  },
  {
    id: 'cubecraft',
    name: 'CubeCraft Games',
    address: 'play.cubecraft.net',
    port: 19132,
    descriptionZh: '空岛战争、蛋战、幸运方块与极限跑酷竞技场',
    descriptionEn: 'SkyWars, EggWars, Lucky Islands, and Parkour arenas.',
    playersOnline: 9640,
    maxPlayers: 30000,
    ping: 'high',
    imageSrc: ASSETS.screenshot3,
    featured: true,
    tagsZh: ['蛋战', '幸运方块', '跑酷'],
    tagsEn: ['EggWars', 'Lucky Islands', 'Parkour'],
  },
  {
    id: 'lifeboat',
    name: 'Lifeboat Network',
    address: 'play.lbsg.net',
    port: 19132,
    descriptionZh: '生存模式、饥饿游戏、僵尸末日与创意建筑广场',
    descriptionEn: 'Survival Mode, Hunger Games, Zombie Apocalypse & Creative.',
    playersOnline: 6215,
    maxPlayers: 25000,
    ping: 'medium',
    imageSrc: ASSETS.screenshot4,
    featured: true,
    tagsZh: ['生存模式', '饥饿游戏', '建筑'],
    tagsEn: ['Survival', 'Hunger Games', 'Creative'],
  },
];

export const SAVED_EXTERNAL_SERVERS: readonly MockServerRecord[] = [
  {
    id: 'ext-1',
    name: 'Local Bedrock Dev Server',
    nameZh: '本地测试基岩服',
    address: '127.0.0.1',
    port: 19132,
    descriptionZh: 'Pyreact Ore UI 联调专用基岩版服务器',
    descriptionEn: 'Local Bedrock development server for Ore UI integration',
    playersOnline: 2,
    maxPlayers: 20,
    ping: 'high',
    imageSrc: ASSETS.presetRedstoneReady,
  },
  {
    id: 'ext-2',
    name: 'Redstone Community SMP',
    nameZh: '红石技术社区生存服',
    address: 'smp.redstone-lab.example',
    port: 19134,
    descriptionZh: '生电机械、全物品分类与高效率刷怪塔合建社区',
    descriptionEn: 'Technical survival SMP for large-scale redstone automation',
    playersOnline: 14,
    maxPlayers: 40,
    ping: 'medium',
    imageSrc: ASSETS.presetOverworld,
  },
];

export interface MockSeedTemplate {
  readonly id: string;
  readonly titleZh: string;
  readonly titleEn: string;
  readonly seed: string;
  readonly biomeZh: string;
  readonly biomeEn: string;
  readonly imageSrc: string;
}

export const SEED_TEMPLATES: readonly MockSeedTemplate[] = [
  {
    id: 'seed-1',
    titleZh: '樱花山谷村庄',
    titleEn: 'Cherry Blossom Village',
    seed: '169425801',
    biomeZh: '樱花树林',
    biomeEn: 'Cherry Grove',
    imageSrc: ASSETS.screenshot2,
  },
  {
    id: 'seed-2',
    titleZh: '孤岛遗迹海岸',
    titleEn: 'Survival Island Coast',
    seed: '-739281642',
    biomeZh: '温暖海洋',
    biomeEn: 'Warm Ocean',
    imageSrc: ASSETS.presetWaterWorld,
  },
  {
    id: 'seed-3',
    titleZh: '繁茂洞穴峡谷',
    titleEn: 'Lush Cave Canyon',
    seed: '884120953',
    biomeZh: '繁茂洞穴',
    biomeEn: 'Lush Caves',
    imageSrc: ASSETS.presetOverworld,
  },
  {
    id: 'seed-4',
    titleZh: '雪域城堡山巅',
    titleEn: 'Snowy Mountain Peaks',
    seed: '40291827',
    biomeZh: '冰封山峰',
    biomeEn: 'Frozen Peaks',
    imageSrc: ASSETS.presetSnowyKingdom,
  },
  {
    id: 'seed-5',
    titleZh: '沙漠神殿绿洲',
    titleEn: 'Desert Temple Oasis',
    seed: '-192837465',
    biomeZh: '沙漠',
    biomeEn: 'Desert',
    imageSrc: ASSETS.presetDesert,
  },
  {
    id: 'seed-6',
    titleZh: '深暗之域古城',
    titleEn: 'Ancient City Depths',
    seed: '551029384',
    biomeZh: '深暗之域',
    biomeEn: 'Deep Dark',
    imageSrc: ASSETS.presetTunnelersDream,
  },
];

export interface MockStarterCharacter {
  readonly id: string;
  readonly name: string;
  readonly tagZh: string;
  readonly tagEn: string;
  readonly dollSrc: string;
  readonly thumbSrc: string;
}

export const STARTER_CHARACTERS: readonly MockStarterCharacter[] = [
  {
    id: 'steve',
    name: 'Steve',
    tagZh: '经典冒险家',
    tagEn: 'Classic Explorer',
    dollSrc: ASSETS.charSteveDoll,
    thumbSrc: ASSETS.charSteveThumb,
  },
  {
    id: 'alex',
    name: 'Alex',
    tagZh: '机敏工匠',
    tagEn: 'Resourceful Crafter',
    dollSrc: ASSETS.charAlexDoll,
    thumbSrc: ASSETS.charAlexThumb,
  },
  {
    id: 'noor',
    name: 'Noor',
    tagZh: '红石建筑师',
    tagEn: 'Redstone Architect',
    dollSrc: ASSETS.charNoorDoll,
    thumbSrc: ASSETS.charNoorThumb,
  },
  {
    id: 'sunny',
    name: 'Sunny',
    tagZh: '远航探险者',
    tagEn: 'Biome Voyager',
    dollSrc: ASSETS.charSunnyDoll,
    thumbSrc: ASSETS.charSunnyThumb,
  },
  {
    id: 'ari',
    name: 'Ari',
    tagZh: '田园守护者',
    tagEn: 'Homestead Keeper',
    dollSrc: ASSETS.charAriDoll,
    thumbSrc: ASSETS.charAriThumb,
  },
  {
    id: 'zuri',
    name: 'Zuri',
    tagZh: '洞穴掘金者',
    tagEn: 'Cavern Miner',
    dollSrc: ASSETS.charZuriDoll,
    thumbSrc: ASSETS.charZuriThumb,
  },
  {
    id: 'makena',
    name: 'Makena',
    tagZh: '丛林追踪者',
    tagEn: 'Jungle Scout',
    dollSrc: ASSETS.charMakenaDoll,
    thumbSrc: ASSETS.charMakenaThumb,
  },
  {
    id: 'kai',
    name: 'Kai',
    tagZh: '末地行者',
    tagEn: 'End Strider',
    dollSrc: ASSETS.charKaiDoll,
    thumbSrc: ASSETS.charKaiThumb,
  },
  {
    id: 'efe',
    name: 'Efe',
    tagZh: '星辰炼金师',
    tagEn: 'Starlight Alchemist',
    dollSrc: ASSETS.charEfeDoll,
    thumbSrc: ASSETS.charEfeThumb,
  },
];

export const WORLD_SCREENSHOTS = [
  { id: 'shot-1', src: ASSETS.screenshot1, titleZh: '湖畔木屋日出', titleEn: 'Lakeside Cabin Sunrise', date: '2026/12/27' },
  { id: 'shot-2', src: ASSETS.screenshot2, titleZh: '樱花山脊营地', titleEn: 'Cherry Ridge Outpost', date: '2026/12/26' },
  { id: 'shot-3', src: ASSETS.screenshot3, titleZh: '雪山瞭望高塔', titleEn: 'Alpine Watchtower', date: '2026/12/25' },
  { id: 'shot-4', src: ASSETS.screenshot4, titleZh: '峡谷红石车站', titleEn: 'Canyon Redstone Station', date: '2026/12/24' },
  { id: 'shot-5', src: ASSETS.screenshot5, titleZh: '暮色森林秘境', titleEn: 'Twilight Woodland', date: '2026/12/22' },
  { id: 'shot-6', src: ASSETS.screenshot6, titleZh: '海洋神殿遗迹', titleEn: 'Ocean Monument Dive', date: '2026/12/20' },
  { id: 'shot-7', src: ASSETS.screenshot7, titleZh: '沙漠集市广场', titleEn: 'Desert Bazaar Plaza', date: '2026/12/18' },
  { id: 'shot-8', src: ASSETS.screenshot8, titleZh: '繁茂地下花园', titleEn: 'Lush Underground Garden', date: '2026/12/15' },
] as const;
