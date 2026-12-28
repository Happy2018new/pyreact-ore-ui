/*
 * Auto-generated from Bedrock 1.26.71 editor-project-30210ddd4aa19215e7ad.js (DI registry)
 * and the Bedrock Editor resource pack textures/editor/ directory.
 *
 * - EDITOR_ICONS: 118 CSS-mask icons (all 118 DI symbols resolved, incl. $k & $T)
 * - EDITOR_PACK_ICONS: 95 resource pack textures mapped to /pack/textures/editor/...
 */

export type EditorIconSize = 'small' | 'medium' | 'large';

export const EDITOR_ICON_SIZES: Readonly<Record<EditorIconSize, string>> = {
  small: '0.5rem',
  medium: '1rem',
  large: '2.4rem',
} as const;

export interface EditorIconMeta {
  readonly url: string;
  readonly size: EditorIconSize;
  readonly sizeRem: string;
}

export const EDITOR_ICONS = {
  "caretDownRightIconSmall": "/hbui/assets/Caret-Down-Right-3e6807488a3cc8ae11a9.png",
  "arrowDownIconMedium": "/hbui/assets/Arrow-Down-54c9e3c1a4a43aeea357.png",
  "arrowLeftIconMedium": "/hbui/assets/Arrow-Left-c849abd58d100852a258.png",
  "arrowRightIconMedium": "/hbui/assets/Arrow-Right-811abc88c4276ac1b489.png",
  "arrowUpIconMedium": "/hbui/assets/Arrow-Up-808714b9d89c7ac13c89.png",
  "arrowUpLeftIconMedium": "/hbui/assets/Arrow-Up-Left-eb7441a2bbfad07971e3.png",
  "caretDownRightIconMedium": "/hbui/assets/Caret-Down-Right-e60eef50d2c186a75cd2.png",
  "checkmarkIconMedium": "/hbui/assets/Checkmark-5c5c70621db320ba2b4b.png",
  "checkmarkDotIconMedium": "/hbui/assets/Checkmark-Dot-83674bf0ce7c53a54345.png",
  "chevronDoubleDownIconMedium": "/hbui/assets/Chevron-Double-Down-576b87282d807b26b106.png",
  "chevronDoubleLeftIconMedium": "/hbui/assets/Chevron-Double-Left-5511d39f39b3acd491c1.png",
  "chevronDoubleRightIconMedium": "/hbui/assets/Chevron-Double-Right-f23357248d60fa90abac.png",
  "chevronDoubleUpIconMedium": "/hbui/assets/Chevron-Double-Up-f699c8b8270f8e346622.png",
  "chevronDownIconMedium": "/hbui/assets/Chevron-Down-f78fe544e233d872e3dc.png",
  "chevronLeftIconMedium": "/hbui/assets/Chevron-Left-8d197572f18d4a55f95d.png",
  "chevronRightIconMedium": "/hbui/assets/Chevron-Right-afebfb1c89fd62eb3749.png",
  "chevronUpIconMedium": "/hbui/assets/Chevron-Up-d8cf47a50d52d10115da.png",
  "clearIconMedium": "/hbui/assets/Clear-0d9302da8b0cf861b19c.png",
  "closeIconMedium": "/hbui/assets/Close-5979125403a29b489ba1.png",
  "dragAndDropIconMedium": "/hbui/assets/Drag-And-Drop-5bf232825f052f80addc.png",
  "informationIconMedium": "/hbui/assets/Information-5c89015a19e3b3ccdbef.png",
  "lockLockedIconMedium": "/hbui/assets/Lock-Locked-324dd6d761961d7b7be9.png",
  "lockUnlockedIconMedium": "/hbui/assets/Lock-Unlocked-010337b3fc883113f53f.png",
  "menuIconMedium": "/hbui/assets/Menu-e08c4bf64a0c83ccb1f0.png",
  "minimizeDrawerIconMedium": "/hbui/assets/Minimize-Drawer-99153602c6190ba93610.png",
  "minimizeIconMedium": "/hbui/assets/Minimize-3f9d7046333bb27be5e1.png",
  "optionsHorizontalIconMedium": "/hbui/assets/Options-Horizontal-3133343f1dadf7a70c97.png",
  "optionsVerticalIconMedium": "/hbui/assets/Options-Vertical-ce1be81f98ce46785498.png",
  "restoreMinimizedIconMedium": "/hbui/assets/Restore-Minimized-892df8bc749633167356.png",
  "activateIcon": "/hbui/assets/Activate-958169e3d2aefb67c5e5.png",
  "balanceIcon": "/hbui/assets/Balance-2ea683e51793b3a75aef.png",
  "blocksIcon": "/hbui/assets/Blocks-c1906e282cd845950142.png",
  "brushIcon": "/hbui/assets/Brush-20e62e796525de275b66.png",
  "checkmarkIcon": "/hbui/assets/Checkmark-146e6e1d90a5252799a5.png",
  "chevronLeftIconLarge": "/hbui/assets/Chevron-Left-fa7083da01119acd79a2.png",
  "chevronRightIconLarge": "/hbui/assets/Chevron-Right-1d4f98b0ad98623f9d16.png",
  "clearIcon": "/hbui/assets/Clear-1ad826e9c201c7fedf4c.png",
  "clipboardIcon": "/hbui/assets/Clipboard-bbbc0599339c4829855f.png",
  "controlHelpIcon": "/hbui/assets/ControlHelp-711764c6dbf43530e5fe.png",
  "copyIcon": "/hbui/assets/Copy-9b6af84bc85c68bc308e.png",
  "crosshairIcon": "/hbui/assets/Crosshair-162a0176e1c38d93ccd3.png",
  "cubeIcon": "/hbui/assets/Cube-c5d0fbf870d415a0c44a.png",
  "cubeHollowIcon": "/hbui/assets/Cube-Hollow-779fe3b4b9ebea0927fc.png",
  "cursorFillIcon": "/hbui/assets/Cursor-Fill-c8200458deae5c46c3fd.png",
  "cursorOutlineIcon": "/hbui/assets/Cursor-Outline-d517e199d2d50f81f73a.png",
  "cutIcon": "/hbui/assets/Cut-49489a9f2e1f158ae062.png",
  "cylinderIcon": "/hbui/assets/Cylinder-593a52533262c7ac6cd3.png",
  "debugIcon": "/hbui/assets/Debug-0875b68275335bb21ac7.png",
  "documentIcon": "/hbui/assets/Document-f88cabe7d416c25c896c.png",
  "dragIcon": "/hbui/assets/Drag-d99e23572a715595ee18.png",
  "editIcon": "/hbui/assets/Edit-887593a7c3d9749e237a.png",
  "enderEyeIcon": "/hbui/assets/Ender-Eye-b4eb2b9966757f1e6ec5.png",
  "envelopeIcon": "/hbui/assets/Envelope-89e113c0995d7ee4c1ba.png",
  "errorIcon": "/hbui/assets/Error-0d91b8f32485c56b993f.png",
  "exitIcon": "/hbui/assets/Exit-dd8fc388bbbea740992d.png",
  "exportIcon": "/hbui/assets/Export-318a2e9a498187d284cf.png",
  "externalLinkIcon": "/hbui/assets/External-Link-6deadd1aad5dcfe214c4.png",
  "eyeIcon": "/hbui/assets/Eye-be41d0678f5924371a1c.png",
  "eyeClosedIcon": "/hbui/assets/Eye-Closed-cf0b35458d9c652ee3d5.png",
  "eyeDropperIcon": "/hbui/assets/Eye-Dropper-b089170ed392711a662c.png",
  "eyeDropperFillIcon": "/hbui/assets/Eye-Dropper-Fill-8984766d2e841660588d.png",
  "fillIcon": "/hbui/assets/Fill-0adc126b1092e033c97a.png",
  "filterIcon": "/hbui/assets/Filter-835272b58644c815f123.png",
  "filterFillIcon": "/hbui/assets/Filter-Fill-1649a77db1c198295e75.png",
  "fireIcon": "/hbui/assets/Fire-ecdf3eb7a89c3073b5a7.png",
  "folderClosedIcon": "/hbui/assets/Folder-Closed-3d818db3b5f8ff0e8a4a.png",
  "folderOpenIcon": "/hbui/assets/Folder-Open-d16606ee21c6a7d1a043.png",
  "gridIcon": "/hbui/assets/Grid-4f94726ce02c0e7b55f7.png",
  "homeIcon": "/hbui/assets/Home-02b3e27c45a2cdc76560.png",
  "imageIcon": "/hbui/assets/Image-6a501779e099d4483963.png",
  "informationIcon": "/hbui/assets/Information-44f8320dd4c8b79ffd22.png",
  "listIcon": "/hbui/assets/List-d57ec7b5b9763035cca4.png",
  "lockLockedIcon": "/hbui/assets/Lock-Locked-e98de25ac2e4a0a9b77c.png",
  "lockUnlockedIcon": "/hbui/assets/Lock-Unlocked-4fd1ceefdd09627c63eb.png",
  "marqueeIcon": "/hbui/assets/Marquee-c8b0248d6ba520710ab1.png",
  "marqueeAddIcon": "/hbui/assets/Marquee-Add-e212f16720f32f17f353.png",
  "marqueeLockIcon": "/hbui/assets/Marquee-Lock-15b0650e83eb2ffe8a3f.png",
  "marqueeNewIcon": "/hbui/assets/Marquee-New-f4cc72bb45a0922969a0.png",
  "marqueeRemoveIcon": "/hbui/assets/Marquee-Remove-60cd9dba89fdcf1be7ad.png",
  "marqueeSubtractIcon": "/hbui/assets/Marquee-Subtract-39a587051d8bdb1c9fd9.png",
  "menuIcon": "/hbui/assets/Menu-8af40089ac1635474355.png",
  "minusIcon": "/hbui/assets/Minus-47cf96f41d776d814646.png",
  "moveIcon": "/hbui/assets/Move-c68e143586177e639833.png",
  "objectIcon": "/hbui/assets/Object-7ce37b1b4f7b24554dfd.png",
  "objectSelectIcon": "/hbui/assets/Object-Select-21922b6aba3a6da6480c.png",
  "optionsHorizontalIcon": "/hbui/assets/Options-Horizontal-426f7783c8eede73d0a9.png",
  "optionsVerticalIcon": "/hbui/assets/Options-Vertical-9456a60bb745e1e0967c.png",
  "paletteIcon": "/hbui/assets/Palette-3efaf2fa6dbb7d98b0de.png",
  "pasteIcon": "/hbui/assets/Paste-46874ed0aa249f36c36b.png",
  "pinIcon": "/hbui/assets/Pin-fa860f2bda31ba93099e.png",
  "planesIcon": "/hbui/assets/Planes-88eeb30566a9d02c99d9.png",
  "playIcon": "/hbui/assets/Play-b8e5aadba97d31b3abd0.png",
  "playersIcon": "/hbui/assets/Players-6342b44ca2f8aedf3ea4.png",
  "plusIcon": "/hbui/assets/Plus-48f3d515c1b14439d2ae.png",
  "pyramidIcon": "/hbui/assets/Pyramid-c07c29e1051c454cf9f5.png",
  "questionMarkIcon": "/hbui/assets/Question-Mark-c486f85453f723c2f510.png",
  "rectangleIcon": "/hbui/assets/Rectangle-d30d114a4c7e7e943a09.png",
  "redoIcon": "/hbui/assets/Redo-518f75e152f2e8412b99.png",
  "reloadIcon": "/hbui/assets/Reload-5717bba55eb67ef86ac8.png",
  "rotateIcon": "/hbui/assets/Rotate-4d1009f439ec99e98e58.png",
  "rotateContentIcon": "/hbui/assets/Rotate-Content-3a916a1858171dfecb3f.png",
  "saveIcon": "/hbui/assets/Save-72f2459c8791060b72eb.png",
  "scaleIcon": "/hbui/assets/Scale-06d2b7175d24a5e80bec.png",
  "searchIcon": "/hbui/assets/Search-c8b139db2204a77723aa.png",
  "sessionIcon": "/hbui/assets/Session-fc4accf64e76146486fc.png",
  "settingsIcon": "/hbui/assets/Settings-8f90a7636bfd4c817e7b.png",
  "sizeIcon": "/hbui/assets/Size-aabd3102bd9e8de47f47.png",
  "slashCommandIcon": "/hbui/assets/Slash-Command-f54e4f7a4e41e75b2259.png",
  "sourceIcon": "/hbui/assets/Source-124a3514bcdb1356c78f.png",
  "sphereIcon": "/hbui/assets/Sphere-98ae84f8009018b27417.png",
  "squareIcon": "/hbui/assets/Square-9d02f8980c1de7dfa7b3.png",
  "stopIcon": "/hbui/assets/Stop-3788c956e48e3e3dcdbe.png",
  "structureIcon": "/hbui/assets/Structure-ec2231021ed05bacfe63.png",
  "transformIcon": "/hbui/assets/Transform-01978e2121bd7f1714e1.png",
  "trashCanIcon": "/hbui/assets/Trash-Can-1661e78af971e4c1356b.png",
  "undoIcon": "/hbui/assets/Undo-6e480e5b6dddd874c248.png",
  "warningIcon": "/hbui/assets/Warning-b499a7a09f376c8c3f19.png",
  "worldIcon": "/hbui/assets/World-c4d7e28b02a3ff918f13.png"
} as const;

export type EditorIconName = keyof typeof EDITOR_ICONS;

export const EDITOR_ICON_NAMES: readonly EditorIconName[] = Object.keys(EDITOR_ICONS) as EditorIconName[];

export const EDITOR_ICON_METADATA: Readonly<Record<EditorIconName, EditorIconMeta>> = {
  "caretDownRightIconSmall": {
    "url": "/hbui/assets/Caret-Down-Right-3e6807488a3cc8ae11a9.png",
    "size": "small",
    "sizeRem": "0.5rem"
  },
  "arrowDownIconMedium": {
    "url": "/hbui/assets/Arrow-Down-54c9e3c1a4a43aeea357.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "arrowLeftIconMedium": {
    "url": "/hbui/assets/Arrow-Left-c849abd58d100852a258.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "arrowRightIconMedium": {
    "url": "/hbui/assets/Arrow-Right-811abc88c4276ac1b489.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "arrowUpIconMedium": {
    "url": "/hbui/assets/Arrow-Up-808714b9d89c7ac13c89.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "arrowUpLeftIconMedium": {
    "url": "/hbui/assets/Arrow-Up-Left-eb7441a2bbfad07971e3.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "caretDownRightIconMedium": {
    "url": "/hbui/assets/Caret-Down-Right-e60eef50d2c186a75cd2.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "checkmarkIconMedium": {
    "url": "/hbui/assets/Checkmark-5c5c70621db320ba2b4b.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "checkmarkDotIconMedium": {
    "url": "/hbui/assets/Checkmark-Dot-83674bf0ce7c53a54345.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronDoubleDownIconMedium": {
    "url": "/hbui/assets/Chevron-Double-Down-576b87282d807b26b106.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronDoubleLeftIconMedium": {
    "url": "/hbui/assets/Chevron-Double-Left-5511d39f39b3acd491c1.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronDoubleRightIconMedium": {
    "url": "/hbui/assets/Chevron-Double-Right-f23357248d60fa90abac.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronDoubleUpIconMedium": {
    "url": "/hbui/assets/Chevron-Double-Up-f699c8b8270f8e346622.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronDownIconMedium": {
    "url": "/hbui/assets/Chevron-Down-f78fe544e233d872e3dc.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronLeftIconMedium": {
    "url": "/hbui/assets/Chevron-Left-8d197572f18d4a55f95d.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronRightIconMedium": {
    "url": "/hbui/assets/Chevron-Right-afebfb1c89fd62eb3749.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "chevronUpIconMedium": {
    "url": "/hbui/assets/Chevron-Up-d8cf47a50d52d10115da.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "clearIconMedium": {
    "url": "/hbui/assets/Clear-0d9302da8b0cf861b19c.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "closeIconMedium": {
    "url": "/hbui/assets/Close-5979125403a29b489ba1.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "dragAndDropIconMedium": {
    "url": "/hbui/assets/Drag-And-Drop-5bf232825f052f80addc.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "informationIconMedium": {
    "url": "/hbui/assets/Information-5c89015a19e3b3ccdbef.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "lockLockedIconMedium": {
    "url": "/hbui/assets/Lock-Locked-324dd6d761961d7b7be9.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "lockUnlockedIconMedium": {
    "url": "/hbui/assets/Lock-Unlocked-010337b3fc883113f53f.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "menuIconMedium": {
    "url": "/hbui/assets/Menu-e08c4bf64a0c83ccb1f0.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "minimizeDrawerIconMedium": {
    "url": "/hbui/assets/Minimize-Drawer-99153602c6190ba93610.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "minimizeIconMedium": {
    "url": "/hbui/assets/Minimize-3f9d7046333bb27be5e1.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "optionsHorizontalIconMedium": {
    "url": "/hbui/assets/Options-Horizontal-3133343f1dadf7a70c97.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "optionsVerticalIconMedium": {
    "url": "/hbui/assets/Options-Vertical-ce1be81f98ce46785498.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "restoreMinimizedIconMedium": {
    "url": "/hbui/assets/Restore-Minimized-892df8bc749633167356.png",
    "size": "medium",
    "sizeRem": "1rem"
  },
  "activateIcon": {
    "url": "/hbui/assets/Activate-958169e3d2aefb67c5e5.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "balanceIcon": {
    "url": "/hbui/assets/Balance-2ea683e51793b3a75aef.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "blocksIcon": {
    "url": "/hbui/assets/Blocks-c1906e282cd845950142.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "brushIcon": {
    "url": "/hbui/assets/Brush-20e62e796525de275b66.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "checkmarkIcon": {
    "url": "/hbui/assets/Checkmark-146e6e1d90a5252799a5.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "chevronLeftIconLarge": {
    "url": "/hbui/assets/Chevron-Left-fa7083da01119acd79a2.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "chevronRightIconLarge": {
    "url": "/hbui/assets/Chevron-Right-1d4f98b0ad98623f9d16.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "clearIcon": {
    "url": "/hbui/assets/Clear-1ad826e9c201c7fedf4c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "clipboardIcon": {
    "url": "/hbui/assets/Clipboard-bbbc0599339c4829855f.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "controlHelpIcon": {
    "url": "/hbui/assets/ControlHelp-711764c6dbf43530e5fe.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "copyIcon": {
    "url": "/hbui/assets/Copy-9b6af84bc85c68bc308e.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "crosshairIcon": {
    "url": "/hbui/assets/Crosshair-162a0176e1c38d93ccd3.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cubeIcon": {
    "url": "/hbui/assets/Cube-c5d0fbf870d415a0c44a.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cubeHollowIcon": {
    "url": "/hbui/assets/Cube-Hollow-779fe3b4b9ebea0927fc.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cursorFillIcon": {
    "url": "/hbui/assets/Cursor-Fill-c8200458deae5c46c3fd.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cursorOutlineIcon": {
    "url": "/hbui/assets/Cursor-Outline-d517e199d2d50f81f73a.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cutIcon": {
    "url": "/hbui/assets/Cut-49489a9f2e1f158ae062.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "cylinderIcon": {
    "url": "/hbui/assets/Cylinder-593a52533262c7ac6cd3.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "debugIcon": {
    "url": "/hbui/assets/Debug-0875b68275335bb21ac7.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "documentIcon": {
    "url": "/hbui/assets/Document-f88cabe7d416c25c896c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "dragIcon": {
    "url": "/hbui/assets/Drag-d99e23572a715595ee18.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "editIcon": {
    "url": "/hbui/assets/Edit-887593a7c3d9749e237a.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "enderEyeIcon": {
    "url": "/hbui/assets/Ender-Eye-b4eb2b9966757f1e6ec5.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "envelopeIcon": {
    "url": "/hbui/assets/Envelope-89e113c0995d7ee4c1ba.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "errorIcon": {
    "url": "/hbui/assets/Error-0d91b8f32485c56b993f.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "exitIcon": {
    "url": "/hbui/assets/Exit-dd8fc388bbbea740992d.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "exportIcon": {
    "url": "/hbui/assets/Export-318a2e9a498187d284cf.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "externalLinkIcon": {
    "url": "/hbui/assets/External-Link-6deadd1aad5dcfe214c4.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "eyeIcon": {
    "url": "/hbui/assets/Eye-be41d0678f5924371a1c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "eyeClosedIcon": {
    "url": "/hbui/assets/Eye-Closed-cf0b35458d9c652ee3d5.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "eyeDropperIcon": {
    "url": "/hbui/assets/Eye-Dropper-b089170ed392711a662c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "eyeDropperFillIcon": {
    "url": "/hbui/assets/Eye-Dropper-Fill-8984766d2e841660588d.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "fillIcon": {
    "url": "/hbui/assets/Fill-0adc126b1092e033c97a.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "filterIcon": {
    "url": "/hbui/assets/Filter-835272b58644c815f123.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "filterFillIcon": {
    "url": "/hbui/assets/Filter-Fill-1649a77db1c198295e75.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "fireIcon": {
    "url": "/hbui/assets/Fire-ecdf3eb7a89c3073b5a7.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "folderClosedIcon": {
    "url": "/hbui/assets/Folder-Closed-3d818db3b5f8ff0e8a4a.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "folderOpenIcon": {
    "url": "/hbui/assets/Folder-Open-d16606ee21c6a7d1a043.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "gridIcon": {
    "url": "/hbui/assets/Grid-4f94726ce02c0e7b55f7.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "homeIcon": {
    "url": "/hbui/assets/Home-02b3e27c45a2cdc76560.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "imageIcon": {
    "url": "/hbui/assets/Image-6a501779e099d4483963.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "informationIcon": {
    "url": "/hbui/assets/Information-44f8320dd4c8b79ffd22.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "listIcon": {
    "url": "/hbui/assets/List-d57ec7b5b9763035cca4.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "lockLockedIcon": {
    "url": "/hbui/assets/Lock-Locked-e98de25ac2e4a0a9b77c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "lockUnlockedIcon": {
    "url": "/hbui/assets/Lock-Unlocked-4fd1ceefdd09627c63eb.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeIcon": {
    "url": "/hbui/assets/Marquee-c8b0248d6ba520710ab1.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeAddIcon": {
    "url": "/hbui/assets/Marquee-Add-e212f16720f32f17f353.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeLockIcon": {
    "url": "/hbui/assets/Marquee-Lock-15b0650e83eb2ffe8a3f.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeNewIcon": {
    "url": "/hbui/assets/Marquee-New-f4cc72bb45a0922969a0.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeRemoveIcon": {
    "url": "/hbui/assets/Marquee-Remove-60cd9dba89fdcf1be7ad.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "marqueeSubtractIcon": {
    "url": "/hbui/assets/Marquee-Subtract-39a587051d8bdb1c9fd9.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "menuIcon": {
    "url": "/hbui/assets/Menu-8af40089ac1635474355.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "minusIcon": {
    "url": "/hbui/assets/Minus-47cf96f41d776d814646.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "moveIcon": {
    "url": "/hbui/assets/Move-c68e143586177e639833.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "objectIcon": {
    "url": "/hbui/assets/Object-7ce37b1b4f7b24554dfd.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "objectSelectIcon": {
    "url": "/hbui/assets/Object-Select-21922b6aba3a6da6480c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "optionsHorizontalIcon": {
    "url": "/hbui/assets/Options-Horizontal-426f7783c8eede73d0a9.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "optionsVerticalIcon": {
    "url": "/hbui/assets/Options-Vertical-9456a60bb745e1e0967c.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "paletteIcon": {
    "url": "/hbui/assets/Palette-3efaf2fa6dbb7d98b0de.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "pasteIcon": {
    "url": "/hbui/assets/Paste-46874ed0aa249f36c36b.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "pinIcon": {
    "url": "/hbui/assets/Pin-fa860f2bda31ba93099e.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "planesIcon": {
    "url": "/hbui/assets/Planes-88eeb30566a9d02c99d9.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "playIcon": {
    "url": "/hbui/assets/Play-b8e5aadba97d31b3abd0.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "playersIcon": {
    "url": "/hbui/assets/Players-6342b44ca2f8aedf3ea4.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "plusIcon": {
    "url": "/hbui/assets/Plus-48f3d515c1b14439d2ae.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "pyramidIcon": {
    "url": "/hbui/assets/Pyramid-c07c29e1051c454cf9f5.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "questionMarkIcon": {
    "url": "/hbui/assets/Question-Mark-c486f85453f723c2f510.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "rectangleIcon": {
    "url": "/hbui/assets/Rectangle-d30d114a4c7e7e943a09.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "redoIcon": {
    "url": "/hbui/assets/Redo-518f75e152f2e8412b99.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "reloadIcon": {
    "url": "/hbui/assets/Reload-5717bba55eb67ef86ac8.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "rotateIcon": {
    "url": "/hbui/assets/Rotate-4d1009f439ec99e98e58.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "rotateContentIcon": {
    "url": "/hbui/assets/Rotate-Content-3a916a1858171dfecb3f.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "saveIcon": {
    "url": "/hbui/assets/Save-72f2459c8791060b72eb.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "scaleIcon": {
    "url": "/hbui/assets/Scale-06d2b7175d24a5e80bec.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "searchIcon": {
    "url": "/hbui/assets/Search-c8b139db2204a77723aa.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "sessionIcon": {
    "url": "/hbui/assets/Session-fc4accf64e76146486fc.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "settingsIcon": {
    "url": "/hbui/assets/Settings-8f90a7636bfd4c817e7b.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "sizeIcon": {
    "url": "/hbui/assets/Size-aabd3102bd9e8de47f47.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "slashCommandIcon": {
    "url": "/hbui/assets/Slash-Command-f54e4f7a4e41e75b2259.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "sourceIcon": {
    "url": "/hbui/assets/Source-124a3514bcdb1356c78f.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "sphereIcon": {
    "url": "/hbui/assets/Sphere-98ae84f8009018b27417.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "squareIcon": {
    "url": "/hbui/assets/Square-9d02f8980c1de7dfa7b3.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "stopIcon": {
    "url": "/hbui/assets/Stop-3788c956e48e3e3dcdbe.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "structureIcon": {
    "url": "/hbui/assets/Structure-ec2231021ed05bacfe63.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "transformIcon": {
    "url": "/hbui/assets/Transform-01978e2121bd7f1714e1.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "trashCanIcon": {
    "url": "/hbui/assets/Trash-Can-1661e78af971e4c1356b.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "undoIcon": {
    "url": "/hbui/assets/Undo-6e480e5b6dddd874c248.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "warningIcon": {
    "url": "/hbui/assets/Warning-b499a7a09f376c8c3f19.png",
    "size": "large",
    "sizeRem": "2.4rem"
  },
  "worldIcon": {
    "url": "/hbui/assets/World-c4d7e28b02a3ff918f13.png",
    "size": "large",
    "sizeRem": "2.4rem"
  }
} as const;

export const EDITOR_PACK_ICONS = {
  "Activate": "/pack/textures/editor/Activate.png",
  "annotation_edit": "/pack/textures/editor/annotation_edit.gif",
  "annotations": "/pack/textures/editor/annotations.gif",
  "Arrow-Down-Right": "/pack/textures/editor/Arrow-Down-Right.png",
  "Arrow-Down": "/pack/textures/editor/Arrow-Down.png",
  "Arrow-Left": "/pack/textures/editor/Arrow-Left.png",
  "Arrow-Right": "/pack/textures/editor/Arrow-Right.png",
  "Arrow-Up-Left": "/pack/textures/editor/Arrow-Up-Left.png",
  "Arrow-Up": "/pack/textures/editor/Arrow-Up.png",
  "bake_layout": "/pack/textures/editor/bake_layout.gif",
  "block-inspector": "/pack/textures/editor/block-inspector.png",
  "block-mode": "/pack/textures/editor/block-mode.png",
  "Block-Palette": "/pack/textures/editor/Block-Palette.png",
  "BlockInspector": "/pack/textures/editor/BlockInspector.gif",
  "Brush": "/pack/textures/editor/Brush.png",
  "Camera": "/pack/textures/editor/Camera.png",
  "create_layout": "/pack/textures/editor/create_layout.gif",
  "Cube": "/pack/textures/editor/Cube.png",
  "CustomDimensions-IntroTab1": "/pack/textures/editor/CustomDimensions-IntroTab1.gif",
  "CustomMeshTool-IntroTab1": "/pack/textures/editor/CustomMeshTool-IntroTab1.gif",
  "Data-Empty": "/pack/textures/editor/Data-Empty.png",
  "Entity-Edit": "/pack/textures/editor/Entity-Edit.png",
  "Entity": "/pack/textures/editor/Entity.png",
  "EntityInspector": "/pack/textures/editor/EntityInspector.gif",
  "Erase": "/pack/textures/editor/Erase.png",
  "Export": "/pack/textures/editor/Export.png",
  "Extensions-Large": "/pack/textures/editor/Extensions-Large.png",
  "Extensions": "/pack/textures/editor/Extensions.png",
  "Extrude": "/pack/textures/editor/Extrude.gif",
  "face-mode": "/pack/textures/editor/face-mode.png",
  "farm-generator": "/pack/textures/editor/farm-generator.png",
  "Farm": "/pack/textures/editor/Farm.png",
  "FarmTool": "/pack/textures/editor/FarmTool.gif",
  "Fill": "/pack/textures/editor/Fill.png",
  "Flatten": "/pack/textures/editor/Flatten.png",
  "Flood-tool": "/pack/textures/editor/Flood-tool.png",
  "Frame-Selection": "/pack/textures/editor/Frame-Selection.png",
  "goto-mark": "/pack/textures/editor/goto-mark.png",
  "Grapple": "/pack/textures/editor/Grapple.png",
  "GuidePlanes-IntroTab1": "/pack/textures/editor/GuidePlanes-IntroTab1.gif",
  "GuidePlanes-IntroTab2": "/pack/textures/editor/GuidePlanes-IntroTab2.gif",
  "Jigsaw-Large": "/pack/textures/editor/Jigsaw-Large.png",
  "Jigsaw": "/pack/textures/editor/Jigsaw.png",
  "layouts": "/pack/textures/editor/layouts.gif",
  "Lift": "/pack/textures/editor/Lift.png",
  "Line": "/pack/textures/editor/Line.png",
  "LineTool": "/pack/textures/editor/LineTool.gif",
  "Marquee-Add": "/pack/textures/editor/Marquee-Add.png",
  "Marquee-Subtract": "/pack/textures/editor/Marquee-Subtract.png",
  "marquee": "/pack/textures/editor/marquee.png",
  "mask": "/pack/textures/editor/mask.png",
  "ObjectTool": "/pack/textures/editor/ObjectTool.png",
  "Paste": "/pack/textures/editor/Paste.png",
  "PastePreview": "/pack/textures/editor/PastePreview.gif",
  "Pencil": "/pack/textures/editor/Pencil.png",
  "Pin_24": "/pack/textures/editor/Pin_24.png",
  "Pin": "/pack/textures/editor/Pin.png",
  "Play": "/pack/textures/editor/Play.png",
  "Player": "/pack/textures/editor/Player.png",
  "Players": "/pack/textures/editor/Players.png",
  "Playtest": "/pack/textures/editor/Playtest.png",
  "plus": "/pack/textures/editor/plus.png",
  "Point-Subtract": "/pack/textures/editor/Point-Subtract.png",
  "Realms": "/pack/textures/editor/Realms.png",
  "Repeater": "/pack/textures/editor/Repeater.png",
  "replace": "/pack/textures/editor/replace.png",
  "ruler-tool": "/pack/textures/editor/ruler-tool.png",
  "Ruler": "/pack/textures/editor/Ruler.png",
  "ScaleTool": "/pack/textures/editor/ScaleTool.png",
  "Select-Fill": "/pack/textures/editor/Select-Fill.png",
  "Selection": "/pack/textures/editor/Selection.gif",
  "Shrinkwrap": "/pack/textures/editor/Shrinkwrap.png",
  "SmartFill": "/pack/textures/editor/SmartFill.gif",
  "Summon": "/pack/textures/editor/Summon.gif",
  "Teleport": "/pack/textures/editor/Teleport.png",
  "Terrain-Elevation-Lower": "/pack/textures/editor/Terrain-Elevation-Lower.png",
  "Terrain-Elevation-Raise": "/pack/textures/editor/Terrain-Elevation-Raise.png",
  "Terrain-Elevation": "/pack/textures/editor/Terrain-Elevation.png",
  "Terrain-Flatten-Both": "/pack/textures/editor/Terrain-Flatten-Both.png",
  "Terrain-Flatten-Down": "/pack/textures/editor/Terrain-Flatten-Down.png",
  "Terrain-Flatten-Up": "/pack/textures/editor/Terrain-Flatten-Up.png",
  "Terrain-Flatten": "/pack/textures/editor/Terrain-Flatten.png",
  "Terrain-Roughen": "/pack/textures/editor/Terrain-Roughen.png",
  "Terrain-Smooth": "/pack/textures/editor/Terrain-Smooth.png",
  "Terrain": "/pack/textures/editor/Terrain.png",
  "Tile-View": "/pack/textures/editor/Tile-View.png",
  "Vibrant-Visuals": "/pack/textures/editor/Vibrant-Visuals.png",
  "Volume-Highlight-Overlay": "/pack/textures/editor/Volume-Highlight-Overlay.png",
  "VV-Copy-Clipboard": "/pack/textures/editor/VV-Copy-Clipboard.png",
  "VV-Export": "/pack/textures/editor/VV-Export.png",
  "VV-Import": "/pack/textures/editor/VV-Import.png",
  "VV-Reset": "/pack/textures/editor/VV-Reset.png",
  "Workbench": "/pack/textures/editor/Workbench.png",
  "World": "/pack/textures/editor/World.png",
  "Wrench-Angled": "/pack/textures/editor/Wrench-Angled.png"
} as const;

export type EditorPackIconName = keyof typeof EDITOR_PACK_ICONS;
