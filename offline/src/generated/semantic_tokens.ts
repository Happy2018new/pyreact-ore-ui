/*
 * Auto-generated from Bedrock 1.26.71 index-a4f182116a64afbf2657.js
 * cross-verified against docs/inventory/elements_t1.json.
 *
 * - Collections: 11 resolved semantic token collections
 * - Concrete semantic roles (_r): 31 (+ "inherit" = 32 valid role prop values)
 * - States: 6 | Emphasis variants: 6 | Color properties: 12
 * - Verified sound IDs: 8 (10 semantic sound keys)
 */

export const SEMANTIC_ROLES = [
  "neutral",
  "neutral20",
  "neutral50",
  "neutral60",
  "neutral80",
  "neutral90",
  "neutral100",
  "primary",
  "primaryTint",
  "secondary",
  "tertiary",
  "success",
  "successTint",
  "destructive",
  "destructiveTint",
  "informative",
  "informativeTint",
  "notice",
  "noticeTint",
  "PDPCore",
  "PDPPlus",
  "dataViz01",
  "dataViz02",
  "dataViz03",
  "dataViz04",
  "dataViz05",
  "dataViz06",
  "dataViz07",
  "dataVizLine",
  "paper",
  "neutralAlpha60"
] as const;

export type SemanticRole = (typeof SEMANTIC_ROLES)[number];

/** All 32 valid `role` prop values accepted by Ore UI components (31 concrete roles + "inherit"). */
export const SEMANTIC_ROLE_PROP_VALUES = [
  "neutral",
  "neutral20",
  "neutral50",
  "neutral60",
  "neutral80",
  "neutral90",
  "neutral100",
  "primary",
  "primaryTint",
  "secondary",
  "tertiary",
  "success",
  "successTint",
  "destructive",
  "destructiveTint",
  "informative",
  "informativeTint",
  "notice",
  "noticeTint",
  "PDPCore",
  "PDPPlus",
  "dataViz01",
  "dataViz02",
  "dataViz03",
  "dataViz04",
  "dataViz05",
  "dataViz06",
  "dataViz07",
  "dataVizLine",
  "paper",
  "neutralAlpha60",
  "inherit"
] as const;

export type SemanticRoleOrInherit = (typeof SEMANTIC_ROLE_PROP_VALUES)[number];

export const SEMANTIC_STATES = [
  "default",
  "hovered",
  "pressed",
  "disabled",
  "selected",
  "focused"
] as const;

export type SemanticState = (typeof SEMANTIC_STATES)[number];

export const SEMANTIC_STATE_SHORT_CLASSES: Readonly<Record<SemanticState, string>> = {
  default: 'base',
  hovered: 'hover',
  pressed: 'press',
  disabled: 'disable',
  selected: 'select',
  focused: 'focus',
} as const;

export const SEMANTIC_EMPHASIS_VARIANTS = [
  "regular",
  "dimmest",
  "dimmer",
  "stronger",
  "strongest",
  "reversed"
] as const;

export type SemanticEmphasis = (typeof SEMANTIC_EMPHASIS_VARIANTS)[number];

export const SEMANTIC_COLOR_PROPERTIES = [
  "text",
  "icon",
  "border",
  "caret",
  "background",
  "shadow",
  "outline",
  "overlay",
  "dropShadow",
  "specular",
  "bevel",
  "highlight"
] as const;

export type SemanticColorProperty = (typeof SEMANTIC_COLOR_PROPERTIES)[number];

export const SEMANTIC_COMPONENT_OVERRIDE_SLOTS = {
  "button": [
    "text"
  ],
  "pressable": [
    "main",
    "border",
    "text"
  ],
  "panel": [
    "main"
  ],
  "inputLegend": [
    "sideContainer",
    "inputHint"
  ]
} as const;

export type SemanticComponentOverrideSlot = keyof typeof SEMANTIC_COMPONENT_OVERRIDE_SLOTS;

export const SEMANTIC_SOUND_KEYS = [
  "reject",
  "click",
  "press",
  "focus",
  "hover",
  "hoverExit",
  "contract",
  "expand",
  "toggle",
  "lift"
] as const;

export type SemanticSoundKey = (typeof SEMANTIC_SOUND_KEYS)[number];

export const VERIFIED_SOUND_IDS = [
  "note.bass",
  "random.click",
  "ui.drawer_close",
  "ui.drawer_open",
  "ui.hardcore_disable",
  "ui.hardcore_enable",
  "ui.hardcore_toggle_press",
  "ui.reject"
] as const;

export type VerifiedSoundId = (typeof VERIFIED_SOUND_IDS)[number];

export interface SemanticSpecularBevelPair {
  readonly top: string;
  readonly bottom: string;
}

export type SemanticStateLeaf = string | SemanticSpecularBevelPair;

export type SemanticStateMap = {
  readonly [S in SemanticState]?: SemanticStateLeaf;
};

export interface SemanticColorPropertyNode {
  readonly [key: string]: SemanticStateLeaf | SemanticStateMap | undefined;
}

export type SemanticColorRoleMap = {
  readonly [R in SemanticRole]?: Readonly<Record<string, SemanticColorPropertyNode>>;
};

export type SemanticSoundRoleMap = {
  readonly [R in SemanticRole]?: Readonly<Partial<Record<SemanticSoundKey, string>>>;
};

export type SemanticComponentOverrideMap = Readonly<
  Record<
    string,
    Readonly<
      Record<
        string,
        Readonly<Record<string, Readonly<Record<string, Readonly<Record<string, string>>>>>>
      >
    >
  >
>;

export interface SemanticTokenCollection {
  readonly id: string;
  readonly sound?: SemanticSoundRoleMap;
  readonly color?: SemanticColorRoleMap;
  readonly component?: SemanticComponentOverrideMap;
}

export const SEMANTIC_COLLECTION_IDS = [
  "vanilla",
  "marketplace",
  "realms",
  "marketplacePass",
  "modalCollection",
  "gameplayInputLegendCollection",
  "partyTabAccentCollection",
  "serverErrorDescriptionCollection",
  "gamedropCollection",
  "splashText",
  "example"
] as const;

export type SemanticCollectionId = (typeof SEMANTIC_COLLECTION_IDS)[number];

export const SEMANTIC_TOKEN_COLLECTIONS: Readonly<Record<SemanticCollectionId, SemanticTokenCollection>> = {
  "vanilla": {
    "id": "vanilla",
    "sound": {
      "neutral": {
        "reject": "ui.reject",
        "press": "random.click",
        "contract": "random.click",
        "expand": "random.click",
        "toggle": "random.click",
        "lift": "random.click",
        "click": "random.click"
      },
      "primary": {
        "press": "random.click"
      }
    },
    "color": {
      "neutral": {
        "background": {
          "default": "#48494a",
          "hovered": "#58585a",
          "pressed": "#313233",
          "disabled": "#b1b2b5",
          "selected": "#313233"
        },
        "text": {
          "dimmer": {
            "default": "#d0d1d4",
            "disabled": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          },
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          }
        },
        "shadow": {
          "default": "#313233",
          "disabled": "#8c8d90"
        },
        "dropShadow": {
          "default": "rgba(0, 0, 0, 0.25)"
        },
        "icon": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#58585a"
          }
        },
        "caret": {
          "regular": {
            "default": "#6cc349"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.2)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.3)"
          }
        },
        "outline": {
          "default": "#ffffff"
        },
        "highlight": {
          "default": "transparent",
          "hovered": "rgba(0, 0, 0, 0.1)"
        },
        "overlay": {
          "default": "rgba(0, 0, 0, 0.7)"
        }
      },
      "neutral20": {
        "background": {
          "default": "#e6e8eb",
          "hovered": "#f4f6f9",
          "pressed": "#d0d1d4"
        },
        "shadow": {
          "default": "#b1b2b5"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          },
          "dimmest": {
            "default": "#d0d1d4"
          }
        },
        "icon": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "outline": {
          "default": "#000000"
        },
        "specular": {
          "default": {
            "top": "#ffffff",
            "bottom": "rgba(255, 255, 255, 0.2)"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.3)"
          }
        }
      },
      "neutral50": {
        "background": {
          "default": "#8c8d90",
          "hovered": "#b1b2b5",
          "pressed": "#58585a"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#8c8d90"
          }
        },
        "overlay": {
          "default": "rgba(0, 0, 0, 0.5)"
        },
        "icon": {
          "regular": {
            "default": "#8c8d90"
          }
        }
      },
      "neutral60": {
        "background": {
          "default": "#58585a",
          "hovered": "#48494a",
          "pressed": "#313233",
          "disabled": "#48494a"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#8c8d90"
          },
          "dimmest": {
            "default": "#8c8d90"
          }
        },
        "text": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#b1b2b5"
          }
        },
        "icon": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#b1b2b5"
          }
        }
      },
      "neutral80": {
        "background": {
          "default": "#313233",
          "hovered": "#48494a",
          "selected": "#48494a",
          "pressed": "#242425"
        },
        "shadow": {
          "default": "#242425"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          }
        },
        "caret": {
          "regular": {
            "default": "#6cc349"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.4)"
          },
          "hovered": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.4)"
          },
          "pressed": {
            "top": "rgba(0, 0, 0, 0.8)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "selected": {
            "top": "rgba(0, 0, 0, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "overlay": {
          "default": "rgba(0, 0, 0, 0.4)"
        }
      },
      "neutral90": {
        "background": {
          "default": "#242425"
        },
        "shadow": {
          "default": "#1e1e1f"
        }
      },
      "neutral100": {
        "background": {
          "default": "#1e1e1f"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          }
        }
      },
      "primary": {
        "background": {
          "default": "#3c8527",
          "hovered": "#2a641c",
          "pressed": "#1d4d13"
        },
        "shadow": {
          "default": "#1d4d13"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "icon": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.2)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "hovered": {
            "top": "rgba(255, 255, 255, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.3)"
          }
        }
      },
      "primaryTint": {
        "background": {
          "default": "#6cc349"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "secondary": {
        "background": {
          "default": "#d0d1d4",
          "hovered": "#b1b2b5",
          "pressed": "#b1b2b5"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "icon": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#58585a"
          }
        },
        "shadow": {
          "default": "#58585a"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.6)",
            "bottom": "rgba(255, 255, 255, 0.4)"
          },
          "hovered": {
            "top": "rgba(255, 255, 255, 0.8)",
            "bottom": "rgba(255, 255, 255, 0.6)"
          }
        }
      },
      "success": {
        "background": {
          "default": "#3c8527"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        }
      },
      "successTint": {
        "background": {
          "default": "#a0e081"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "informative": {
        "background": {
          "default": "#2e6be5"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "informativeTint": {
        "background": {
          "default": "#8cb3ff"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "destructive": {
        "background": {
          "default": "#ca3636",
          "hovered": "#c02d2d",
          "pressed": "#ad1d1d"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "icon": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "shadow": {
          "default": "#ad1d1d"
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.2)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "hovered": {
            "top": "rgba(255, 255, 255, 0.5)",
            "bottom": "rgba(255, 255, 255, 0.4)"
          }
        }
      },
      "destructiveTint": {
        "background": {
          "default": "#ff8080"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "notice": {
        "background": {
          "default": "#d3791f"
        }
      },
      "noticeTint": {
        "background": {
          "default": "#ffe866"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz01": {
        "background": {
          "default": "#42CCCC"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz02": {
        "background": {
          "default": "#9471E0"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz03": {
        "background": {
          "default": "#ffb366"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz04": {
        "background": {
          "default": "#89DEF9"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz05": {
        "background": {
          "default": "#a0e081"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz06": {
        "background": {
          "default": "#F064B8"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataViz07": {
        "background": {
          "default": "#ffe866"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "dataVizLine": {
        "background": {
          "default": "#d0d1d4"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "paper": {
        "background": {
          "default": "#ffffff"
        },
        "text": {
          "regular": {
            "default": "#000000",
            "disabled": "#48494a"
          },
          "dimmer": {
            "default": "#58585a"
          }
        },
        "icon": {
          "regular": {
            "default": "#000000",
            "disabled": "#48494a"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#8c8d90"
          }
        },
        "caret": {
          "regular": {
            "default": "#000000"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.2)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.3)"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "highlight": {
          "default": "transparent",
          "hovered": "rgba(0, 0, 0, 0.1)"
        }
      },
      "neutralAlpha60": {
        "background": {
          "default": "rgba(0, 0, 0, 0.6)",
          "hovered": "#48494a",
          "selected": "#48494a",
          "pressed": "#242425"
        },
        "bevel": {
          "default": {
            "top": "rgba(0, 0, 0, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "hovered": {
            "top": "rgba(0, 0, 0, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "selected": {
            "top": "rgba(0, 0, 0, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "pressed": {
            "top": "rgba(0, 0, 0, 0.8)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "border": {}
      }
    }
  },
  "marketplace": {
    "id": "marketplace",
    "color": {
      "primary": {
        "background": {
          "default": "#ffc42b"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "notice": {
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "noticeTint": {
        "background": {
          "default": "#242425"
        },
        "text": {
          "regular": {
            "default": "#ffd953"
          }
        },
        "border": {
          "regular": {
            "default": "#ffd953"
          }
        }
      },
      "neutral90": {
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      }
    }
  },
  "realms": {
    "id": "realms",
    "sound": {
      "secondary": {
        "press": "random.click"
      }
    },
    "color": {
      "primary": {
        "background": {
          "default": "#7345E5",
          "hovered": "#5D2CC6",
          "pressed": "#4A1CAC",
          "disabled": "#b1b2b5"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#58585a"
          }
        },
        "overlay": {
          "default": "rgba(5, 0, 41, 0.5)"
        },
        "shadow": {
          "default": "#4A1CAC",
          "disabled": "#8c8d90"
        },
        "text": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          }
        },
        "icon": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(208, 131, 255, 0.5)",
            "bottom": "rgba(182, 81, 245, 0.4)"
          },
          "hovered": {
            "top": "rgba(208, 131, 255, 0.7)",
            "bottom": "rgba(182, 81, 245, 0.6)"
          }
        },
        "caret": {
          "regular": {
            "default": "#000000"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.3)"
          },
          "selected": {
            "top": "rgba(5, 0, 41, 0.4)",
            "bottom": "rgba(208, 131, 255, 0.5)"
          },
          "hovered": {
            "top": "rgba(5, 0, 41, 0.4)",
            "bottom": "rgba(208, 131, 255, 0.5)"
          },
          "pressed": {
            "top": "rgba(5, 0, 41, 0.4)",
            "bottom": "rgba(208, 131, 255, 0.5)"
          }
        },
        "outline": {
          "default": "#ffffff"
        }
      },
      "neutral": {
        "background": {
          "default": "#48494a",
          "hovered": "#58585a",
          "pressed": "#313233",
          "disabled": "#b1b2b5",
          "selected": "#313233"
        },
        "text": {
          "dimmer": {
            "default": "#d0d1d4",
            "disabled": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          },
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          }
        },
        "shadow": {
          "default": "#313233",
          "disabled": "#8c8d90"
        },
        "dropShadow": {
          "default": "rgba(0, 0, 0, 0.25)"
        },
        "icon": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#58585a"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#58585a"
          }
        },
        "caret": {
          "regular": {
            "default": "#6cc349"
          }
        },
        "specular": {
          "default": {
            "top": "rgba(255, 255, 255, 0.2)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.3)"
          }
        },
        "outline": {
          "default": "#ffffff"
        },
        "highlight": {
          "default": "transparent",
          "hovered": "rgba(0, 0, 0, 0.1)"
        },
        "overlay": {
          "default": "rgba(5, 0, 41, 0.7)"
        }
      },
      "neutral50": {
        "background": {
          "default": "#8c8d90",
          "hovered": "#b1b2b5",
          "pressed": "#58585a"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#8c8d90"
          }
        },
        "overlay": {
          "default": "rgba(5, 0, 41, 0.5)"
        },
        "icon": {
          "regular": {
            "default": "#8c8d90"
          }
        }
      },
      "neutral80": {
        "background": {
          "default": "#313233",
          "hovered": "#48494a",
          "selected": "#48494a",
          "pressed": "#242425"
        },
        "shadow": {
          "default": "#242425"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "dimmest": {
            "default": "#b1b2b5"
          }
        },
        "caret": {
          "regular": {
            "default": "#6cc349"
          }
        },
        "bevel": {
          "default": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.4)"
          },
          "hovered": {
            "top": "rgba(255, 255, 255, 0.1)",
            "bottom": "rgba(0, 0, 0, 0.4)"
          },
          "pressed": {
            "top": "rgba(0, 0, 0, 0.8)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          },
          "selected": {
            "top": "rgba(0, 0, 0, 0.4)",
            "bottom": "rgba(255, 255, 255, 0.1)"
          }
        },
        "overlay": {
          "default": "rgba(5, 0, 41, 0.8)"
        }
      },
      "primaryTint": {
        "background": {
          "default": "#AC90F3"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "informative": {
        "background": {
          "default": "#050029"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f",
            "disabled": "#8c8d90"
          }
        }
      },
      "PDPCore": {
        "specular": {
          "default": {
            "top": "rgba(172, 144, 243, 0.5)",
            "bottom": "rgba(172, 144, 243, 0.5)"
          }
        },
        "text": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#777682"
          },
          "dimmer": {
            "default": "#FB95E2"
          },
          "dimmest": {
            "default": "#5D5974"
          },
          "stronger": {
            "default": "#AC90F3"
          }
        }
      },
      "PDPPlus": {
        "specular": {
          "default": {
            "top": "rgba(244, 96, 210, 0.5)",
            "bottom": "rgba(244, 96, 210, 0.5)"
          }
        },
        "text": {
          "regular": {
            "default": "#ffffff",
            "disabled": "#777682"
          },
          "dimmer": {
            "default": "#FB95E2"
          },
          "dimmest": {
            "default": "#5D5974"
          },
          "stronger": {
            "default": "#E833C2"
          }
        }
      }
    }
  },
  "marketplacePass": {
    "id": "marketplacePass",
    "color": {
      "primary": {
        "background": {
          "default": "#ffc42b"
        },
        "shadow": {
          "default": "#8a7500"
        },
        "text": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#ffffff"
        },
        "icon": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "primaryTint": {
        "background": {
          "default": "#fff0c5"
        },
        "border": {
          "regular": {
            "default": "#f8af2b"
          }
        }
      },
      "neutral": {
        "text": {
          "regular": {
            "default": "#e5c317"
          },
          "dimmer": {
            "default": "#d0d1d4"
          },
          "stronger": {
            "default": "#ffd953"
          }
        },
        "icon": {
          "regular": {
            "default": "#e5c317"
          },
          "dimmer": {
            "default": "#d0d1d4"
          }
        }
      },
      "informative": {
        "background": {
          "default": "#242425"
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      },
      "PDPPlus": {
        "text": {
          "regular": {
            "default": "#ffffff"
          },
          "stronger": {
            "default": "#ffd953"
          }
        }
      }
    }
  },
  "modalCollection": {
    "id": "modalCollection",
    "color": {
      "success": {
        "background": {
          "default": "#3c8527"
        },
        "text": {
          "regular": {
            "default": "#3c8527"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#3c8527"
          }
        }
      },
      "informative": {
        "background": {
          "default": "#2e6be5"
        },
        "text": {
          "regular": {
            "default": "#2e6be5"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#2e6be5"
          }
        }
      },
      "destructive": {
        "background": {
          "default": "#b62525"
        },
        "text": {
          "regular": {
            "default": "#b62525"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#b62525"
          }
        }
      },
      "notice": {
        "background": {
          "default": "#1e1e1f"
        },
        "text": {
          "regular": {
            "default": "#ffe866"
          }
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        },
        "outline": {
          "default": "#1e1e1f"
        },
        "icon": {
          "regular": {
            "default": "#ffe866"
          }
        }
      }
    }
  },
  "gameplayInputLegendCollection": {
    "id": "gameplayInputLegendCollection",
    "color": {
      "neutral100": {
        "background": {
          "default": "none"
        },
        "specular": {
          "default": {
            "top": "none",
            "bottom": "none"
          }
        },
        "text": {
          "regular": {
            "default": "#ffffff"
          }
        }
      }
    }
  },
  "partyTabAccentCollection": {
    "id": "partyTabAccentCollection",
    "color": {
      "neutral80": {
        "background": {
          "default": "#242425"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      }
    }
  },
  "serverErrorDescriptionCollection": {
    "id": "serverErrorDescriptionCollection",
    "color": {
      "neutral80": {
        "background": {
          "default": "#242425"
        },
        "border": {
          "regular": {
            "default": "#1e1e1f"
          }
        }
      }
    }
  },
  "gamedropCollection": {
    "id": "gamedropCollection",
    "color": {
      "neutral100": {
        "background": {
          "default": "#242425"
        }
      }
    }
  },
  "splashText": {
    "id": "splashText",
    "color": {
      "neutral": {
        "text": {
          "regular": {
            "default": "#ffff00"
          }
        }
      }
    }
  },
  "example": {
    "id": "example",
    "sound": {
      "neutral": {
        "reject": "note.bass",
        "press": "random.click",
        "contract": "random.click",
        "expand": "random.click",
        "toggle": "random.click",
        "lift": "random.click",
        "click": "random.click"
      },
      "primary": {
        "press": "random.click"
      }
    },
    "color": {
      "neutral": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red",
          "disabled": "red"
        },
        "text": {
          "dimmer": {
            "default": "red",
            "disabled": "red"
          },
          "dimmest": {
            "default": "red"
          },
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "shadow": {
          "default": "red",
          "disabled": "red"
        },
        "dropShadow": {
          "default": "red"
        },
        "icon": {
          "regular": {
            "default": "red",
            "disabled": "red"
          },
          "dimmer": {
            "default": "red"
          },
          "dimmest": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "caret": {
          "regular": {
            "default": "red"
          }
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        },
        "bevel": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        },
        "outline": {
          "default": "red"
        },
        "highlight": {
          "default": "transparent",
          "hovered": "red"
        },
        "overlay": {
          "default": "red"
        }
      },
      "neutral20": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "shadow": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "icon": {
          "regular": {
            "default": "red"
          }
        },
        "outline": {
          "default": "red"
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        }
      },
      "neutral50": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "border": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "overlay": {
          "default": "red"
        }
      },
      "neutral60": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "border": {
          "dimmest": {
            "default": "red"
          }
        },
        "text": {
          "regular": {
            "default": "red"
          }
        }
      },
      "neutral80": {
        "background": {
          "default": "red",
          "hovered": "red",
          "selected": "red",
          "pressed": "red"
        },
        "shadow": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          },
          "dimmer": {
            "default": "red"
          },
          "dimmest": {
            "default": "red"
          }
        },
        "caret": {
          "regular": {
            "default": "red"
          }
        },
        "bevel": {
          "default": {
            "top": "red",
            "bottom": "red"
          },
          "hovered": {
            "top": "red",
            "bottom": "red"
          },
          "pressed": {
            "top": "red",
            "bottom": "red"
          },
          "selected": {
            "top": "red",
            "bottom": "red"
          }
        }
      },
      "neutral100": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          },
          "dimmer": {
            "default": "red"
          },
          "dimmest": {
            "default": "red"
          }
        }
      },
      "primary": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "shadow": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "icon": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        }
      },
      "primaryTint": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "secondary": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "icon": {
          "regular": {
            "default": "red"
          }
        },
        "shadow": {
          "default": "red"
        },
        "border": {
          "regular": {
            "default": "red"
          }
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        }
      },
      "success": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        }
      },
      "successTint": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "informative": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "informativeTint": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "destructive": {
        "background": {
          "default": "red",
          "hovered": "red",
          "pressed": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "icon": {
          "regular": {
            "default": "red"
          }
        },
        "shadow": {
          "default": "red"
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        }
      },
      "destructiveTint": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "notice": {
        "background": {
          "default": "red"
        }
      },
      "noticeTint": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red"
          }
        }
      },
      "paper": {
        "background": {
          "default": "red"
        },
        "text": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "icon": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "border": {
          "regular": {
            "default": "red",
            "disabled": "red"
          }
        },
        "caret": {
          "regular": {
            "default": "red"
          }
        },
        "specular": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        },
        "bevel": {
          "default": {
            "top": "red",
            "bottom": "red"
          }
        },
        "outline": {
          "default": "red"
        },
        "highlight": {
          "default": "transparent",
          "hovered": "red"
        }
      }
    },
    "component": {
      "panel": {
        "neutral": {
          "main": {
            "default": {
              "borderImageSlice": "27 27 27 26 fill",
              "borderImageWidth": "4rem",
              "borderImageSource": "panel"
            },
            "hovered": {
              "borderImageSlice": "27 27 27 26 fill",
              "borderImageWidth": "4rem",
              "borderImageSource": "panel"
            }
          }
        }
      },
      "pressable": {
        "primary": {
          "main": {
            "default": {
              "borderImageSlice": "62 62 62 62 fill",
              "borderImageWidth": "15",
              "borderImageSource": "pressablePrimaryDefault"
            },
            "hovered": {
              "borderImageSlice": "62 62 62 62 fill",
              "borderImageWidth": "15",
              "borderImageSource": "pressablePrimaryHovered"
            },
            "pressed": {
              "borderImageSlice": "62 62 62 62 fill",
              "borderImageWidth": "15",
              "borderImageSource": "pressablePrimaryPressed"
            },
            "disabled": {
              "borderImageSlice": "62 62 62 62 fill",
              "borderImageWidth": "15",
              "borderImageSource": "pressablePrimaryDisabled"
            },
            "focused": {
              "borderImageSlice": "62 62 62 62 fill",
              "borderImageWidth": "15",
              "borderImageSource": "pressablePrimaryFocused"
            }
          }
        }
      }
    }
  }
} as const;
