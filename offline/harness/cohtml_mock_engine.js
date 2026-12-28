/**
 * Official Bedrock 1.26.71 Cohtml / Ore UI Offline Mock Engine
 *
 * Implements:
 *   1. 9-protocol URL scheme interception (ui://, pack://, id://, qr://, profile-img://,
 *      structure://, minimap://, geo-item://, paperdoll://) across IMG, LINK, CSS, fetch, XHR.
 *   2. Synchronous /api/lang/<locale>.json dictionary boot loader for frame-1 translation.
 *   3. Full window.engine event bus (on/off/trigger/call/whenReady/registerBindingAttribute)
 *      handling core:router:*, facet:request/discard, query:subscribe/unsubscribe.
 *   4. window.__commands__ Proxy with interactive handlers + zero-crash fallback.
 *   5. Resilient recursive Proxy fallbacks for unpopulated facets/queries.
 *   6. Lightweight Cohtml data-bind-* DOM + Shadow DOM runtime for gameplay-solid.html.
 *   7. Live Workbench postMessage bridge (navigate, setLocale, setGuiScale, setInputMethod, setAnimations).
 */
(function (global) {
  "use strict";

  const CFG = Object.assign(
    {
      entry: "index.html",
      route: null,
      locale: "zh_CN",
      guiScale: 2,
      inputMethod: 2,
      animations: true,
      inGame: false,
      preset: "default",
    },
    global.__OREUI_OFFLINE_CONFIG__ || {}
  );

  // =========================================================================
  // 1. 9-Protocol URL Rewriting
  // =========================================================================
  const SCHEME_RE = /^(ui|pack|id|qr|profile-img|structure|minimap|geo-item|paperdoll):\/\/(.*)$/i;
  const CSS_URL_SCHEME_RE = /url\(\s*(["']?)(ui|pack|id|qr|profile-img|structure|minimap|geo-item|paperdoll):\/\/([^"')]+)\1\s*\)/gi;

  function rewriteOreUiUrl(raw) {
    if (typeof raw !== "string" || !raw) return raw;
    const trimmed = raw.trim();
    const m = SCHEME_RE.exec(trimmed);
    if (!m) return raw;
    const scheme = m[1].toLowerCase();
    const rest = m[2].replace(/^\/+/, "");
    if (scheme === "ui") {
      if (rest.startsWith("hbui/")) return "/" + rest;
      return "/ui/" + rest;
    }
    return "/" + scheme + "/" + rest;
  }

  const INVALID_CSS_URL_RE = /url\(\s*(["']?)(?:undefined|null|)\1\s*\)/gi;

  function rewriteCssValue(val) {
    if (typeof val !== "string" || !val) return val;
    let out = val;
    // Cohtml silently ignores url(undefined)/url(null) (e.g. X1.Empty placeholder slots in ScreenshotShowcase);
    // Chromium fires HTTP 404 /harness/undefined unless sanitized to `none`.
    if (INVALID_CSS_URL_RE.test(out)) {
      INVALID_CSS_URL_RE.lastIndex = 0;
      out = out.replace(INVALID_CSS_URL_RE, "none");
    }
    if (out.indexOf("://") === -1) return out;
    return out.replace(CSS_URL_SCHEME_RE, function (_all, q, scheme, rest) {
      const rewritten = rewriteOreUiUrl(scheme + "://" + rest);
      const quote = q || '"';
      return "url(" + quote + rewritten + quote + ")";
    });
  }

  // Patch HTMLImageElement.prototype.src
  try {
    const imgSrcDesc = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, "src");
    if (imgSrcDesc && imgSrcDesc.set && imgSrcDesc.get) {
      Object.defineProperty(HTMLImageElement.prototype, "src", {
        configurable: true,
        enumerable: true,
        get: function () {
          return imgSrcDesc.get.call(this);
        },
        set: function (v) {
          return imgSrcDesc.set.call(this, rewriteOreUiUrl(String(v)));
        },
      });
    }
  } catch (_e) {}

  // Patch HTMLLinkElement.prototype.href (needed for DDUI pack://styling/data-driven-style.css)
  try {
    const linkHrefDesc = Object.getOwnPropertyDescriptor(HTMLLinkElement.prototype, "href");
    if (linkHrefDesc && linkHrefDesc.set && linkHrefDesc.get) {
      Object.defineProperty(HTMLLinkElement.prototype, "href", {
        configurable: true,
        enumerable: true,
        get: function () {
          return linkHrefDesc.get.call(this);
        },
        set: function (v) {
          return linkHrefDesc.set.call(this, rewriteOreUiUrl(String(v)));
        },
      });
    }
  } catch (_e) {}

  // Patch Element.prototype.setAttribute
  const origSetAttribute = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (name, value) {
    if (typeof value === "string" && value.indexOf("://") !== -1) {
      const lower = String(name).toLowerCase();
      if (lower === "src" || lower === "href") {
        value = rewriteOreUiUrl(value);
      } else if (lower === "style") {
        value = rewriteCssValue(value);
      }
    }
    return origSetAttribute.call(this, name, value);
  };

  // Patch CSSStyleDeclaration setters (works even on Blink C++ named-property interceptors!)
  try {
    const origSetProperty = CSSStyleDeclaration.prototype.setProperty;
    const origGetPropertyValue = CSSStyleDeclaration.prototype.getPropertyValue;
    CSSStyleDeclaration.prototype.setProperty = function (prop, val, priority) {
      return origSetProperty.call(this, prop, rewriteCssValue(val), priority);
    };
    const camelToKebab = {
      backgroundImage: "background-image",
      background: "background",
      borderImageSource: "border-image-source",
      borderImage: "border-image",
      maskImage: "mask-image",
      webkitMaskImage: "-webkit-mask-image",
    };
    Object.keys(camelToKebab).forEach(function (camel) {
      const kebab = camelToKebab[camel];
      const existing = Object.getOwnPropertyDescriptor(CSSStyleDeclaration.prototype, camel);
      if (existing && existing.set && existing.get && existing.configurable) {
        Object.defineProperty(CSSStyleDeclaration.prototype, camel, {
          configurable: true,
          enumerable: existing.enumerable,
          get: function () {
            return existing.get.call(this);
          },
          set: function (v) {
            return existing.set.call(this, rewriteCssValue(v));
          },
        });
      } else if (!existing || existing.configurable) {
        Object.defineProperty(CSSStyleDeclaration.prototype, camel, {
          configurable: true,
          enumerable: true,
          get: function () {
            return origGetPropertyValue.call(this, kebab);
          },
          set: function (v) {
            if (v == null || v === "") {
              this.removeProperty(kebab);
            } else {
              origSetProperty.call(this, kebab, rewriteCssValue(String(v)));
            }
          },
        });
      }
    });
    const cssTextDesc = Object.getOwnPropertyDescriptor(CSSStyleDeclaration.prototype, "cssText");
    if (cssTextDesc && cssTextDesc.set && cssTextDesc.get && cssTextDesc.configurable) {
      Object.defineProperty(CSSStyleDeclaration.prototype, "cssText", {
        configurable: true,
        enumerable: cssTextDesc.enumerable,
        get: function () {
          return cssTextDesc.get.call(this);
        },
        set: function (v) {
          return cssTextDesc.set.call(this, rewriteCssValue(String(v)));
        },
      });
    }
    // Polyfill Coherent Gameface / Cohtml numeric unit shorthands (topPX, heightPX, bottomPX, widthPX, leftPX, rightPX, etc.)
    // Without this, official hbui MouseScrollbar / TouchScrollbar / FloatingFocusIndicator thumb heights are silently dropped in Chromium!
    const cohtmlPxMap = {
      topPX: "top",
      rightPX: "right",
      bottomPX: "bottom",
      leftPX: "left",
      widthPX: "width",
      heightPX: "height",
      minWidthPX: "min-width",
      minHeightPX: "min-height",
      maxWidthPX: "max-width",
      maxHeightPX: "max-height",
      marginTopPX: "margin-top",
      marginRightPX: "margin-right",
      marginBottomPX: "margin-bottom",
      marginLeftPX: "margin-left",
      paddingTopPX: "padding-top",
      paddingRightPX: "padding-right",
      paddingBottomPX: "padding-bottom",
      paddingLeftPX: "padding-left",
      fontSizePX: "font-size",
    };
    Object.keys(cohtmlPxMap).forEach(function (prop) {
      const kebab = cohtmlPxMap[prop];
      if (!Object.getOwnPropertyDescriptor(CSSStyleDeclaration.prototype, prop)) {
        Object.defineProperty(CSSStyleDeclaration.prototype, prop, {
          configurable: true,
          enumerable: false,
          get: function () {
            const raw = origGetPropertyValue.call(this, kebab);
            const n = parseFloat(raw);
            return Number.isFinite(n) ? n : 0;
          },
          set: function (v) {
            if (v == null || v === "") {
              this.removeProperty(kebab);
            } else {
              const num = Number(v);
              origSetProperty.call(this, kebab, Number.isFinite(num) ? num + "px" : String(v));
            }
          },
        });
      }
    });
  } catch (_e) {}

  // Suppress Chromium native OS scrollbars inside all SolidJS open ShadowRoots (matching Cohtml UA)
  try {
    const origAttachShadow = Element.prototype.attachShadow;
    if (typeof origAttachShadow === "function") {
      Element.prototype.attachShadow = function (init) {
        const sr = origAttachShadow.call(this, init);
        try {
          const st = document.createElement("style");
          st.textContent =
            "*,*::before,*::after,:host{scrollbar-width:none!important;}" +
            "*::-webkit-scrollbar,:host::-webkit-scrollbar{display:none!important;width:0!important;height:0!important;}";
          sr.appendChild(st);
        } catch (_ignored) {}
        return sr;
      };
    }
  } catch (_e) {}

  // Patch window.fetch
  if (typeof global.fetch === "function") {
    const origFetch = global.fetch.bind(global);
    global.fetch = function (input, init) {
      if (typeof input === "string") {
        input = rewriteOreUiUrl(input);
      } else if (input && typeof input.url === "string" && SCHEME_RE.test(input.url)) {
        input = new Request(rewriteOreUiUrl(input.url), input);
      }
      return origFetch(input, init);
    };
  }

  // Patch XMLHttpRequest.prototype.open
  if (typeof global.XMLHttpRequest === "function") {
    const origXhrOpen = XMLHttpRequest.prototype.open;
    XMLHttpRequest.prototype.open = function (method, url) {
      const args = Array.prototype.slice.call(arguments);
      if (typeof url === "string") {
        args[1] = rewriteOreUiUrl(url);
      }
      return origXhrOpen.apply(this, args);
    };
  }

  // =========================================================================
  // 2. Synchronous Localization Loader (/api/lang/<locale>.json)
  // =========================================================================
  let langDict = {};
  let currentLocale = CFG.locale || "zh_CN";

  function loadLangSync(locale) {
    const loc = String(locale || "zh_CN").replace("-", "_");
    currentLocale = loc;
    try {
      const xhr = new XMLHttpRequest();
      xhr.open("GET", "/api/lang/" + encodeURIComponent(loc) + ".json", false);
      xhr.send(null);
      if (xhr.status >= 200 && xhr.status < 300 && xhr.responseText) {
        langDict = JSON.parse(xhr.responseText);
        return;
      }
    } catch (_e) {}
    langDict = {};
  }

  loadLangSync(currentLocale);

  const MISSING_MOJANG_LANG_FALLBACKS = {
    "hbui.Realms.RealmsHub.invite.Header": { zh: "邀请好友", en: "Invite Friends" },
    "Realms.RealmsHub.invite.Header": { zh: "邀请好友", en: "Invite Friends" },
  };

  function translateKey(key, params) {
    if (typeof key !== "string" || !key) return "";
    let val = langDict[key];
    if (val === undefined && key.startsWith("hbui.")) {
      val = langDict[key.slice(5)];
    }
    if (val === undefined && key in MISSING_MOJANG_LANG_FALLBACKS) {
      const entry = MISSING_MOJANG_LANG_FALLBACKS[key];
      val = currentLocale.toLowerCase().startsWith("zh") ? entry.zh : entry.en;
    }
    if (val === undefined) {
      val = key;
    }
    if (Array.isArray(params) && params.length > 0) {
      // Positional %1$s / %1$d / %1
      val = val.replace(/%(\d+)(?:\$[sd])?/g, function (match, idxStr) {
        const i = parseInt(idxStr, 10) - 1;
        return i >= 0 && i < params.length ? String(params[i]) : match;
      });
      // Sequential %s / %d
      let seq = 0;
      val = val.replace(/%[sd]/g, function (match) {
        return seq < params.length ? String(params[seq++]) : match;
      });
    }
    return val;
  }

  function formatDateValue(ts) {
    if (!ts) return "";
    const ms = ts < 1e12 ? ts * 1000 : ts;
    try {
      const locTag = currentLocale.replace("_", "-");
      return new Intl.DateTimeFormat(locTag, {
        year: "numeric",
        month: "short",
        day: "numeric",
      }).format(new Date(ms));
    } catch (_e) {
      return new Date(ms).toISOString().slice(0, 10);
    }
  }

  function formatHowLongAgo(ts) {
    const now = Math.floor(Date.now() / 1000);
    const sec = Math.max(0, now - (ts > 1e12 ? Math.floor(ts / 1000) : Number(ts || now)));
    const isZh = currentLocale.toLowerCase().startsWith("zh");
    if (sec < 120) return isZh ? "刚刚" : "Just now";
    if (sec < 3600) {
      const m = Math.floor(sec / 60);
      return isZh ? m + " 分钟前" : m + " minutes ago";
    }
    if (sec < 86400) {
      const h = Math.floor(sec / 3600);
      return isZh ? h + " 小时前" : h + " hours ago";
    }
    const d = Math.floor(sec / 86400);
    if (d <= 7) return isZh ? d + " 天前" : d + " days ago";
    return formatDateValue(ts);
  }

  // =========================================================================
  // 3. Mock State Initialization & Resilient Proxy Helpers
  // =========================================================================
  const state = global.__OREUI_MOCK_DATA__.createMockState(CFG);

  // Method name heuristic for resilient Proxy fallback (strict camelCase verb or exact verb)
  const FN_NAME_RE = /^(?:(?:on|set|get|clear|reset|load|save|close|open|start|stop|fire|report|record|send|dispatch|subscribe|unsubscribe|update|delete|add|remove|create|cancel|retry|refresh|select|toggle|navigate|try|queue|discard|apply|activate|deactivate|continue|change|import|export|duplicate|sync|fetch|check|validate|submit|accept|decline|join|leave|invite|kick|ban|mute|unmute|search|filter|sort|play|pause|resume|run|exec|invoke|perform|pull|handle|register|unregister|notify|request|acknowledge|dismiss|mark|copy|paste|undo|redo|zoom|focus|blur|scroll|bind|unbind|unlock|track|untrack|block|unblock|favorite|unfavorite|rename|restore|reconcile|prepare|fulfill|purchase|convert|equip|refetch|abort|flush|attach|detach|init|end|skip|claim|redeem|post|like|unlike)[A-Z]|show(?:Modal|SignInModal|PremiumNetworkUpsellModal|XboxProfileCard)|(?:run|clear|reset|close|open|play|pause|resume|bind|save|load|search|init|end|delete|confirm|purchase|reconcile|flush|reload)$)/;
  const STATE_PROP_OVERRIDE_RE = /^(?:load|save|duplicate|sync|upload|apply|refresh|clear|create|delete|join|fetch|export|import|download|start|report|search)(?:[A-Z][a-zA-Z0-9]*)?(?:TaskState|Error|Result|Results|Progress|Status|Area|Reason|Message|Count|Xuids|Options|Bytes)$/;

  function isLikelyMethodName(prop) {
    if (typeof prop !== "string" || !prop) return false;
    if (!FN_NAME_RE.test(prop)) return false;
    // clear* / reset* / set* / get* / discard* / saveDirty* are always functions even if ending in State/Status/Error/Result/Options
    if (/^(?:clear|reset|set|get|discard|toggle|update|fire|record|send|queue|check|validate|submit|accept|decline|change|continue|activate|deactivate)[A-Z]/.test(prop)) {
      return true;
    }
    if (STATE_PROP_OVERRIDE_RE.test(prop)) return false;
    return true;
  }

  const ARRAY_NOOPS = {
    map: function () { return []; },
    filter: function () { return []; },
    forEach: function () {},
    reduce: function (_fn, init) { return init; },
    find: function () { return undefined; },
    findIndex: function () { return -1; },
    some: function () { return false; },
    every: function () { return true; },
    slice: function () { return []; },
    includes: function () { return false; },
    indexOf: function () { return -1; },
    concat: function () { return []; },
    flat: function () { return []; },
    join: function () { return ""; },
    sort: function () { return []; },
  };

  const STRING_NOOPS = {
    startsWith: function () { return false; },
    endsWith: function () { return false; },
    toLowerCase: function () { return ""; },
    toUpperCase: function () { return ""; },
    trim: function () { return ""; },
    split: function () { return []; },
    replace: function () { return ""; },
    substring: function () { return ""; },
  };

  const AUDIT_SCHEMA =
    typeof global.location !== "undefined" &&
    typeof global.location.search === "string" &&
    global.location.search.indexOf("auditSchema=1") !== -1;

  const AUDIT_IGNORED_PROPS = new Set([
    "then", "__esModule", "$$typeof", "toJSON", "constructor", "prototype",
    "__proto__", "valueOf", "toString", "hasOwnProperty", "isPrototypeOf",
    "propertyIsEnumerable", "toLocaleString", "__raw__", "length",
    "_isMock", "inspect", "nodeType", "tagName", "observe",
  ]);

  const schemaAudit = {
    missingFacets: new Set(),
    missingFields: Object.create(null),
    undefinedFields: Object.create(null),
    missingCommands: new Set(),
  };

  function recordMissingField(path) {
    if (!AUDIT_SCHEMA || !path) return;
    schemaAudit.missingFields[path] = (schemaAudit.missingFields[path] || 0) + 1;
  }

  function recordUndefinedField(path) {
    if (!AUDIT_SCHEMA || !path) return;
    schemaAudit.undefinedFields[path] = (schemaAudit.undefinedFields[path] || 0) + 1;
  }

  function makeFallbackProxy(label, depth) {
    const d = depth || 0;
    if (AUDIT_SCHEMA && d === 0 && label) {
      schemaAudit.missingFacets.add(label);
    }
    const base = {};
    if (d > 5) return base;
    return new Proxy(base, {
      get: function (target, prop) {
        if (prop in target) return target[prop];
        if (typeof prop === "symbol") {
          if (prop === Symbol.toPrimitive) return function () { return ""; };
          if (prop === Symbol.iterator) return function () { return [][Symbol.iterator](); };
          return undefined;
        }
        if (prop === "then" || prop === "__esModule" || prop === "$$typeof" || prop === "toJSON") {
          return undefined;
        }
        if (AUDIT_SCHEMA && !AUDIT_IGNORED_PROPS.has(prop) && !(prop in ARRAY_NOOPS) && !(prop in STRING_NOOPS)) {
          recordMissingField(label + "." + prop);
        }
        if (prop === "length") return 0;
        if (prop === "toString" || prop === "valueOf") return function () { return ""; };
        if (prop in ARRAY_NOOPS) return ARRAY_NOOPS[prop];
        if (prop in STRING_NOOPS) return STRING_NOOPS[prop];
        if (isLikelyMethodName(prop)) {
          return function () { return undefined; };
        }
        if (prop.startsWith("is") || prop.startsWith("has") || prop.startsWith("can") || prop.startsWith("should") || prop.startsWith("show")) {
          return false;
        }
        if (prop.endsWith("List") || prop.endsWith("Items") || prop.endsWith("Worlds") || prop.endsWith("Realms") || prop.endsWith("Packs") || prop.endsWith("Friends") || prop.endsWith("Members") || prop.endsWith("Messages") || prop.endsWith("Flags") || prop.endsWith("Entries") || prop.endsWith("Tabs") || prop.endsWith("Options") || prop.endsWith("Reasons") || prop.endsWith("Settings")) {
          return [];
        }
        if (prop === "result" || prop.endsWith("Result") || prop === "error" || prop.endsWith("Error")) return null;
        if (prop.endsWith("Count") || prop.endsWith("Index") || prop.endsWith("Size") || prop.endsWith("State") || prop.endsWith("Status")) {
          return 0;
        }
        if (prop.endsWith("Name") || prop.endsWith("Title") || prop.endsWith("Text") || prop.endsWith("Id") || prop.endsWith("Path") || prop.endsWith("Url") || prop.endsWith("Label") || prop.endsWith("Description")) {
          return "";
        }
        return makeFallbackProxy(label + "." + prop, d + 1);
      },
      set: function (target, prop, value) {
        target[prop] = value;
        return true;
      },
    });
  }

  // Deep-reactive wrapper for populated Facets so:
  //   1. Nested property writes (e.g. worldEditor.worldData.general.gameMode = 1,
  //      cheats.tickSpeed = "3", resourcePacks.sharedPacksEnabled = true) mutate
  //      the underlying state AND automatically schedule `facet:updated:<name>`.
  //   2. Mutating facet methods (loadWorld, activatePack, deactivatePack, etc.)
  //      and array mutations automatically schedule `facet:updated:<name>`.
  //   3. Missing optional properties safely degrade without TypeError crashes.
  const pendingFacetPushes = new Set();
  let facetPushScheduled = false;

  function scheduleFacetPush(facetName) {
    if (!facetName) return;
    pendingFacetPushes.add(facetName);
    if (facetPushScheduled) return;
    facetPushScheduled = true;
    queueMicrotask(function () {
      facetPushScheduled = false;
      const toPush = Array.from(pendingFacetPushes);
      pendingFacetPushes.clear();
      toPush.forEach(function (name) {
        if (name === "vanilla.worldEditor" && typeof state.syncActiveWorldToList === "function") {
          state.syncActiveWorldToList();
          pushQueryUpdates("vanilla.menus.localWorldListQuery");
          pushQueryUpdates("vanilla.menus.localWorldQuery");
        }
        pushFacetUpdate(name);
      });
    });
  }

  const ARRAY_MUTATORS = new Set(["push", "pop", "shift", "unshift", "splice", "sort", "reverse", "fill", "copyWithin"]);

  function deepReactiveWrap(obj, facetName, depth, snapshotCache, pathPrefix) {
    const d = depth || 0;
    if (!obj || typeof obj !== "object" || d > 10) return obj;
    const cache = snapshotCache || new WeakMap();
    if (cache.has(obj)) return cache.get(obj);
    const isArr = Array.isArray(obj);
    const curPath = pathPrefix || facetName || "";
    const proxy = new Proxy(obj, {
      get: function (target, prop, receiver) {
        if (typeof prop === "symbol") {
          return Reflect.get(target, prop, receiver);
        }
        if (prop === "__raw__") return target;
        if (prop in target) {
          const val = target[prop];
          if (AUDIT_SCHEMA && val === undefined && !isArr && !AUDIT_IGNORED_PROPS.has(prop)) {
            recordUndefinedField(curPath + "." + prop);
          }
          if (typeof val === "function") {
            if (isArr && ARRAY_MUTATORS.has(prop)) {
              return function () {
                const res = val.apply(target, arguments);
                scheduleFacetPush(facetName);
                return res;
              };
            }
            if (isArr) {
              return val.bind(receiver);
            }
            return function () {
              return val.apply(receiver, arguments);
            };
          }
          if (val && typeof val === "object") {
            const childPath = isArr ? curPath + "[]" : curPath + "." + prop;
            return deepReactiveWrap(val, facetName, d + 1, cache, childPath);
          }
          return val;
        }
        if (isArr) return Reflect.get(target, prop, receiver);
        if (prop === "then" || prop === "__esModule" || prop === "$$typeof" || prop === "toJSON") {
          return undefined;
        }
        if (AUDIT_SCHEMA && !AUDIT_IGNORED_PROPS.has(prop)) {
          recordMissingField(curPath + "." + prop);
        }
        if (isLikelyMethodName(prop)) {
          return function () {
            return undefined;
          };
        }
        if (prop === "result" || prop.endsWith("Result") || prop === "error" || prop.endsWith("Error")) return null;
        if (prop.startsWith("is") || prop.startsWith("has") || prop.startsWith("can") || prop.startsWith("should")) {
          return false;
        }
        if (prop.endsWith("List") || prop.endsWith("Items") || prop.endsWith("Packs") || prop.endsWith("Reasons") || prop.endsWith("Flags")) {
          return [];
        }
        return undefined;
      },
      set: function (target, prop, value) {
        const prev = target[prop];
        const unwrapped = value && typeof value === "object" && value.__raw__ ? value.__raw__ : value;
        target[prop] = unwrapped;
        if (prev !== unwrapped) {
          scheduleFacetPush(facetName);
        }
        return true;
      },
      deleteProperty: function (target, prop) {
        const ok = delete target[prop];
        if (ok) scheduleFacetPush(facetName);
        return ok;
      },
    });
    cache.set(obj, proxy);
    return proxy;
  }

  function softWrap(obj, label) {
    return deepReactiveWrap(obj, label, 0, new WeakMap(), label);
  }

  function auditReadonlyWrap(obj, pathPrefix, depth, seen) {
    const d = depth || 0;
    if (!AUDIT_SCHEMA || !obj || typeof obj !== "object" || d > 8) return obj;
    const cache = seen || new WeakMap();
    if (cache.has(obj)) return cache.get(obj);
    const isArr = Array.isArray(obj);
    const proxy = new Proxy(obj, {
      get: function (target, prop, receiver) {
        if (typeof prop === "symbol") return Reflect.get(target, prop, receiver);
        if (prop === "__raw__") return target;
        if (prop in target) {
          const val = target[prop];
          if (val === undefined && !isArr && !AUDIT_IGNORED_PROPS.has(prop)) {
            recordUndefinedField(pathPrefix + "." + prop);
          }
          if (typeof val === "function") return val.bind(target);
          if (val && typeof val === "object") {
            const childPath = isArr ? pathPrefix + "[]" : pathPrefix + "." + prop;
            return auditReadonlyWrap(val, childPath, d + 1, cache);
          }
          return val;
        }
        if (isArr) return Reflect.get(target, prop, receiver);
        if (!AUDIT_IGNORED_PROPS.has(prop)) {
          recordMissingField(pathPrefix + "." + prop);
        }
        return undefined;
      },
    });
    cache.set(obj, proxy);
    return proxy;
  }

  // =========================================================================
  // 4. Router History State
  // =========================================================================
  function defaultRouteForEntry(entry) {
    switch (entry) {
      case "gameplay.html":
        return "/gameplay/death";
      case "gameplay-solid.html":
        return "/gameplay/block-actors/chest";
      case "gameplay-react.html":
        return "/gameplay/inventory";
      case "editor-menu.html":
        return "/editor-menu/play/projects";
      case "editor-project.html":
        return "/editor";
      default:
        return "/play/all";
    }
  }

  function parseRouteEntry(raw) {
    if (raw && typeof raw === "object") {
      return {
        pathname: raw.pathname || "/",
        search: raw.search || "",
        hash: raw.hash || "",
        state: raw.state || "",
      };
    }
    const str = String(raw || "/");
    let path = str;
    let hash = "";
    let search = "";
    const hashIdx = path.indexOf("#");
    if (hashIdx !== -1) {
      hash = path.slice(hashIdx);
      path = path.slice(0, hashIdx);
    }
    const qIdx = path.indexOf("?");
    if (qIdx !== -1) {
      search = path.slice(qIdx);
      path = path.slice(0, qIdx);
    }
    if (!path.startsWith("/")) path = "/" + path;
    return { pathname: path, search: search, hash: hash, state: "" };
  }

  // Build a logical Bedrock parent breadcrumb stack so clicking `<` Back ALWAYS returns cleanly
  function buildBreadcrumbHistory(routeStr, entry) {
    const parsed = normalizePushedRoute(routeStr);
    const p = parsed.pathname;
    if (entry !== "index.html") {
      return [parsed];
    }
    if (p === "/main-menu" || p === "/" || p === "/idle-route") {
      return [parsed];
    }
    if (p.startsWith("/edit-world/") || p.startsWith("/create-new-world") || p.startsWith("/start-from-template") || p.startsWith("/edit-world-thumbnail/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/play/all"), parsed];
    }
    if (p.startsWith("/manifest-validation/") || p.startsWith("/pack-settings/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/play/all"), parseRouteEntry("/edit-world/world-1/resource-packs/active"), parsed];
    }
    if (p.startsWith("/realms-manifest-validation/") || p.startsWith("/realms-pack-settings/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/play/realms"), parseRouteEntry("/edit-realm-world/realm-1/resource-packs/active"), parsed];
    }
    if (p.startsWith("/storage-manifest-validation/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/oreui-settings/storage"), parseRouteEntry("/storage/list/resourcePacks"), parsed];
    }
    if (p.startsWith("/storage/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/oreui-settings/storage"), parsed];
    }
    if (p === "/oreui-settings/gamma") {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/oreui-settings/video"), parsed];
    }
    if (p.startsWith("/realms-stories") || p.startsWith("/realms/") || p.startsWith("/edit-realm-world/") || p.startsWith("/realms-") || p.startsWith("/moderate-realms-feed")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/play/realms"), parsed];
    }
    if (p === "/add-friend" || p.startsWith("/play/servers/")) {
      return [parseRouteEntry("/main-menu"), parseRouteEntry("/play/all"), parsed];
    }
    return [parseRouteEntry("/main-menu"), parsed];
  }

  // Rewrite legacy JSON UI push paths that have a direct Ore UI equivalent
  function normalizePushedRoute(raw) {
    const parsed = parseRouteEntry(raw);
    const p = parsed.pathname;
    if (p === "/settings" || p === "/settings/default") {
      return parseRouteEntry("/oreui-settings/accessibility");
    }
    if (p === "/settings/storage") {
      return parseRouteEntry("/oreui-settings/storage");
    }
    if (p === "/profile" || p === "/profile/") {
      const m = /[?&]xuid=([^&]+)/.exec(parsed.search || "");
      const xuid = m ? decodeURIComponent(m[1]) : "2535412345678901";
      return parseRouteEntry("/profile/overview?xuid=" + encodeURIComponent(xuid));
    }
    if (/^\/profile\/\d+$/.test(p)) {
      const xuid = p.slice("/profile/".length);
      return parseRouteEntry("/profile/overview?xuid=" + encodeURIComponent(xuid));
    }
    if (p.startsWith("/profile/") && !/[?&]xuid=/.test(parsed.search || "")) {
      const sep = parsed.search ? "&" : "?";
      return parseRouteEntry(p + (parsed.search || "") + sep + "xuid=2535412345678901");
    }
    if (p === "/csb-pdp" || p === "/csb-pdp/") {
      return parseRouteEntry("/marketplace-pass-pdp");
    }
    if (p === "/realms-plus-pdp" || p === "/realms-plus-pdp/") {
      return parseRouteEntry("/realms-pdp");
    }
    if (p === "/editor-menu" || p === "/editor-menu/" || p === "/editor-menu/play" || p === "/editor-menu/play/") {
      return parseRouteEntry("/editor-menu/play/projects");
    }
    return parsed;
  }

  const NATIVE_BRIDGE_PREFIXES = [
    "/manifest-validation/",
    "/realms-manifest-validation/",
    "/storage-manifest-validation/",
    "/pack-settings/",
    "/realms-pack-settings/",
    "/marketplace",
    "/persona",
    "/realms-plan-picker",
    "/realms-slot-settings/",
    "/realms-replace-world",
    "/realms-permissions/",
    "/realms-stories-timeline-information",
    "/invite-screen-legacy",
    "/sign-in",
    "/update-version",
    "/win10-trial-conversion",
    "/realm/",
  ];

  function isNativeJsonUiBridgeRoute(pathname) {
    if (!pathname) return false;
    // Note: /realms-plan-picker-v1/v2 ARE registered in Ore UI, only bare /realms-plan-picker is legacy
    if (pathname.startsWith("/realms-plan-picker-")) return false;
    if (pathname.startsWith("/oreui-marketplace")) return false;
    if (pathname.startsWith("/marketplace-pass-pdp")) return false;
    for (let i = 0; i < NATIVE_BRIDGE_PREFIXES.length; i++) {
      const pref = NATIVE_BRIDGE_PREFIXES[i];
      if (pref.endsWith("/") ? pathname.startsWith(pref) : (pathname === pref || pathname.startsWith(pref + "/"))) {
        return true;
      }
    }
    return false;
  }

  function findPackById(packId) {
    const wp = state.facets && state.facets["vanilla.worldPackages"] && state.facets["vanilla.worldPackages"].worldPacksData;
    if (!wp) return null;
    const buckets = [
      { arr: wp.activeTexturePacks, typeZh: "资源包（当前世界已激活）", typeEn: "Resource Pack (Active)" },
      { arr: wp.availableTexturePacks, typeZh: "资源包（可用）", typeEn: "Resource Pack (Available)" },
      { arr: wp.globalTexturePacks, typeZh: "全局资源包", typeEn: "Global Resource Pack" },
      { arr: wp.realmsTexturePacks, typeZh: "Realms 资源包", typeEn: "Realms Resource Pack" },
      { arr: wp.activeBehaviorPacks, typeZh: "行为包（当前世界已激活）", typeEn: "Behavior Pack (Active)" },
      { arr: wp.availableBehaviorPacks, typeZh: "行为包（可用）", typeEn: "Behavior Pack (Available)" },
    ];
    for (let i = 0; i < buckets.length; i++) {
      const arr = buckets[i].arr || [];
      for (let j = 0; j < arr.length; j++) {
        const it = arr[j];
        if (it && (it.id === packId || it.contentId === packId)) {
          return Object.assign({}, it, { _typeZh: buckets[i].typeZh, _typeEn: buckets[i].typeEn });
        }
      }
    }
    return null;
  }

  function escHtml(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function updateNativeBridgeOverlay(entryObj) {
    if (typeof document === "undefined" || !document.body) return;
    const OVERLAY_ID = "oreui-native-jsonui-bridge-overlay";
    const existing = document.getElementById(OVERLAY_ID);
    const pathname = (entryObj && entryObj.pathname) || "";
    const search = (entryObj && entryObj.search) || "";

    if (!isNativeJsonUiBridgeRoute(pathname)) {
      if (existing) existing.remove();
      return;
    }

    const isZh = currentLocale.toLowerCase().startsWith("zh");
    const L = function (zh, en) { return isZh ? zh : en; };
    const isManifest =
      pathname.startsWith("/manifest-validation/") ||
      pathname.startsWith("/realms-manifest-validation/") ||
      pathname.startsWith("/storage-manifest-validation/");
    const isPackSettings =
      pathname.startsWith("/pack-settings/") ||
      pathname.startsWith("/realms-pack-settings/");

    const parts = pathname.split("/").filter(Boolean);
    const packId = decodeURIComponent(parts[parts.length - 1] || "");
    const pack = (isManifest || isPackSettings) ? findPackById(packId) : null;

    let title = L("原生 JSON UI 桥接页面", "Native JSON UI Bridge");
    let bodyHtml = "";

    if (isManifest) {
      title = L("技术详细信息", "Technical Details");
      const pName = (pack && pack.name) || packId || L("资源包", "Resource Pack");
      const pDesc = (pack && pack.description) || L("国际基岩版 1.26.71 清单校验信息（离线模拟）。", "Bedrock 1.26.71 manifest validation details (offline mock).");
      const pType = pack ? (isZh ? pack._typeZh : pack._typeEn) : L("资源包", "Resource Pack");
      const pSize = (pack && pack.size) || "12.4 MB";
      const pImg = rewriteOreUiUrl((pack && (pack.imagePath || pack.image)) || "id://rp-1");
      const isBehavior = pack && pack._typeEn && pack._typeEn.indexOf("Behavior") !== -1;
      const uuidHex = ("f47ac10b-58cc-4372-a567-" + (packId || "0e02b2c3d479").replace(/[^a-f0-9]/gi, "").padEnd(12, "0").slice(0, 12)).toLowerCase();

      bodyHtml =
        '<div style="display:flex;flex-direction:row;gap:16px;align-items:center;background:#48494a;border:2px solid #1e1e1f;padding:14px 16px;margin-bottom:14px;">' +
          '<img src="' + escHtml(pImg) + '" alt="" style="width:64px;height:64px;object-fit:cover;border:2px solid #1e1e1f;image-rendering:pixelated;flex-shrink:0;" />' +
          '<div style="display:flex;flex-direction:column;min-width:0;flex:1;">' +
            '<div style="font-size:20px;font-weight:700;color:#ffffff;margin-bottom:4px;">' + escHtml(pName) + '</div>' +
            '<div style="font-size:13px;color:#d0d1d4;margin-bottom:8px;">' + escHtml(pDesc) + '</div>' +
            '<div style="display:flex;flex-direction:row;gap:8px;flex-wrap:wrap;font-size:12px;">' +
              '<span style="background:#3c8527;color:#ffffff;padding:3px 10px;border:1px solid #1e1e1f;">' + escHtml(L("✓ 清单校验通过 · 0 错误 · 0 警告", "✓ Manifest Valid · 0 Errors · 0 Warnings")) + '</span>' +
              '<span style="background:#313233;color:#d0d1d4;padding:3px 10px;border:1px solid #1e1e1f;">' + escHtml(pType) + '</span>' +
              '<span style="background:#313233;color:#d0d1d4;padding:3px 10px;border:1px solid #1e1e1f;">' + escHtml(pSize) + '</span>' +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div style="display:flex;flex-direction:column;background:#48494a;border:2px solid #1e1e1f;padding:14px 16px;margin-bottom:14px;">' +
          '<div style="font-size:15px;font-weight:700;color:#ffffff;margin-bottom:10px;border-bottom:2px solid #313233;padding-bottom:6px;">' + escHtml(L("Manifest 清单元数据 (manifest.json)", "Manifest Metadata (manifest.json)")) + '</div>' +
          '<div style="display:grid;grid-template-columns:180px 1fr;row-gap:7px;column-gap:12px;font-size:13px;">' +
            '<div style="color:#b1b2b5;">' + escHtml(L("内容 ID (Content ID)", "Content ID")) + '</div><div style="color:#ffffff;font-family:monospace;">' + escHtml(packId || "rp-ore-hd") + '</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("包 UUID", "Header UUID")) + '</div><div style="color:#ffffff;font-family:monospace;">' + escHtml(uuidHex) + '</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("清单格式版本", "Format Version")) + '</div><div style="color:#ffffff;">2</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("包版本", "Pack Version")) + '</div><div style="color:#ffffff;">1.26.71</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("最低引擎版本", "Min Engine Version")) + '</div><div style="color:#ffffff;">1.26.0</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("模块类型", "Module Type")) + '</div><div style="color:#ffffff;font-family:monospace;">' + (isBehavior ? "data / script" : "resources") + '</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("能力声明", "Capabilities")) + '</div><div style="color:#ffffff;font-family:monospace;">' + (isBehavior ? "script_eval" : "pbr, raytraced") + '</div>' +
            '<div style="color:#b1b2b5;">' + escHtml(L("依赖检查", "Dependencies")) + '</div><div style="color:#6cc349;">' + escHtml(L("全部依赖已满足，无缺失项", "All dependencies satisfied")) + '</div>' +
          '</div>' +
        '</div>' +
        '<div style="background:#242425;border:2px solid #1e1e1f;padding:10px 14px;font-size:12px;color:#b1b2b5;line-height:1.5;">' +
          escHtml(L("说明：在国际基岩版 1.26.71 客户端中，路由 " + pathname + " 由 C++ 切换至原生 JSON UI 界面（manifest_validation_screen.json）显示；此处由离线引擎无缝桥接呈现，点击左上角「<」或下方按钮可返回原 Ore UI 页面。", "Note: In Bedrock 1.26.71, route " + pathname + " hands off to legacy JSON UI (manifest_validation_screen.json). Click Back to return.")) +
        '</div>';
    } else if (isPackSettings) {
      title = L("包设置", "Pack Settings");
      const pName2 = (pack && pack.name) || packId || L("资源包", "Resource Pack");
      bodyHtml =
        '<div style="display:flex;flex-direction:column;background:#48494a;border:2px solid #1e1e1f;padding:16px;margin-bottom:16px;">' +
          '<div style="font-size:18px;font-weight:700;color:#ffffff;margin-bottom:8px;">' + escHtml(pName2) + '</div>' +
          '<div style="font-size:13px;color:#d0d1d4;margin-bottom:14px;">' + escHtml(L("子包分辨率档位（Subpack Tier）", "Subpack Resolution Tier")) + '</div>' +
          '<div style="display:flex;flex-direction:row;gap:8px;">' +
            '<button type="button" data-subpack="0" style="flex:1;padding:10px;background:#3c8527;color:#fff;border:2px solid #1e1e1f;font-size:14px;cursor:pointer;">' + escHtml(L("标准 (16×)", "Standard (16×)")) + '</button>' +
            '<button type="button" data-subpack="1" style="flex:1;padding:10px;background:#d0d1d4;color:#1e1e1f;border:2px solid #1e1e1f;font-size:14px;cursor:pointer;">' + escHtml(L("高清 (32×)", "HD (32×)")) + '</button>' +
            '<button type="button" data-subpack="2" style="flex:1;padding:10px;background:#d0d1d4;color:#1e1e1f;border:2px solid #1e1e1f;font-size:14px;cursor:pointer;">' + escHtml(L("极致 (64×)", "Ultra (64×)")) + '</button>' +
          '</div>' +
        '</div>';
    } else {
      bodyHtml =
        '<div style="display:flex;flex-direction:column;background:#48494a;border:2px solid #1e1e1f;padding:20px;margin-bottom:16px;">' +
          '<div style="font-size:18px;font-weight:700;color:#ffffff;margin-bottom:8px;">' + escHtml(L("此页面由原生 JSON UI 引擎接管", "Handled by Native JSON UI Engine")) + '</div>' +
          '<div style="font-size:13px;color:#d0d1d4;line-height:1.6;margin-bottom:12px;">' +
            escHtml(L("国际基岩版 1.26.71 在导航至路由 ", "In Bedrock 1.26.71, navigating to ")) +
            '<code style="background:#242425;color:#8cb3ff;padding:2px 6px;">' + escHtml(pathname + search) + '</code>' +
            escHtml(L(" 时，会由 C++ 路由器切出 Ore UI 并打开传统 JSON UI 界面（不属于 hbui React 路由表）。", " exits Cohtml Ore UI to a legacy native JSON UI screen.")) +
          '</div>' +
        '</div>';
    }

    const wrap = existing || document.createElement("div");
    wrap.id = OVERLAY_ID;
    wrap.setAttribute("style", "position:fixed;inset:0;z-index:99999;display:flex;flex-direction:column;background:#313233;color:#ffffff;font-family:'Noto Sans SC','Noto Sans',sans-serif;");
    wrap.innerHTML =
      '<div style="height:44px;background:#e6e8eb;border-bottom:2px solid #1e1e1f;display:flex;flex-direction:row;align-items:center;position:relative;flex-shrink:0;width:100%;">' +
        '<button type="button" data-testid="navigation-bar-layout-back-button" data-bridge-back="1" style="width:44px;height:44px;border:none;background:transparent;color:#1e1e1f;font-size:20px;font-weight:700;cursor:pointer;display:flex;flex-direction:row;align-items:center;justify-content:center;flex-shrink:0;">&lt;</button>' +
        '<div style="flex:1;display:flex;flex-direction:row;align-items:center;justify-content:center;font-size:17px;font-weight:700;color:#1e1e1f;padding-right:44px;">' + escHtml(title) + '</div>' +
      '</div>' +
      '<div style="flex:1;display:flex;flex-direction:column;overflow-y:auto;padding:18px 24px;max-width:860px;width:100%;margin:0 auto;box-sizing:border-box;">' +
        bodyHtml +
        '<div style="margin-top:14px;display:flex;flex-direction:row;justify-content:flex-end;">' +
          '<button type="button" data-bridge-back="1" style="padding:8px 28px;background:#d0d1d4;color:#1e1e1f;border:2px solid #1e1e1f;box-shadow:inset 0 -4px 0 #8c8d90,inset 0 2px 0 #ffffff;font-size:14px;font-weight:700;cursor:pointer;">' + escHtml(L("返回上一页", "Back")) + '</button>' +
        '</div>' +
      '</div>';

    if (!existing) document.body.appendChild(wrap);

    const backBtns = wrap.querySelectorAll('[data-bridge-back="1"]');
    for (let i = 0; i < backBtns.length; i++) {
      backBtns[i].addEventListener("click", function () {
        engine.trigger("core:router:back");
      });
    }
    const subBtns = wrap.querySelectorAll("[data-subpack]");
    for (let i = 0; i < subBtns.length; i++) {
      subBtns[i].addEventListener("click", function (ev) {
        const cur = ev.currentTarget;
        for (let j = 0; j < subBtns.length; j++) {
          subBtns[j].style.background = "#d0d1d4";
          subBtns[j].style.color = "#1e1e1f";
        }
        cur.style.background = "#3c8527";
        cur.style.color = "#ffffff";
      });
    }
  }

  const initialRoute = CFG.route || defaultRouteForEntry(CFG.entry);
  let routerHistory = buildBreadcrumbHistory(initialRoute, CFG.entry);
  let routerAction = "PUSH";

  if (CFG.entry === "gameplay-solid.html") {
    state.applySolidRouteContext(initialRoute);
  }

  // =========================================================================
  // 5. Event Bus & Facet/Query Subscription Registry (window.engine)
  // =========================================================================
  const listeners = new Map(); // eventName -> Set<fn>
  const activeFacets = new Set(); // facetName
  const activeQueries = new Map(); // subId -> { name, args }
  const customBindings = new Map(); // bindingName (without data-bind-) -> HandlerClass
  let isReady = true;

  function emitLocal(eventName) {
    const args = Array.prototype.slice.call(arguments, 1);
    const set = listeners.get(eventName);
    if (!set || set.size === 0) return;
    Array.from(set).forEach(function (fn) {
      try {
        fn.apply(null, args);
      } catch (err) {
        console.error("[OreUI MockEngine] Handler error for " + eventName + ":", err);
      }
    });
  }

  let suppressParentRouteReport = false;
  let lastIntentionalResetActionTs = 0;

  function emitRouterChanged() {
    lastIntentionalResetActionTs = Date.now();
    const top = routerHistory[routerHistory.length - 1];
    if (CFG.entry === "gameplay-solid.html" && top) {
      state.applySolidRouteContext(top.pathname);
      scheduleDataBindSync();
    }
    if (top && top.pathname) {
      const ewMatch = /^\/edit-world\/([^/?#]+)/.exec(top.pathname);
      if (ewMatch && state.facets && state.facets["vanilla.worldEditor"]) {
        const targetId = decodeURIComponent(ewMatch[1]);
        const we = state.facets["vanilla.worldEditor"];
        if (we.currentWorldId !== targetId && typeof we.loadWorld === "function") {
          we.loadWorld(targetId);
          scheduleFacetPush("vanilla.worldEditor");
        }
      }
    }
    emitLocal("core:router:changed", {
      length: routerHistory.length,
      action: routerAction,
      history: routerHistory.map(function (h) {
        return { pathname: h.pathname, search: h.search, hash: h.hash, state: h.state };
      }),
    });
    updateNativeBridgeOverlay(top);
    if (!suppressParentRouteReport && top && global.parent && global.parent !== global) {
      try {
        global.parent.postMessage(
          {
            type: "routeChanged",
            entry: CFG.entry,
            route: top.pathname + (top.search || "") + (top.hash || ""),
          },
          "*"
        );
      } catch (_e) {}
    }
  }

  function resolveFacetData(name) {
    if (name in state.core) return softWrap(state.core[name], name);
    if (name in state.facets) return softWrap(state.facets[name], name);
    if (name in state.queries) return softWrap(state.queries[name](), name);
    return makeFallbackProxy(name, 0);
  }

  function resolveQueryData(name, args) {
    if (name in state.core) {
      const copy = Object.assign({}, state.core[name]);
      return AUDIT_SCHEMA ? auditReadonlyWrap(copy, name, 0, new WeakMap()) : copy;
    }
    if (name in state.queries) {
      const res = state.queries[name].apply(null, args || []);
      const out = res !== undefined ? res : {};
      return AUDIT_SCHEMA && out && typeof out === "object" ? auditReadonlyWrap(out, name, 0, new WeakMap()) : out;
    }
    if (name in state.facets) return softWrap(state.facets[name], name);
    return makeFallbackProxy(name, 0);
  }

  function pushFacetUpdate(name) {
    if (activeFacets.has(name)) {
      emitLocal("facet:updated:" + name, resolveFacetData(name));
    }
  }

  function pushQueryUpdates(matchName, filterFn) {
    activeQueries.forEach(function (entry, subId) {
      if (entry.name === matchName && (!filterFn || filterFn(entry.args))) {
        emitLocal("query:updated/" + subId, resolveQueryData(entry.name, entry.args));
      }
    });
  }

  // Editor ServerUXEvents broadcaster triggered when editorScripting.sendLifecycleEvent() runs
  let editorUxEmitted = false;
  global.__OREUI_EMIT_EDITOR_UX__ = function () {
    if (editorUxEmitted) return;
    editorUxEmitted = true;
    setTimeout(function () {
      (state.editorUXEvents || []).forEach(function (evt) {
        emitLocal("Editor::ServerUXEvents", JSON.stringify(evt));
      });
    }, 30);
  };

  const engine = {
    on: function (eventName, handler) {
      if (typeof handler !== "function") return;
      let set = listeners.get(eventName);
      if (!set) {
        set = new Set();
        listeners.set(eventName, set);
      }
      set.add(handler);
      if (eventName === "Editor::ServerUXEvents" && Array.isArray(state.editorUXEvents) && state.editorUXEvents.length > 0) {
        setTimeout(function () {
          state.editorUXEvents.forEach(function (evt) {
            try {
              handler(JSON.stringify(evt));
            } catch (err) {
              console.error("[OreUI MockEngine] Editor::ServerUXEvents handler error:", err);
            }
          });
        }, 40);
      }
      if (eventName === "Ready" && isReady) {
        queueMicrotask(function () {
          try {
            handler();
          } catch (err) {
            console.error("[OreUI MockEngine] Ready handler error:", err);
          }
        });
      }
    },

    off: function (eventName, handler) {
      const set = listeners.get(eventName);
      if (set) set.delete(handler);
    },

    trigger: function (eventName) {
      const args = Array.prototype.slice.call(arguments, 1);

      // Router protocol
      if (eventName === "core:router:requestState") {
        queueMicrotask(emitRouterChanged);
        return;
      }
      if (eventName === "core:router:push") {
        const nextEntry = normalizePushedRoute(args[0]);
        const prevTop = routerHistory[routerHistory.length - 1];
        if (!prevTop || prevTop.pathname !== nextEntry.pathname || prevTop.search !== nextEntry.search) {
          routerHistory.push(nextEntry);
        }
        routerAction = "PUSH";
        queueMicrotask(emitRouterChanged);
        return;
      }
      if (eventName === "core:router:replace") {
        routerHistory[routerHistory.length - 1] = normalizePushedRoute(args[0]);
        routerAction = "REPLACE";
        queueMicrotask(emitRouterChanged);
        return;
      }
      if (eventName === "core:router:back") {
        const REDIRECT_STUBS = /^\/(?:play|create-new-world|edit-world\/[^/]+|edit-realm-world\/[^/]+|new-player-path|realms-stories)$/;
        if (routerHistory.length > 1) {
          routerHistory.pop();
          while (routerHistory.length > 1 && REDIRECT_STUBS.test(routerHistory[routerHistory.length - 1].pathname)) {
            routerHistory.pop();
          }
        } else if (CFG.entry === "index.html") {
          const curTop = routerHistory[0];
          if (curTop && curTop.pathname !== "/main-menu") {
            routerHistory = [parseRouteEntry("/main-menu")];
          }
        }
        routerAction = "POP";
        queueMicrotask(emitRouterChanged);
        return;
      }
      if (eventName === "core:router:go") {
        const delta = Number(args[0] || 0);
        if (delta < 0) {
          const targetLen = Math.max(1, routerHistory.length + delta);
          routerHistory = routerHistory.slice(0, targetLen);
          routerAction = "POP";
          queueMicrotask(emitRouterChanged);
        }
        return;
      }

      // Legacy Facet protocol (emit synchronously on index.html where react-facet binds listener before request)
      if (eventName === "facet:request") {
        const facetId = args[0];
        const facetName = args[1] || facetId;
        activeFacets.add(facetId);
        const evt = "facet:updated:" + facetId;
        const data = resolveFacetData(facetName);
        if (CFG.entry === "index.html" && listeners.has(evt) && listeners.get(evt).size > 0) {
          emitLocal(evt, data);
        } else {
          queueMicrotask(function () {
            emitLocal(evt, data);
          });
        }
        return;
      }
      if (eventName === "facet:discard") {
        activeFacets.delete(args[0]);
        return;
      }

      // Modern Query protocol (emit synchronously on index.html where react-facet binds listener before subscribe)
      if (typeof eventName === "string" && eventName.startsWith("query:subscribe/")) {
        const queryName = eventName.slice("query:subscribe/".length);
        const subId = args[0];
        const queryArgs = args.slice(1);
        activeQueries.set(subId, { name: queryName, args: queryArgs });
        const evt = "query:subscribed/" + subId;
        const data = resolveQueryData(queryName, queryArgs);
        if (CFG.entry === "index.html" && listeners.has(evt) && listeners.get(evt).size > 0) {
          emitLocal(evt, data);
        } else {
          queueMicrotask(function () {
            if (activeQueries.has(subId)) {
              emitLocal(evt, data);
            }
          });
        }
        return;
      }
      if (eventName === "query:unsubscribe") {
        activeQueries.delete(args[0]);
        return;
      }

      // Forward any other custom engine events (e.g. editor-custom-event)
      emitLocal.apply(null, [eventName].concat(args));
    },

    call: function () {
      return Promise.resolve(undefined);
    },

    whenReady: Promise.resolve(),

    registerBindingAttribute: function (name, HandlerClass) {
      const key = String(name).startsWith("data-bind-") ? String(name).slice(10) : String(name);
      customBindings.set(key, HandlerClass);
      scheduleDataBindSync();
    },

    synchronizeModels: function () {
      scheduleDataBindSync();
    },

    updateWholeModel: function () {
      scheduleDataBindSync();
    },

    createJSModel: function (name, model) {
      global[name] = model;
      scheduleDataBindSync();
    },
  };

  global.engine = engine;

  // =========================================================================
  // 5.8 Real Minecraft Bedrock Audio Player (Web Audio API + /api/sound/*.wav)
  // =========================================================================
  let soundEnabled = CFG.sound !== false;
  let audioCtx = null;
  const decodedSoundBuffers = new Map();
  const pendingSoundFetches = new Map();
  const activeSoundSources = new Map();
  let nextSoundInstanceId = 1;
  const soundLog = [];

  // Fallback gains matched to official Bedrock vanilla/sounds/sound_definitions.json;
  // automatically updated on boot from live `/api/sound-config.json` parsed directly from game sounds.brarchive.
  const SOUND_DEFAULT_GAINS = {
    "random.click": 0.16,
    "random.wood_click": 0.24,
    "random.pop": 0.26,
    "random.anvil_use": 0.35,
    "random.toast": 0.30,
    "ui.drawer_open": 0.32,
    "ui.drawer_close": 0.32,
    "ui.hardcore_enable": 0.32,
    "ui.hardcore_disable": 0.32,
    "ui.hardcore_toggle_press": 0.40,
    "ui.reject": 0.22,
    "note.bass": 0.22,
    "ui.loom.select_pattern": 0.30,
  };
  const SOUND_DEFAULT_PITCHES = {};

  try {
    fetch("/api/sound-config.json")
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (cfg) {
        if (!cfg || typeof cfg !== "object") return;
        Object.keys(cfg).forEach(function (sid) {
          const item = cfg[sid];
          if (item && typeof item.effective_gain === "number" && isFinite(item.effective_gain)) {
            SOUND_DEFAULT_GAINS[sid.toLowerCase()] = item.effective_gain;
          }
          if (item && typeof item.pitch === "number" && isFinite(item.pitch) && item.pitch > 0) {
            SOUND_DEFAULT_PITCHES[sid.toLowerCase()] = item.pitch;
          }
        });
      })
      .catch(function () {});
  } catch (_e) {}

  function getAudioContext() {
    const AudioCtx = global.AudioContext || global.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!audioCtx) {
      try {
        audioCtx = new AudioCtx();
      } catch (_e) {
        return null;
      }
    }
    if (audioCtx.state === "suspended") {
      try {
        audioCtx.resume().catch(function () {});
      } catch (_e) {}
    }
    return audioCtx;
  }

  const rawSoundBytes = new Map();
  const pendingRawFetches = new Map();

  function fetchRawSoundBytes(key) {
    if (rawSoundBytes.has(key)) return Promise.resolve(rawSoundBytes.get(key));
    if (pendingRawFetches.has(key)) return pendingRawFetches.get(key);
    const p = fetch("/api/sound/" + encodeURIComponent(key))
      .then(function (res) { return res.ok ? res.arrayBuffer() : null; })
      .then(function (ab) {
        if (ab) rawSoundBytes.set(key, ab);
        pendingRawFetches.delete(key);
        return ab || null;
      })
      .catch(function () {
        pendingRawFetches.delete(key);
        return null;
      });
    pendingRawFetches.set(key, p);
    return p;
  }

  function loadSoundBuffer(soundId) {
    const key = String(soundId || "").trim().toLowerCase();
    if (!key) return Promise.resolve(null);
    if (decodedSoundBuffers.has(key)) {
      return Promise.resolve(decodedSoundBuffers.get(key));
    }
    if (pendingSoundFetches.has(key)) {
      return pendingSoundFetches.get(key);
    }
    const p = fetchRawSoundBytes(key)
      .then(function (ab) {
        if (!ab) return null;
        const ctx = getAudioContext();
        if (!ctx) return null;
        return ctx.decodeAudioData(ab.slice(0));
      })
      .then(function (buf) {
        if (buf) decodedSoundBuffers.set(key, buf);
        pendingSoundFetches.delete(key);
        return buf || null;
      })
      .catch(function () {
        pendingSoundFetches.delete(key);
        return null;
      });
    pendingSoundFetches.set(key, p);
    return p;
  }

  // Eagerly warm raw WAV bytes on boot (no AudioContext created until user gesture -> zero autoplay warning)
  ["random.click", "ui.drawer_open", "ui.drawer_close", "ui.hardcore_toggle_press", "ui.hardcore_enable", "ui.hardcore_disable", "ui.reject", "note.bass"].forEach(function (k) {
    fetchRawSoundBytes(k);
  });

  function playSynthFallback(ctx, soundId, gainVal, pitchVal) {
    try {
      const now = ctx.currentTime;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      const isReject = soundId === "ui.reject" || soundId === "note.bass";
      osc.type = isReject ? "sawtooth" : "triangle";
      osc.frequency.setValueAtTime((isReject ? 165 : 580) * pitchVal, now);
      osc.frequency.exponentialRampToValueAtTime((isReject ? 120 : 420) * pitchVal, now + (isReject ? 0.11 : 0.045));
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.exponentialRampToValueAtTime(Math.min(0.22, Math.max(0.02, 0.14 * gainVal)), now + 0.006);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + (isReject ? 0.11 : 0.045));
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + (isReject ? 0.12 : 0.055));
    } catch (_e) {}
  }

  function playOreSound(soundId, volume, pitch) {
    const idStr = String(soundId || "random.click").trim();
    const key = idStr.toLowerCase();
    const vol = (typeof volume === "number" && isFinite(volume) && volume > 0) ? volume : 1;
    const pit = (typeof pitch === "number" && isFinite(pitch) && pitch > 0) ? Math.max(0.25, Math.min(4, pitch)) : 1;
    const instId = nextSoundInstanceId++;

    soundLog.unshift({ id: instId, soundId: idStr, volume: vol, pitch: pit, enabled: soundEnabled, time: Date.now() });
    if (soundLog.length > 60) soundLog.length = 60;

    if (!soundEnabled) return instId;
    const ctx = getAudioContext();
    if (!ctx) return instId;

    const baseGain = SOUND_DEFAULT_GAINS[key] !== undefined ? SOUND_DEFAULT_GAINS[key] : 0.26;
    const finalGain = Math.min(0.65, Math.max(0.01, baseGain * vol));

    const playBuffer = function (buf) {
      if (!buf || !soundEnabled) return;
      try {
        const src = ctx.createBufferSource();
        const gainNode = ctx.createGain();
        src.buffer = buf;
        src.playbackRate.value = pit;
        gainNode.gain.value = finalGain;
        src.connect(gainNode);
        gainNode.connect(ctx.destination);
        activeSoundSources.set(instId, { src: src, gain: gainNode });
        src.onended = function () {
          activeSoundSources.delete(instId);
        };
        src.start(0);
      } catch (_e) {
        activeSoundSources.delete(instId);
      }
    };

    if (decodedSoundBuffers.has(key)) {
      playBuffer(decodedSoundBuffers.get(key));
    } else {
      loadSoundBuffer(key).then(function (buf) {
        if (buf) playBuffer(buf);
        else playSynthFallback(ctx, key, finalGain, pit);
      });
    }
    return instId;
  }

  function fadeOutOreSound(instId, durationMs) {
    const entry = activeSoundSources.get(instId);
    if (!entry) return;
    try {
      const ctx = getAudioContext();
      const dur = Math.max(0, Number(durationMs) || 0) / 1000;
      if (ctx && dur > 0) {
        entry.gain.gain.linearRampToValueAtTime(0.0001, ctx.currentTime + dur);
        entry.src.stop(ctx.currentTime + dur + 0.02);
      } else {
        entry.src.stop();
      }
    } catch (_e) {}
    activeSoundSources.delete(instId);
  }

  function unlockAndPrewarmAudio() {
    getAudioContext();
    ["random.click", "ui.drawer_open", "ui.drawer_close", "ui.hardcore_toggle_press", "ui.hardcore_enable", "ui.hardcore_disable", "ui.reject", "note.bass"].forEach(function (k) {
      loadSoundBuffer(k);
    });
  }
  ["pointerdown", "mousedown", "keydown", "touchstart"].forEach(function (evName) {
    global.addEventListener(evName, unlockAndPrewarmAudio, { once: true, capture: true, passive: true });
  });

  // =========================================================================
  // 6. window.__commands__ Proxy (All 49 Command Groups + Zero-Crash Fallback)
  // =========================================================================
  let nextCmdId = 1;
  function mkCmd(fn) {
    return { id: nextCmdId++, callable: fn };
  }

  const commandGroups = {
    coreTranslateCommandGroup: {
      translate: mkCmd(function (key, params) {
        return translateKey(key, params);
      }),
      formatDate: mkCmd(function (ts) {
        return formatDateValue(ts);
      }),
      getHowLongAgoAsString: mkCmd(function (ts) {
        return formatHowLongAgo(ts);
      }),
    },

    soundCommandGroup: {
      play: mkCmd(function (soundId, volume, pitch) {
        return playOreSound(soundId, volume, pitch);
      }),
      fadeOut: mkCmd(function (instId, durationMs) {
        fadeOutOreSound(instId, durationMs);
      }),
      isPlaying: mkCmd(function (instId) {
        return activeSoundSources.has(instId);
      }),
    },

    vanilla_menus_update_settings: {
      updateBoolean: mkCmd(function (id, val) {
        const entry = state.settings.booleans[id];
        if (entry) {
          entry.value = !!val;
          pushQueryUpdates("vanilla.menus.settingsBooleanQuery", function (a) { return a[0] === id; });
          if (id === "acc-screen-anim") {
            state.core["core.animation"].screenAnimationEnabled = !!val;
            pushFacetUpdate("core.animation");
            pushQueryUpdates("core.animation");
          }
        }
      }),
      updateNumber: mkCmd(function (id, val) {
        const entry = state.settings.numbers[id];
        if (entry) {
          entry.value = Number(val);
          const curTxt = String(entry.valueText || "");
          if (curTxt.endsWith("%")) {
            entry.valueText = Math.round(entry.value) + "%";
          } else if (curTxt.endsWith("°")) {
            entry.valueText = Math.round(entry.value) + "°";
          } else if (curTxt.endsWith("区块")) {
            entry.valueText = Math.round(entry.value) + " 区块";
          } else if (curTxt.endsWith("chunks")) {
            entry.valueText = Math.round(entry.value) + " chunks";
          } else if (curTxt.endsWith("FPS")) {
            entry.valueText = Math.round(entry.value) + " FPS";
          } else if (curTxt.endsWith("x")) {
            entry.valueText = Math.round(entry.value) + "x";
          } else {
            entry.valueText = String(entry.value);
          }
          pushQueryUpdates("vanilla.menus.settingsNumberQuery", function (a) { return a[0] === id; });
        }
      }),
      updateOption: mkCmd(function (id, val) {
        const entry = state.settings.options[id];
        if (entry) {
          entry.value = val;
          pushQueryUpdates("vanilla.menus.settingsOptionQuery", function (a) { return a[0] === id; });
          if (id === "lang-select" || id === "language.options") {
            const locMap = { 0: "zh_CN", 1: "en_US", 2: "en_US", 3: "zh_CN", 4: "ja_JP" };
            if (locMap[val]) applyLocaleChange(locMap[val]);
          }
        }
      }),
      updateString: mkCmd(function (id, val) {
        const entry = state.settings.strings[id];
        if (entry) {
          entry.value = String(val);
          pushQueryUpdates("vanilla.menus.settingsStringQuery", function (a) { return a[0] === id; });
        }
      }),
      commitString: mkCmd(function () {}),
    },

    vanilla_menus_invoke_action_settings: {
      invokeAction: mkCmd(function (id) {
        if (id === "storage-manage-worlds") {
          engine.trigger("core:router:push", "/storage/list/worlds");
          return;
        }
        if (id === "storage-manage-rp" || id === "glob-rp-manage-btn") {
          engine.trigger("core:router:push", "/storage/list/resourcePacks");
          return;
        }
        if (id === "world-rp-manage") {
          engine.trigger("core:router:push", "/edit-world/world-1/resource-packs/active");
          return;
        }
        if (id === "world-bp-manage") {
          engine.trigger("core:router:push", "/edit-world/world-1/behavior-packs/active");
          return;
        }
        if (id === "vid-gamma-btn") {
          engine.trigger("core:router:push", "/oreui-settings/gamma");
          return;
        }
        if (id === "sub-manage-btn") {
          engine.trigger("core:router:push", "/realms-pdp");
          return;
        }
        if (id === "sub-mpp-btn") {
          engine.trigger("core:router:push", "/marketplace-pass-pdp");
          return;
        }
        if (id === "game.cheats.randomTickSpeed.action") {
          const s = state.settings.strings["game.cheats.randomTickSpeed.string"];
          if (s) {
            s.value = "1";
            pushQueryUpdates("vanilla.menus.settingsStringQuery", function (a) { return a[0] === "game.cheats.randomTickSpeed.string"; });
          }
          return;
        }
        if (id === "acc-reset-btn" || id === "km-reset-btn" || id === "ctrl-reset-btn" || id === "touch-reset-btn") {
          if (typeof state.rebuildSettings === "function") {
            state.rebuildSettings(currentLocale, !!state.config.inGame);
            pushAllSettingsQueries();
          }
          return;
        }
        if (typeof id === "string" && id.endsWith(".bind")) {
          const base = id.slice(0, -5);
          const capId = base + ".captureState";
          const cap = state.settings.booleans[capId];
          if (cap) {
            // Clear any other active capture
            Object.keys(state.settings.booleans).forEach(function (k) {
              if (k !== capId && k.endsWith(".captureState") && state.settings.booleans[k].value) {
                state.settings.booleans[k].value = false;
                pushQueryUpdates("vanilla.menus.settingsBooleanQuery", function (a) { return a[0] === k; });
              }
            });
            cap.value = !cap.value;
            activeCaptureBindId = cap.value ? id : null;
            pushQueryUpdates("vanilla.menus.settingsBooleanQuery", function (a) { return a[0] === capId; });
          }
          return;
        }
        if (typeof id === "string" && id.endsWith(".reset")) {
          const base = id.slice(0, -6);
          const bindId = base + ".bind";
          const defVal = state.settings.keybindDefaults && state.settings.keybindDefaults[bindId];
          if (defVal && state.settings.actions[bindId]) {
            state.settings.actions[bindId].actionLabel = defVal;
            state.settings.actions[id].state = 2; // Hide reset button when back to default
            pushQueryUpdates("vanilla.menus.settingsActionQuery", function (a) { return a[0] === bindId || a[0] === id; });
          }
          return;
        }
      }),
      cancelAsyncAction: mkCmd(function () {}),
    },

    vanillaDduiDataStoreSetCommandGroup: {
      setNumber: mkCmd(function (path, val) {
        state.dduiStore.numbers[path] = Number(val);
        pushQueryUpdates("vanilla.ddui.number", function (a) { return a[0] === path; });
      }),
      setString: mkCmd(function (path, val) {
        state.dduiStore.strings[path] = String(val);
        pushQueryUpdates("vanilla.ddui.string", function (a) { return a[0] === path; });
      }),
      setBoolean: mkCmd(function (path, val) {
        state.dduiStore.bools[path] = !!val;
        pushQueryUpdates("vanilla.ddui.bool", function (a) { return a[0] === path; });
      }),
      setDataStoreNumber: mkCmd(function (path, val) {
        state.dduiStore.numbers[path] = Number(val);
        pushQueryUpdates("vanilla.ddui.number", function (a) { return a[0] === path; });
      }),
      setDataStoreString: mkCmd(function (path, val) {
        state.dduiStore.strings[path] = String(val);
        pushQueryUpdates("vanilla.ddui.string", function (a) { return a[0] === path; });
      }),
      setDataStoreBool: mkCmd(function (path, val) {
        state.dduiStore.bools[path] = !!val;
        pushQueryUpdates("vanilla.ddui.bool", function (a) { return a[0] === path; });
      }),
      action: mkCmd(function () {}),
      closeAction: mkCmd(function () {}),
      dataStoreButtonPress: mkCmd(function () {}),
      dataStoreCloseButtonPress: mkCmd(function () {}),
    },

    vanillaGameplayContainerAPICommands: {
      closeContainer: mkCmd(function () {}),
      setPreviewItemName: mkCmd(function (name) {
        if (state.solidModels && state.solidModels.anvilModel) {
          state.solidModels.anvilModel.previewItemName = String(name);
          scheduleDataBindSync();
        }
      }),
      handleSlotMousePress: mkCmd(function () { playOreSound("random.click", 0.9, 1.0); }),
      handleSlotMouseRelease: mkCmd(function () {}),
      handleSlotMouseDrag: mkCmd(function () {}),
      handlePanelMouseRelease: mkCmd(function () {}),
      handleBackgroundMouseRelease: mkCmd(function () {}),
      selectTrade: mkCmd(function (tierIndex, offerIndex) {
        playOreSound("random.click", 1.0, 1.0);
        if (state.tradeState) {
          state.tradeState.selectedTier = Number(tierIndex || 0);
          state.tradeState.selectedOffer = Number(offerIndex || 0);
          pushQueryUpdates("vanillaGameplayTradeOfferQuery");
          pushQueryUpdates("vanillaGameplayContainerItemQuery", function (a) {
            const c = Number(a[0]);
            return c === 31 || c === 32 || c === 33 || c === 47 || c === 48 || c === 49;
          });
        }
      }),
      selectLoomPattern: mkCmd(function (patternIndex) {
        playOreSound("ui.loom.select_pattern", 1.0, 1.0);
        const lm = state.solidModels && state.solidModels.loomModel;
        if (lm && Array.isArray(lm.patterns)) {
          const idx = Number(patternIndex);
          lm.patterns.forEach(function (pat, i) {
            pat.isSelected = i === idx;
          });
          scheduleDataBindSync();
        }
      }),
      setRecipeBookVisibility: mkCmd(function (open) {
        const rb = state.solidModels && state.solidModels.recipeBookModel;
        if (rb) {
          rb.open = Boolean(open);
          scheduleDataBindSync();
          pushQueryUpdates("vanillaGameplayRecipeBookQuery");
        }
      }),
      setRecipeBookTab: mkCmd(function (tab) {
        const rb = state.solidModels && state.solidModels.recipeBookModel;
        if (rb) {
          rb.selectedTab = tab;
          scheduleDataBindSync();
          pushQueryUpdates("vanillaGameplayRecipeBookQuery");
          pushQueryUpdates("vanillaGameplayRecipeBookSelectedTabQuery");
        }
      }),
      setRecipeBookFiltering: mkCmd(function (filtering) {
        const rb = state.solidModels && state.solidModels.recipeBookModel;
        if (rb) {
          rb.filtering = Boolean(filtering);
          scheduleDataBindSync();
          pushQueryUpdates("vanillaGameplayRecipeBookQuery");
          pushQueryUpdates("vanillaGameplayRecipeBookFilteringQuery");
        }
      }),
      setRecipeBookSearchString: mkCmd(function (str) {
        const rb = state.solidModels && state.solidModels.recipeBookModel;
        if (rb) {
          rb.searchString = String(str || "");
          scheduleDataBindSync();
          pushQueryUpdates("vanillaGameplayRecipeBookQuery");
          pushQueryUpdates("vanillaGameplayRecipeBookSearchStringQuery");
        }
      }),
      pullInIngredientsForSelectedTrade: mkCmd(function () {}),
      performAutoTrade: mkCmd(function () {}),
    },

    vanillaGameplayLocalPlayerRespawnCommand: {
      respawn: mkCmd(function () {}),
    },

    vanillaGameplayLocalPlayerWakeUpCommand: {
      wakeUp: mkCmd(function () {}),
    },

    vanillaGameplayLeaveGameCommandGroup: {
      leaveGame: mkCmd(function () {}),
      leaveGameThenJoinFriendsWorld: mkCmd(function () {}),
    },

    corePaperDollCommandGroup: {
      setScreenBounds: mkCmd(function () {}),
    },

    coreHapticsCommandGroup: {
      vibrate: mkCmd(function () {}),
    },

    coreScreenReaderCommandGroup: {
      read: mkCmd(function () {}),
      readText: mkCmd(function () {}),
      clear: mkCmd(function () {}),
    },

    coreOptionsCommandGroup: {
      setBoolOption: mkCmd(function (optName, val) {
        if (state.coreOptions) {
          state.coreOptions.bool[optName] = Object.assign(
            { value: false, default: false },
            state.coreOptions.bool[optName] || {},
            { value: !!val }
          );
          pushQueryUpdates("core.option.bool", function (a) { return a[0] === optName; });
        }
      }),
      setIntOption: mkCmd(function (optName, val) {
        if (state.coreOptions) {
          state.coreOptions.int[optName] = Object.assign(
            { value: 0, default: 0, min: 0, max: 10 },
            state.coreOptions.int[optName] || {},
            { value: Math.round(Number(val)) }
          );
          pushQueryUpdates("core.option.int", function (a) { return a[0] === optName; });
        }
      }),
      setFloatOption: mkCmd(function (optName, val) {
        if (state.coreOptions) {
          state.coreOptions.float[optName] = Object.assign(
            { value: 0.5, default: 0.5, min: 0, max: 1 },
            state.coreOptions.float[optName] || {},
            { value: Number(val) }
          );
          pushQueryUpdates("core.option.float", function (a) { return a[0] === optName; });
        }
      }),
      setStringOption: mkCmd(function (optName, val) {
        if (state.coreOptions) {
          state.coreOptions.string[optName] = Object.assign(
            { value: "", default: "" },
            state.coreOptions.string[optName] || {},
            { value: String(val == null ? "" : val) }
          );
          pushQueryUpdates("core.option.string", function (a) { return a[0] === optName; });
        }
      }),
      resetOption: mkCmd(function (optName) {
        if (!state.coreOptions) return;
        ["bool", "int", "float", "string"].forEach(function (kind) {
          const entry = state.coreOptions[kind][optName];
          if (entry && "default" in entry) {
            entry.value = entry.default;
            pushQueryUpdates("core.option." + kind, function (a) { return a[0] === optName; });
          }
        });
      }),
    },

    vanillaTtsCommandGroup: {
      setTtsEnabled: mkCmd(function (enabled) {
        state.core["core.screenReader"].isUITextToSpeechEnabled = !!enabled;
        pushFacetUpdate("core.screenReader");
        pushQueryUpdates("core.screenReader");
      }),
    },

    vanillaExtraLargeUICommandGroup: {
      setExtraLargeUIEnabled: mkCmd(function (enabled) {
        if (state.extraLargeUIState) {
          state.extraLargeUIState.enabled = !!enabled;
          pushQueryUpdates("vanilla.menus.extraLargeUI");
        }
      }),
    },

    realmsServerSettingsCommandGroup: {
      fetchRealmsServerSettings: mkCmd(function () {
        pushQueryUpdates("realmsServerSettingsQuery");
      }),
      setRealmsServerMaxPlayerCount: mkCmd(function (val) {
        if (state.realmsServerSettings) {
          state.realmsServerSettings.playerCount.current = String(val);
          pushQueryUpdates("realmsServerSettingsQuery");
        }
      }),
      setRealmsServerMode: mkCmd(function (val) {
        if (state.realmsServerSettings) {
          state.realmsServerSettings.realmsServerMode = Number(val);
          pushQueryUpdates("realmsServerSettingsQuery");
        }
      }),
      setRealmsServerRenderDist: mkCmd(function (val) {
        if (state.realmsServerSettings) {
          state.realmsServerSettings.renderDistance.current = String(val);
          pushQueryUpdates("realmsServerSettingsQuery");
        }
      }),
      setRealmsServerSimDist: mkCmd(function (val) {
        if (state.realmsServerSettings) {
          state.realmsServerSettings.simDistance.current = String(val);
          pushQueryUpdates("realmsServerSettingsQuery");
        }
      }),
    },

    vanillaStorageManagerCommandGroup: {
      refreshPacks: mkCmd(function () {}),
      setSelected: mkCmd(function (storageType, id, selected) {
        const bucket = state.storageState && state.storageState[String(storageType || "worlds")];
        if (Array.isArray(bucket)) {
          bucket.forEach(function (it) {
            if (it.id === id) {
              it.isSelected = !!selected;
              it.selected = !!selected;
            }
          });
          pushQueryUpdates("vanilla.menus.storageContentQuery");
        }
      }),
      setAllSelected: mkCmd(function (storageType, selected) {
        const bucket = state.storageState && state.storageState[String(storageType || "worlds")];
        if (Array.isArray(bucket)) {
          bucket.forEach(function (it) {
            it.isSelected = !!selected;
            it.selected = !!selected;
          });
          pushQueryUpdates("vanilla.menus.storageContentQuery");
        }
      }),
      deleteSelectedItems: mkCmd(function (storageType) {
        const key = String(storageType || "worlds");
        if (state.storageState && Array.isArray(state.storageState[key])) {
          state.storageState[key] = state.storageState[key].filter(function (it) {
            return !it.isSelected;
          });
          pushQueryUpdates("vanilla.menus.storageContentQuery");
        }
      }),
      convertWorld: mkCmd(function () {}),
    },
  };

  // Register all 53 verified command groups & methods additively from mock_data.js
  if (state.commandGroupSpecs && typeof state.commandGroupSpecs === "object") {
    Object.keys(state.commandGroupSpecs).forEach(function (grpName) {
      if (!commandGroups[grpName]) commandGroups[grpName] = {};
      const methods = state.commandGroupSpecs[grpName];
      if (Array.isArray(methods)) {
        methods.forEach(function (mName) {
          if (!(mName in commandGroups[grpName])) {
            commandGroups[grpName][mName] = mkCmd(function () { return undefined; });
          }
        });
      }
    });
  }

  const groupProxyCache = new Map();
  global.__commands__ = new Proxy(commandGroups, {
    get: function (target, groupName) {
      if (typeof groupName === "symbol") return undefined;
      if (!groupProxyCache.has(groupName)) {
        const groupObj = target[groupName] || (target[groupName] = {});
        const grpProxy = new Proxy(groupObj, {
          get: function (grpTarget, cmdName) {
            if (typeof cmdName === "symbol") return undefined;
            if (!(cmdName in grpTarget)) {
              grpTarget[cmdName] = mkCmd(function () { return undefined; });
            }
            return grpTarget[cmdName];
          },
        });
        groupProxyCache.set(groupName, grpProxy);
      }
      return groupProxyCache.get(groupName);
    },
  });

  // =========================================================================
  // 7. Coherent Gameface DataModels & Lightweight data-bind-* Runtime
  //    (Powers gameplay-solid.html: chest, furnace, anvil, inventory, etc.)
  // =========================================================================
  Object.keys(state.solidModels).forEach(function (modelName) {
    global[modelName] = state.solidModels[modelName];
  });

  const trackedRoots = new Set();
  const observedRoots = new WeakSet();
  const elementScopes = new WeakMap(); // Element -> { [varName]: val }
  const forLoopState = new WeakMap(); // templateEl -> { clones: Element[], origDisplay: string }
  const customHandlerInstances = new WeakMap(); // Element -> Map<attrName, instance>
  const origDisplayMap = new WeakMap(); // Element -> string
  let isApplyingBindings = false;
  let syncScheduled = false;

  // Hook attachShadow so every SolidJS Web Component shadowRoot gets data-bound
  const origAttachShadow = Element.prototype.attachShadow;
  if (typeof origAttachShadow === "function") {
    Element.prototype.attachShadow = function (init) {
      const sr = origAttachShadow.call(this, init);
      trackedRoots.add(sr);
      observeRoot(sr);
      scheduleDataBindSync();
      return sr;
    };
  }

  function observeRoot(root) {
    if (!root || observedRoots.has(root) || typeof MutationObserver !== "function") return;
    observedRoots.add(root);
    try {
      const mo = new MutationObserver(function (mutations) {
        if (isApplyingBindings) return;
        for (let i = 0; i < mutations.length; i++) {
          const m = mutations[i];
          if (m.type === "attributes" && m.attributeName && m.attributeName.startsWith("data-bind-")) {
            scheduleDataBindSync();
            return;
          }
          if (m.type === "childList" && m.addedNodes && m.addedNodes.length > 0) {
            scheduleDataBindSync();
            return;
          }
        }
      });
      mo.observe(root, {
        childList: true,
        subtree: true,
        attributes: true,
      });
    } catch (_e) {}
  }

  function resolvePathInScope(pathExpr, scope) {
    const clean = pathExpr.trim();
    if (!clean) return undefined;
    // Tokenize property/bracket path: foo.bar[0].baz
    const tokens = [];
    const re = /([a-zA-Z0-9_$]+)|\[(\d+|'[^']*'|"[^"]*")\]/g;
    let m;
    while ((m = re.exec(clean)) !== null) {
      if (m[1] !== undefined) tokens.push(m[1]);
      else if (m[2] !== undefined) {
        const raw = m[2];
        if ((raw.startsWith("'") && raw.endsWith("'")) || (raw.startsWith('"') && raw.endsWith('"'))) {
          tokens.push(raw.slice(1, -1));
        } else {
          tokens.push(Number(raw));
        }
      }
    }
    if (tokens.length === 0) return undefined;
    const head = tokens[0];
    let cur = scope && Object.prototype.hasOwnProperty.call(scope, head) ? scope[head] : global[head];
    for (let i = 1; i < tokens.length; i++) {
      if (cur == null) return undefined;
      cur = cur[tokens[i]];
    }
    return cur;
  }

  function evalCohtmlExpr(expr, scope) {
    if (typeof expr !== "string") return expr;
    const trimmed = expr.trim();
    // Fast path: pure "{{path}}"
    const pureMatch = /^\{\{([^{}]+)\}\}$/.exec(trimmed);
    if (pureMatch) {
      return resolvePathInScope(pureMatch[1], scope);
    }
    // Fast path: pure "!{{path}}"
    const notMatch = /^!\s*\{\{([^{}]+)\}\}$/.exec(trimmed);
    if (notMatch) {
      return !resolvePathInScope(notMatch[1], scope);
    }
    // General expression with {{...}} placeholders (e.g., "'glyph' + {{item.glyphButton}}",
    // "!{{a}} || !{{b}}", "{{item.button}} == 1", "{{anvilModel.costSentiment}} == 'positive'")
    const vars = [];
    const jsCode = trimmed.replace(/\{\{([^{}]+)\}\}/g, function (_all, inner) {
      const idx = vars.length;
      vars.push(resolvePathInScope(inner, scope));
      return "__v[" + idx + "]";
    });
    try {
      const fn = new Function("__v", "return (" + jsCode + ");");
      return fn(vars);
    } catch (_e) {
      return undefined;
    }
  }

  function collectInheritedScope(el) {
    let cur = el;
    const chain = [];
    while (cur) {
      const sc = elementScopes.get(cur);
      if (sc) chain.push(sc);
      if (cur.parentNode) {
        cur = cur.parentNode;
      } else if (cur.host) {
        cur = cur.host;
      } else {
        cur = null;
      }
    }
    if (chain.length === 0) return null;
    const merged = {};
    for (let i = chain.length - 1; i >= 0; i--) {
      Object.assign(merged, chain[i]);
    }
    return merged;
  }

  function applyElementBindings(el, scope) {
    if (!el || el.nodeType !== 1 || !el.attributes) return;

    // 1. data-bind-for (must run before other bindings on template element!)
    if (el.hasAttribute("data-bind-for")) {
      const rawFor = el.getAttribute("data-bind-for") || "";
      const colonIdx = rawFor.indexOf(":");
      if (colonIdx !== -1) {
        const lhs = rawFor.slice(0, colonIdx).trim();
        const rhs = rawFor.slice(colonIdx + 1).trim();
        const parts = lhs.split(",").map(function (s) { return s.trim(); }).filter(Boolean);
        let idxVar = "index";
        let itemVar = "item";
        if (parts.length === 2) {
          idxVar = parts[0];
          itemVar = parts[1];
        } else if (parts.length === 1) {
          itemVar = parts[0];
        }

        const list = evalCohtmlExpr(rhs, scope);
        const arr = Array.isArray(list) ? list : [];

        let loopInfo = forLoopState.get(el);
        if (!loopInfo) {
          loopInfo = { clones: [], origDisplay: el.style.display || "" };
          forLoopState.set(el, loopInfo);
        }
        // Hide template element without disconnecting it (so SolidJS keeps its ref)
        el.style.setProperty("display", "none", "important");

        const parent = el.parentNode;
        if (parent) {
          // Rebuild clones if count changed (or update scopes in place)
          while (loopInfo.clones.length > arr.length) {
            const dead = loopInfo.clones.pop();
            if (dead && dead.parentNode) dead.parentNode.removeChild(dead);
          }
          let anchor = loopInfo.clones.length > 0 ? loopInfo.clones[loopInfo.clones.length - 1] : el;
          for (let i = loopInfo.clones.length; i < arr.length; i++) {
            const clone = el.cloneNode(true);
            clone.removeAttribute("data-bind-for");
            if (loopInfo.origDisplay) {
              clone.style.display = loopInfo.origDisplay;
            } else {
              clone.style.removeProperty("display");
            }
            parent.insertBefore(clone, anchor.nextSibling);
            loopInfo.clones.push(clone);
            anchor = clone;
          }
          for (let i = 0; i < arr.length; i++) {
            const clone = loopInfo.clones[i];
            // Sync any newly added data-bind-* attributes from template onto clone
            for (let a = 0; a < el.attributes.length; a++) {
              const attr = el.attributes[a];
              if (attr.name !== "data-bind-for" && attr.name.startsWith("data-bind-")) {
                if (clone.getAttribute(attr.name) !== attr.value) {
                  clone.setAttribute(attr.name, attr.value);
                }
              }
            }
            const childScope = Object.assign({}, scope || {});
            childScope[idxVar] = i;
            childScope[itemVar] = arr[i];
            childScope.index = i;
            elementScopes.set(clone, childScope);
            applyTreeBindings(clone, childScope);
          }
        }
      }
      return; // Do not apply template's own value/if bindings directly to hidden template
    }

    // 2. Iterate remaining data-bind-* attributes on this element
    const attrs = el.attributes;
    for (let i = 0; i < attrs.length; i++) {
      const name = attrs[i].name;
      if (!name.startsWith("data-bind-")) continue;
      const expr = attrs[i].value;
      const key = name.slice(10); // after "data-bind-"

      if (key === "value") {
        const val = evalCohtmlExpr(expr, scope);
        const text = val == null ? "" : String(val);
        if (el.textContent !== text) el.textContent = text;
      } else if (key === "if") {
        const cond = Boolean(evalCohtmlExpr(expr, scope));
        if (!origDisplayMap.has(el)) {
          origDisplayMap.set(el, el.style.display === "none" ? "" : el.style.display);
        }
        if (cond) {
          const orig = origDisplayMap.get(el) || "";
          if (el.style.display === "none") {
            if (orig) el.style.display = orig;
            else el.style.removeProperty("display");
          }
        } else {
          if (el.style.display !== "none") {
            el.style.setProperty("display", "none", "important");
          }
        }
      } else if (key === "class") {
        const cls = evalCohtmlExpr(expr, scope);
        if (typeof cls === "string" && cls.trim()) {
          cls.trim().split(/\s+/).forEach(function (c) {
            if (c) el.classList.add(c);
          });
        }
      } else if (key === "class-toggle") {
        const pairs = expr.split(";");
        for (let p = 0; p < pairs.length; p++) {
          const item = pairs[p].trim();
          if (!item) continue;
          const idx = item.indexOf(":");
          if (idx === -1) continue;
          const clsName = item.slice(0, idx).trim();
          const condExpr = item.slice(idx + 1).trim();
          if (!clsName) continue;
          const on = Boolean(evalCohtmlExpr(condExpr, scope));
          el.classList.toggle(clsName, on);
        }
      } else if (key === "style-background-image-url") {
        const urlVal = evalCohtmlExpr(expr, scope);
        if (typeof urlVal === "string" && urlVal) {
          const rewritten = rewriteOreUiUrl(urlVal);
          const cssVal = rewritten.startsWith("url(") ? rewritten : 'url("' + rewritten + '")';
          if (el.style.backgroundImage !== cssVal) {
            el.style.backgroundImage = cssVal;
          }
        } else if (el.style.backgroundImage) {
          el.style.backgroundImage = "";
        }
      } else if (key.startsWith("style-")) {
        const cssProp = key.slice(6); // e.g. width, height, left, top, background-color
        const val = evalCohtmlExpr(expr, scope);
        const strVal = val == null ? "" : String(val);
        if (el.style.getPropertyValue(cssProp) !== strVal) {
          el.style.setProperty(cssProp, strVal);
        }
      } else if (customBindings.has(key)) {
        const val = evalCohtmlExpr(expr, scope);
        let instMap = customHandlerInstances.get(el);
        if (!instMap) {
          instMap = new Map();
          customHandlerInstances.set(el, instMap);
        }
        let inst = instMap.get(key);
        if (!inst) {
          const HandlerClass = customBindings.get(key);
          try {
            inst = new HandlerClass();
            instMap.set(key, inst);
          } catch (_e) {}
        }
        if (inst && typeof inst.update === "function") {
          try {
            inst.update(el, val);
          } catch (_e) {}
        }
      }
    }
  }

  function applyTreeBindings(rootNode, inheritedScope) {
    if (!rootNode) return;
    if (rootNode.nodeType === 1) {
      const ownScope = elementScopes.get(rootNode) || inheritedScope;
      applyElementBindings(rootNode, ownScope);
      if (rootNode.hasAttribute && rootNode.hasAttribute("data-bind-for")) {
        return; // clones already bound recursively
      }
      if (rootNode.shadowRoot) {
        applyTreeBindings(rootNode.shadowRoot, ownScope);
      }
      let child = rootNode.firstElementChild;
      while (child) {
        const next = child.nextElementSibling;
        applyTreeBindings(child, ownScope);
        child = next;
      }
    } else if (rootNode.nodeType === 11 || rootNode.nodeType === 9) {
      // DocumentFragment (ShadowRoot) or Document
      let child = rootNode.firstElementChild;
      while (child) {
        const next = child.nextElementSibling;
        applyTreeBindings(child, inheritedScope);
        child = next;
      }
    }
  }

  function runDataBindSync() {
    syncScheduled = false;
    if (isApplyingBindings) return;
    isApplyingBindings = true;
    try {
      if (document.body) {
        applyTreeBindings(document.body, null);
      }
      trackedRoots.forEach(function (sr) {
        if (sr && sr.host && sr.host.isConnected) {
          const scope = collectInheritedScope(sr.host);
          applyTreeBindings(sr, scope);
        }
      });
    } finally {
      isApplyingBindings = false;
    }
  }

  function scheduleDataBindSync() {
    if (syncScheduled) return;
    syncScheduled = true;
    if (typeof requestAnimationFrame === "function") {
      requestAnimationFrame(runDataBindSync);
    } else {
      setTimeout(runDataBindSync, 16);
    }
  }

  // Also ensure any <link> or <img> inserted with raw pack:// or ui:// gets rewritten
  function scanRawSchemeNodes(root) {
    if (!root || !root.querySelectorAll) return;
    const links = root.querySelectorAll("link[href], img[src]");
    for (let i = 0; i < links.length; i++) {
      const node = links[i];
      const attr = node.tagName === "LINK" ? "href" : "src";
      const val = node.getAttribute(attr);
      if (val && SCHEME_RE.test(val)) {
        node.setAttribute(attr, rewriteOreUiUrl(val));
      }
    }
  }

  function bootDomObservers() {
    if (document.head) {
      observeRoot(document.head);
      scanRawSchemeNodes(document.head);
    }
    if (document.body) {
      observeRoot(document.body);
      scanRawSchemeNodes(document.body);
      scheduleDataBindSync();
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bootDomObservers);
  } else {
    bootDomObservers();
  }

  // =========================================================================
  // 8. Live State Mutators & Parent Workbench postMessage Bridge
  // =========================================================================
  let activeCaptureBindId = null;

  global.addEventListener("keydown", function (e) {
    if (!activeCaptureBindId) return;
    const bindId = activeCaptureBindId;
    const base = bindId.slice(0, -5);
    const capId = base + ".captureState";
    const resetId = base + ".reset";
    activeCaptureBindId = null;
    if (e && e.key && e.key !== "Escape") {
      const label = e.key === " " ? "Space" : e.key.length === 1 ? e.key.toUpperCase() : e.key;
      if (state.settings.actions[bindId]) {
        state.settings.actions[bindId].actionLabel = label;
      }
      if (state.settings.actions[resetId]) {
        const defVal = state.settings.keybindDefaults && state.settings.keybindDefaults[bindId];
        state.settings.actions[resetId].state = label === defVal ? 2 : 0;
      }
      pushQueryUpdates("vanilla.menus.settingsActionQuery", function (a) { return a[0] === bindId || a[0] === resetId; });
    }
    if (state.settings.booleans[capId]) {
      state.settings.booleans[capId].value = false;
      pushQueryUpdates("vanilla.menus.settingsBooleanQuery", function (a) { return a[0] === capId; });
    }
  }, true);

  function pushAllSettingsQueries() {
    [
      "vanilla.menus.settingsGroupQuery",
      "vanilla.menus.settingsGroupInfoQuery",
      "vanilla.menus.settingsBooleanQuery",
      "vanilla.menus.settingsNumberQuery",
      "vanilla.menus.settingsOptionQuery",
      "vanilla.menus.settingsStringQuery",
      "vanilla.menus.settingsActionQuery",
      "vanilla.menus.settingsTextQuery",
      "vanilla.menus.settingsBannerQuery",
    ].forEach(function (qName) {
      pushQueryUpdates(qName);
    });
  }

  function applyInGameChange(inGame) {
    const nextIg = Boolean(inGame);
    if (typeof state.rebuildSettings === "function") {
      state.rebuildSettings(currentLocale, nextIg);
    } else {
      state.config.inGame = nextIg;
    }
    pushAllSettingsQueries();
    const cur = routerHistory[routerHistory.length - 1];
    const p = cur ? cur.pathname : "";
    if (p.startsWith("/oreui-settings")) {
      const worldOnly = ["/oreui-settings/game", "/oreui-settings/multiplayer", "/oreui-settings/level_texture_pack", "/oreui-settings/addon", "/oreui-settings/server"];
      if (nextIg && !worldOnly.some(function (w) { return p === w || p.startsWith(w + "/"); })) {
        navigateToRoute("/oreui-settings/game", false);
      } else if (!nextIg && worldOnly.some(function (w) { return p === w || p.startsWith(w + "/"); })) {
        navigateToRoute("/oreui-settings/accessibility", false);
      }
    }
  }

  function applyLocaleChange(newLocale) {
    if (!newLocale) return;
    loadLangSync(newLocale);
    state.config.locale = currentLocale;
    state.core["core.locale"].locale = currentLocale;
    state.rebuildLocaleStrings(currentLocale);
    pushFacetUpdate("core.locale");
    pushQueryUpdates("core.locale");
    pushAllSettingsQueries();
    scheduleDataBindSync();
  }

  function applyGuiScaleChange(scale) {
    const num = Number(scale);
    if (!isFinite(num) || num <= 0) return;
    state.config.guiScale = num;
    state.core["core.device.display"].guiScaleBase = num;
    pushFacetUpdate("core.device.display");
    pushQueryUpdates("core.device.display");
  }

  function applyInputMethodChange(method) {
    const m = Number(method);
    if (!isFinite(m)) return;
    state.config.inputMethod = m;
    state.core["core.input"].lastInputMethod = m;
    state.core["core.input"].pointerInputMethod = m === 1 ? 1 : 2;
    state.core["core.input"].focusInputMethod = m === 0 ? 0 : 3;
    state.core["core.input"].enableControllerHints = m === 0;
    if (state.solidModels.inputModel) {
      state.solidModels.inputModel.lastInputMethod = m;
      state.solidModels.inputModel.enableControllerHints = m === 0;
      state.solidModels.inputModel.isFocusInputGamepad = m === 0;
      state.solidModels.inputModel.isLastInputFocus = m === 0 || m === 3;
    }
    pushFacetUpdate("core.input");
    pushQueryUpdates("core.input");
    scheduleDataBindSync();
  }

  function applyAnimationsChange(enabled) {
    const on = Boolean(enabled);
    state.config.animations = on;
    state.core["core.animation"].screenAnimationEnabled = on;
    pushFacetUpdate("core.animation");
    pushQueryUpdates("core.animation");
  }

  global.addEventListener("resize", function () {
    state.core["core.device.display"].displayWidth = global.innerWidth || 1280;
    state.core["core.device.display"].displayHeight = global.innerHeight || 720;
    pushFacetUpdate("core.device.display");
    pushQueryUpdates("core.device.display");
  });

  function navigateToRoute(route, suppressParent) {
    const target = buildBreadcrumbHistory(route, CFG.entry);
    if (
      routerHistory.length === target.length &&
      routerHistory.every(function (e, i) {
        return e.pathname === target[i].pathname && (e.search || "") === (target[i].search || "");
      })
    ) {
      return;
    }
    let common = 0;
    while (
      common < routerHistory.length &&
      common < target.length &&
      routerHistory[common].pathname === target[common].pathname
    ) {
      common++;
    }
    const prevSuppress = suppressParentRouteReport;
    if (suppressParent) suppressParentRouteReport = true;
    try {
      // Unwind multi-level breadcrumb stacks one POP at a time so Official index.js
      // cleanly unmounts every popped ancestor screen (zero orphaned DOM/facets).
      while (routerHistory.length > Math.max(1, common)) {
        routerHistory = routerHistory.slice(0, routerHistory.length - 1);
        routerAction = "POP";
        emitRouterChanged();
      }
      const prevLen = routerHistory.length;
      routerHistory = target;
      routerAction = target.length < prevLen ? "POP" : "PUSH";
      emitRouterChanged();
    } finally {
      suppressParentRouteReport = prevSuppress;
    }
  }

  global.addEventListener("message", function (ev) {
    const msg = ev && ev.data;
    if (!msg || typeof msg !== "object" || !msg.type) return;
    switch (msg.type) {
      case "navigate":
        if (typeof msg.route === "string" && msg.route) {
          navigateToRoute(msg.route, true);
        }
        break;
      case "setLocale":
        applyLocaleChange(msg.locale);
        break;
      case "setGuiScale":
        applyGuiScaleChange(msg.guiScale);
        break;
      case "setInputMethod":
        applyInputMethodChange(msg.inputMethod);
        break;
      case "setAnimations":
        applyAnimationsChange(msg.animations);
        break;
      case "setSound":
        soundEnabled = Boolean(msg.sound);
        break;
      case "setInGame":
        applyInGameChange(msg.inGame);
        break;
      case "forceMouseUp":
        forceReleasePointerDrag(0, 0);
        break;
      default:
        break;
    }
  });

  // =========================================================================
  // 8.5 Cohtml-Compatible Pointer/Slider Release Guard & Scroll Protection
  // In Chromium inside an iframe, releasing the mouse button outside the iframe,
  // over an HTML5 drag target, or during window blur swallows `mouseup`, leaving
  // official hbui Slider/Scrollbar listeners stuck in dragging mode forever.
  // Also guards against spurious post-wheel scrollTop=0 resets (e.g. PlayScreen
  // ResizeObserver/Wm() re-renders) and forwards wheel events from scrollbar
  // rails & ScrollView side margins to the active scroller.
  // =========================================================================
  let pointerDragActive = false;
  let scrollbarThumbDragging = false;
  let scrollbarThumbMoved = false;
  let suppressRailClickUntil = 0;
  let lastWheelTs = 0;
  let lastWheelDeltaY = 0;
  const scrollResetLog = [];

  function reportScrollResetToParent(entry) {
    scrollResetLog.unshift(entry);
    if (scrollResetLog.length > 40) scrollResetLog.length = 40;
    if (global.parent && global.parent !== global) {
      try {
        global.parent.postMessage(Object.assign({ type: "scrollReset", entry: CFG.entry }, entry), "*");
      } catch (_e) {}
    }
  }

  // Intercept programmatic scrollTop writes on Ore UI scroll containers to:
  //   1. Guard against spurious `scrollTop = 0` resets firing right after wheel
  //      scrolling without any user navigation/click/key action (e.g. PlayScreen
  //      `yce/sce` ResizeObserver re-renders calling `onPagination()`).
  //   2. Skip official `Zp` (`t.scrollTop += 2` on wheel) micro-nudges that
  //      cancel Chromium's compositor wheel-scroll momentum on Inbox/RealmsPDP.
  //   3. Record diagnostic stack traces if any unexpected reset still happens.
  try {
    const origScrollTopDesc = Object.getOwnPropertyDescriptor(Element.prototype, "scrollTop");
    if (origScrollTopDesc && origScrollTopDesc.get && origScrollTopDesc.set) {
      Object.defineProperty(Element.prototype, "scrollTop", {
        configurable: true,
        enumerable: origScrollTopDesc.enumerable,
        get: function () {
          return origScrollTopDesc.get.call(this);
        },
        set: function (val) {
          const prev = origScrollTopDesc.get.call(this);
          const next = Number(val);
          const cls = typeof this.className === "string" ? this.className : "";
          const isOreScroller =
            cls.indexOf("d62d29d55d18e631abca") !== -1 ||
            (this.getAttribute && this.getAttribute("data-testid") === "scroll-view");
          if (isOreScroller && isFinite(next)) {
            const now = Date.now();
            const sinceWheel = now - lastWheelTs;
            const sinceIntent = now - lastIntentionalResetActionTs;
            // Suppress official Zp `+2px` wheel nudge (causes 2px stall on Inbox/RealmsPDP in Chromium)
            if (sinceWheel < 25 && lastWheelDeltaY > 0 && Math.abs((next - prev) - 2) < 0.01) {
              return prev;
            }
            // Block spurious scroll-to-top resets triggered during/immediately after wheel scroll
            if (prev > 4 && next <= 1 && sinceWheel < 800 && sinceIntent > 350 && !scrollbarThumbDragging) {
              const stack = (new Error().stack || "").split("\n").slice(1, 5).join(" | ");
              reportScrollResetToParent({
                blocked: true,
                from: Math.round(prev),
                to: Math.round(next),
                sinceWheelMs: sinceWheel,
                stack: stack,
                time: now,
              });
              return prev;
            }
            // Still record non-blocked large jumps back to 0 right after wheel for diagnostics
            if (prev > 30 && next <= 1 && sinceWheel < 1500 && !scrollbarThumbDragging) {
              const stack = (new Error().stack || "").split("\n").slice(1, 5).join(" | ");
              reportScrollResetToParent({
                blocked: false,
                from: Math.round(prev),
                to: Math.round(next),
                sinceWheelMs: sinceWheel,
                sinceIntentMs: sinceIntent,
                stack: stack,
                time: now,
              });
            }
          }
          return origScrollTopDesc.set.call(this, val);
        },
      });
    }
  } catch (_e) {}

  // Track genuine user actions that legitimately reset scrollTop (clicks, key nav, route changes)
  ["click", "keydown"].forEach(function (evName) {
    global.addEventListener(
      evName,
      function () {
        lastIntentionalResetActionTs = Date.now();
      },
      true
    );
  });

  // Also observe native `scroll` events to catch any non-JS Chromium scroll snap-back
  const lastObservedScrollTop = new WeakMap();
  global.addEventListener(
    "scroll",
    function (e) {
      const t = e && e.target;
      if (!t || t.nodeType !== 1) return;
      const cls = typeof t.className === "string" ? t.className : "";
      if (cls.indexOf("d62d29d55d18e631abca") === -1) return;
      const cur = t.scrollTop;
      const prev = lastObservedScrollTop.get(t) || 0;
      lastObservedScrollTop.set(t, cur);
      const now = Date.now();
      if (
        prev > 40 &&
        cur <= 1 &&
        now - lastWheelTs < 800 &&
        lastWheelDeltaY > 0 &&
        now - lastIntentionalResetActionTs > 350 &&
        !scrollbarThumbDragging
      ) {
        reportScrollResetToParent({
          blocked: false,
          source: "native-scroll-snap",
          from: Math.round(prev),
          to: Math.round(cur),
          sinceWheelMs: now - lastWheelTs,
          time: now,
        });
      }
    },
    true
  );

  function forceReleasePointerDrag(clientX, clientY) {
    if (!pointerDragActive) return;
    pointerDragActive = false;
    scrollbarThumbDragging = false;
    try {
      const ev = new MouseEvent("mouseup", {
        bubbles: true,
        cancelable: true,
        button: 0,
        buttons: 0,
        clientX: clientX || 0,
        clientY: clientY || 0,
      });
      global.dispatchEvent(ev);
      if (document && document.dispatchEvent) {
        document.dispatchEvent(
          new MouseEvent("mouseup", {
            bubbles: true,
            cancelable: true,
            button: 0,
            buttons: 0,
            clientX: clientX || 0,
            clientY: clientY || 0,
          })
        );
      }
    } catch (_e) {}
  }

  global.addEventListener(
    "mousedown",
    function (e) {
      if (e && e.button === 0) {
        pointerDragActive = true;
        const tgt = e.target;
        if (tgt && tgt.closest && tgt.closest(".c2111d6c73db18cc62d4")) {
          scrollbarThumbDragging = true;
          scrollbarThumbMoved = false;
        } else {
          scrollbarThumbDragging = false;
        }
      }
    },
    true
  );
  global.addEventListener(
    "mouseup",
    function () {
      pointerDragActive = false;
      if (scrollbarThumbDragging) {
        if (scrollbarThumbMoved) {
          suppressRailClickUntil = Date.now() + 250;
        }
        scrollbarThumbDragging = false;
        scrollbarThumbMoved = false;
      }
    },
    true
  );
  global.addEventListener(
    "click",
    function (e) {
      if (
        suppressRailClickUntil > Date.now() &&
        e &&
        e.target &&
        e.target.closest &&
        e.target.closest('[data-testid="mouse-scrollbar"]')
      ) {
        e.preventDefault();
        e.stopPropagation();
        suppressRailClickUntil = 0;
      }
    },
    true
  );
  global.addEventListener(
    "mousemove",
    function (e) {
      if (scrollbarThumbDragging) {
        scrollbarThumbMoved = true;
      }
      if (pointerDragActive && e && e.buttons === 0) {
        forceReleasePointerDrag(e.clientX, e.clientY);
      }
    },
    true
  );
  function hasScrollableAncestor(node) {
    let cur = node;
    while (cur && cur !== document.body && cur !== document.documentElement) {
      if (cur.nodeType === 1 && cur.scrollHeight > cur.clientHeight + 2) {
        const cs = global.getComputedStyle ? global.getComputedStyle(cur) : null;
        if (cs && (cs.overflowY === "scroll" || cs.overflowY === "auto")) {
          return cur;
        }
      }
      cur = cur.parentElement;
    }
    return null;
  }

  // Forward mouse wheel events over official MouseScrollbar rail & ScrollView side margins
  global.addEventListener(
    "wheel",
    function (e) {
      if (!e) return;
      lastWheelTs = Date.now();
      lastWheelDeltaY = Number(e.deltaY || 0);
      const tgt = e.target;
      if (!tgt || !tgt.closest) return;
      // 1. Directly over official MouseScrollbar rail/thumb
      const sb = tgt.closest('[data-testid="mouse-scrollbar"]');
      if (sb && sb.parentElement) {
        const container = sb.parentElement;
        const scroller =
          container.querySelector(".d62d29d55d18e631abca") ||
          Array.from(container.querySelectorAll("div")).find(function (el) {
            return el.scrollHeight > el.clientHeight + 2;
          });
        if (scroller) {
          scroller.scrollTop += e.deltaY;
          e.preventDefault();
        }
        return;
      }
      // 2. If already over an active scrollable container, let browser handle natively
      if (hasScrollableAncestor(tgt)) return;
      // 3. Over ScrollView wrapper padding / right outer margin aligned vertically with a visible scroller
      const wrap = tgt.closest(".b92db1c183535113af4b");
      let targetScroller = null;
      if (wrap) {
        const cand = wrap.querySelector(".d62d29d55d18e631abca");
        if (cand && cand.scrollHeight > cand.clientHeight + 2) {
          targetScroller = cand;
        }
      } else {
        // Check visible scrollers spanning cursor Y (handles right-edge outer margin next to scrollbar)
        const all = document.querySelectorAll('.d62d29d55d18e631abca, [data-testid="scroll-view"]');
        let bestDist = Infinity;
        for (let i = 0; i < all.length; i++) {
          const el = all[i];
          if (el.scrollHeight <= el.clientHeight + 2) continue;
          const r = el.getBoundingClientRect();
          if (r.width < 20 || r.height < 20) continue;
          if (e.clientY >= r.top && e.clientY <= r.bottom) {
            const dist = e.clientX < r.left ? r.left - e.clientX : e.clientX > r.right ? e.clientX - r.right : 0;
            if (dist < 80 && dist < bestDist) {
              bestDist = dist;
              targetScroller = el;
            }
          }
        }
      }
      if (targetScroller) {
        targetScroller.scrollTop += e.deltaY;
        e.preventDefault();
      }
    },
    { passive: false, capture: true }
  );
  global.addEventListener(
    "dragstart",
    function (e) {
      if (e && e.preventDefault) e.preventDefault();
    },
    true
  );
  global.addEventListener("blur", function () {
    forceReleasePointerDrag(0, 0);
  });
  global.addEventListener("contextmenu", function () {
    forceReleasePointerDrag(0, 0);
  });
  global.addEventListener("pointercancel", function () {
    forceReleasePointerDrag(0, 0);
  });
  document.addEventListener("visibilitychange", function () {
    if (document.hidden) forceReleasePointerDrag(0, 0);
  });

  // Expose debug handle for inspection / testing
  global.__OREUI_MOCK_ENGINE__ = {
    state: state,
    engine: engine,
    rewriteOreUiUrl: rewriteOreUiUrl,
    translateKey: translateKey,
    syncBindings: runDataBindSync,
    pushFacet: scheduleFacetPush,
    pushQuery: pushQueryUpdates,
    playSound: playOreSound,
    soundLog: soundLog,
    scrollResetLog: scrollResetLog,
    getDecodedSoundCount: function () { return decodedSoundBuffers.size; },
    getSubscriptionStats: function () {
      return {
        facets: activeFacets.size,
        queries: activeQueries.size,
        listeners: listeners.size,
      };
    },
    getSchemaAudit: function () {
      return {
        missingFacets: Array.from(schemaAudit.missingFacets).sort(),
        missingFields: Object.assign({}, schemaAudit.missingFields),
        undefinedFields: Object.assign({}, schemaAudit.undefinedFields),
        missingCommands: Array.from(schemaAudit.missingCommands).sort(),
      };
    },
    navigate: function (route) {
      navigateToRoute(route, false);
    },
  };
})(window);
