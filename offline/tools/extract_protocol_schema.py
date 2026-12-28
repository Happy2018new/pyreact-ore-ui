"""Deterministic Bedrock 1.26.71 Ore UI Protocol Schema, Native Sound & Mock Diff Extractor.

Scans all 6 official Bedrock 1.26.71 hbui JS bundles (plus matching CSS and routes*.json),
merges all official sound_definitions.json across loose files and `.brarchive` archives,
cross-references IDA Pro C++ verification facts from `Minecraft.Windows.exe.i64`, and
diffs the extracted protocol against `offline/harness/mock_data.js` (read-only) and
`visual_integrity_report.json` to emit `docs/inventory/protocol_schema.json`.

Usage:
    python -X utf8 offline/tools/extract_protocol_schema.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

OFFLINE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = OFFLINE_ROOT.parent
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from ore_asset_pipeline.brarchive import read_brarchive  # noqa: E402

DEFAULT_MC_ROOT = Path(r"D:\Program\Minecraft")
DEFAULT_OUT_PATH = REPO_ROOT / "docs" / "inventory" / "protocol_schema.json"
DEFAULT_MOCK_PATH = OFFLINE_ROOT / "harness" / "mock_data.js"
DEFAULT_VISUAL_REPORT = Path(
    r"C:\Users\Happy2018new\.gemini\antigravity\brain\b88543f8-2321-4824-adf0-64c431b59501"
    r"\scratch\pre_step7\full_sweep_captures\visual_integrity_report.json"
)
TS_MODULE_PATH = OFFLINE_ROOT / "node_modules" / "typescript"


# =============================================================================
# 1. Embedded TypeScript Compiler API AST Analyzer (runs via `node -`)
# =============================================================================
NODE_AST_EXTRACTOR_JS = r"""
"use strict";
const fs = require("fs");
const path = require("path");

const cfg = JSON.parse(process.env.EXTRACT_CFG);
const ts = require(cfg.tsModulePath);

// Built-in JS prototype/array/string/object methods & properties never belonging to protocol schemas
const JS_BUILTIN_PROPS = new Set([
  "length", "prototype", "constructor", "__proto__", "toString", "valueOf", "toLocaleString",
  "hasOwnProperty", "isPrototypeOf", "propertyIsEnumerable", "then", "catch", "finally",
  "apply", "call", "bind", "name", "arguments", "caller",
  "map", "filter", "reduce", "reduceRight", "forEach", "find", "findIndex", "findLast", "findLastIndex",
  "some", "every", "includes", "indexOf", "lastIndexOf", "slice", "splice", "concat", "flat", "flatMap",
  "join", "sort", "reverse", "push", "pop", "shift", "unshift", "fill", "copyWithin", "at", "entries", "keys", "values",
  "trim", "trimStart", "trimEnd", "split", "replace", "replaceAll", "match", "matchAll", "search",
  "startsWith", "endsWith", "substring", "substr", "charAt", "charCodeAt", "codePointAt", "padStart", "padEnd",
  "toLowerCase", "toUpperCase", "toLocaleLowerCase", "toLocaleUpperCase", "localeCompare", "repeat", "normalize",
  "toFixed", "toPrecision", "toExponential",
  "get", "set", "has", "delete", "clear", "add", "size",
  "getBoundingClientRect", "focus", "blur", "scrollIntoView", "preventDefault", "stopPropagation",
  "observe", "factory", "current", "displayName"
]);

const ARRAY_ITER_METHODS = new Set([
  "map", "filter", "forEach", "find", "findIndex", "findLast", "findLastIndex",
  "some", "every", "flatMap"
]);
const ARRAY_SORT_METHODS = new Set(["sort"]);
const ARRAY_REDUCE_METHODS = new Set(["reduce", "reduceRight"]);
const ARRAY_PASS_METHODS = new Set(["slice", "concat", "reverse", "flat"]);

const KNOWN_PROTO_PREFIXES = ["vanilla.", "core.", "editor.", "parties.", "realms", "vanillaGameplay", "vanillaRealms", "Flighting"];

function isKnownProtocolName(s) {
  if (typeof s !== "string" || !s || s.length > 100 || /\s/.test(s)) return false;
  if (s.startsWith("hbui.") || s.startsWith("assets/") || s.startsWith("/")) return false;
  for (const pref of KNOWN_PROTO_PREFIXES) {
    if (s.startsWith(pref)) return true;
  }
  return false;
}

// Parse CSS bundle into class -> { width, height, paddingTop, aspectRatio, objectFit, backgroundSize }
function parseCssBundle(cssPath) {
  if (!cssPath || !fs.existsSync(cssPath)) return {};
  const css = fs.readFileSync(cssPath, "utf8");
  const out = {};
  const ruleRe = /([^{}]+)\{([^{}]+)\}/g;
  let m;
  while ((m = ruleRe.exec(css))) {
    const sel = m[1].trim();
    const body = m[2].trim();
    if (sel.startsWith("@")) continue;
    const props = {};
    for (const decl of body.split(";")) {
      const idx = decl.indexOf(":");
      if (idx === -1) continue;
      const k = decl.slice(0, idx).trim().toLowerCase();
      const v = decl.slice(idx + 1).trim();
      if (["width", "height", "min-width", "min-height", "max-width", "max-height", "padding-top", "aspect-ratio", "object-fit", "background-size"].includes(k)) {
        props[k] = v;
      }
    }
    if (Object.keys(props).length === 0) continue;
    for (const part of sel.split(",")) {
      const clsMatches = part.match(/\.[A-Za-z0-9_-]+/g);
      if (!clsMatches) continue;
      // Attach to the last class in selector (most specific)
      const cls = clsMatches[clsMatches.length - 1].slice(1);
      if (!out[cls]) out[cls] = {};
      Object.assign(out[cls], props);
    }
  }
  return out;
}

function classifyCssDimensions(cssEntry) {
  if (!cssEntry) return null;
  if (cssEntry["aspect-ratio"]) {
    const ar = cssEntry["aspect-ratio"].replace(/\s+/g, "");
    if (ar === "1/1" || ar === "1") return { ratio: "1:1", css: cssEntry };
    if (ar === "16/9") return { ratio: "16:9", css: cssEntry };
    return { ratio: ar, css: cssEntry };
  }
  const parseNum = (s) => {
    if (!s) return null;
    const m = /^([\d.]+)(rem|px|em|%)$/.exec(s.trim());
    return m ? { val: parseFloat(m[1]), unit: m[2] } : null;
  };
  const w = parseNum(cssEntry.width);
  const h = parseNum(cssEntry.height);
  if (w && h && w.unit === h.unit && w.unit !== "%" && h.val > 0) {
    const r = w.val / h.val;
    if (Math.abs(r - 1.0) <= 0.08) return { ratio: "1:1", width: cssEntry.width, height: cssEntry.height };
    if (Math.abs(r - 16 / 9) <= 0.18) return { ratio: "16:9", width: cssEntry.width, height: cssEntry.height };
    if (Math.abs(r - 10 / 3) <= 0.2) return { ratio: "10:3", width: cssEntry.width, height: cssEntry.height };
    return { ratio: `${w.val}:${h.val} (${r.toFixed(2)})`, width: cssEntry.width, height: cssEntry.height };
  }
  const pt = parseNum(cssEntry["padding-top"]);
  if (pt && pt.unit === "%") {
    if (Math.abs(pt.val - 56.25) <= 2.5) return { ratio: "16:9", paddingTop: cssEntry["padding-top"] };
    if (Math.abs(pt.val - 100) <= 2.5) return { ratio: "1:1", paddingTop: cssEntry["padding-top"] };
    if (Math.abs(pt.val - 30) <= 2.5) return { ratio: "10:3", paddingTop: cssEntry["padding-top"] };
  }
  return null;
}

function getPropNameText(node) {
  if (!node) return null;
  if (ts.isIdentifier(node)) return node.text;
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text;
  if (ts.isNumericLiteral(node)) return node.text;
  return null;
}

function getStringLiteral(node, strConsts) {
  if (!node) return null;
  if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) return node.text;
  if (ts.isIdentifier(node) && strConsts && Object.prototype.hasOwnProperty.call(strConsts, node.text)) {
    return strConsts[node.text];
  }
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const l = getStringLiteral(node.left, strConsts);
    const r = getStringLiteral(node.right, strConsts);
    if (l !== null && r !== null) return l + r;
  }
  if (ts.isParenthesizedExpression(node)) return getStringLiteral(node.expression, strConsts);
  return null;
}

function isNullNode(n) {
  return n && n.kind === ts.SyntaxKind.NullKeyword;
}

function isUndefinedNode(n) {
  if (!n) return false;
  if (ts.isVoidExpression(n)) return true;
  if (ts.isIdentifier(n) && n.text === "undefined") return true;
  return false;
}

function isEmptyStringNode(n) {
  return n && (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && n.text === "";
}

function unwrapParens(n) {
  while (n && ts.isParenthesizedExpression(n)) n = n.expression;
  return n;
}

// Identify which webpack module scope a node lives in: `"mod_<id>"` for numeric webpack vendor/chunk
// method declarations inside `var e = { 32485(e,t){...} }`, or `"entry"` for the main concatenated app bundle.
function getModuleKey(node) {
  let cur = node;
  while (cur) {
    if (ts.isMethodDeclaration(cur) && ts.isNumericLiteral(cur.name) && cur.parent && ts.isObjectLiteralExpression(cur.parent)) {
      return "mod_" + cur.name.text;
    }
    cur = cur.parent;
  }
  return "entry";
}

function isProtocolContainingWebpackModule(node, code) {
  const src = code.slice(node.pos, node.end);
  return src.includes("vanilla.") || src.includes("core.") || src.includes("editor.") ||
    src.includes("parties.") || src.includes("vanillaGameplay") || src.includes("query:subscribe/") ||
    src.includes("__commands__") || src.includes("startSubscription:");
}

function analyzeBundle(bundleFile, cssPath) {
  const code = fs.readFileSync(bundleFile, "utf8");
  const sf = ts.createSourceFile(path.basename(bundleFile), code, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const cssMap = parseCssBundle(cssPath);

  const info = {
    bundle: path.basename(bundleFile),
    bytes: code.length,
    wrappers: {
      facetFactory: null,
      derivedFacetCombinators: [],
      useFacetHook: null,
      queryFactory: null,
      queryHook: null,
      queryReactiveHook: null,
      solidQueryHooks: [],
      commandHook: null,
      statefulCommandHook: null,
      solidCommandHook: null,
      imageComponent: null,
      animatedImageComponent: null,
      avatarComponent: null,
      facetCombinators: [],
      facetUnwrap: null,
      facetMount: null,
      facetMap: null,
      facetWith: null,
    },
    facets: {},         // name -> { properties, methods, defaultVal }
    queries: {},        // name -> { properties, methods, argCount, sampleArgs }
    commandGroups: {},  // group -> { commands: { cmd: { stateful, callArgCounts } } }
    solidModels: {},    // root -> { paths, bindings }
    solidAttributes: [],
    editorEvents: {},   // enumName -> values
    tsEnums: {},        // sym -> { kind: "numeric"|"string", members: {...}, context: ... }
    namedTables: {},    // e.g. $9, Fue, UOe, etc.
    imageUsages: [],    // { targetKind, targetName, propPath, aspectRatio, component, cssClass, cssDims }
    routes: [],
    sounds: {},         // soundId -> [{ kind, context }]
  };

  function ensureTarget(kind, name) {
    const bucket = kind === "facet" ? info.facets : info.queries;
    if (!bucket[name]) {
      bucket[name] = {
        properties: {}, // fullDotPath -> { types:Set, writable, nullableChecks:Set, emptyStringChecks:Set, enumComparisons:Set, imageContainers:[] }
        methods: {},    // fullDotPath -> { argCounts:Set }
        argCounts: new Set(),
        sampleArgs: new Set(),
      };
    }
    return bucket[name];
  }

  function ensureProp(kind, targetName, pathArr) {
    if (!pathArr || pathArr.length === 0) return null;
    const t = ensureTarget(kind, targetName);
    const key = pathArr.join(".");
    if (!t.properties[key]) {
      t.properties[key] = {
        types: new Set(),
        writable: false,
        nullableChecks: new Set(),
        emptyStringChecks: new Set(),
        enumComparisons: new Set(),
        imageContainers: [],
      };
    }
    return t.properties[key];
  }

  function recordProp(kind, targetName, pathArr, typeHint) {
    if (!pathArr || pathArr.length === 0) return;
    // Also record every non-"[]" prefix as an object/array container
    for (let i = 0; i < pathArr.length; i++) {
      if (pathArr[i] === "[]") {
        if (i > 0) {
          const prev = ensureProp(kind, targetName, pathArr.slice(0, i));
          if (prev) prev.types.add("array");
        }
        continue;
      }
      const p = ensureProp(kind, targetName, pathArr.slice(0, i + 1));
      if (p) {
        if (i < pathArr.length - 1) {
          p.types.add(pathArr[i + 1] === "[]" ? "array" : "object");
        } else if (typeHint) {
          p.types.add(typeHint);
        }
      }
    }
  }

  function recordMethod(kind, targetName, pathArr, argCount) {
    if (!pathArr || pathArr.length === 0) return;
    const last = pathArr[pathArr.length - 1];
    if (JS_BUILTIN_PROPS.has(last)) return;
    const t = ensureTarget(kind, targetName);
    // Record prefix objects
    if (pathArr.length > 1) {
      recordProp(kind, targetName, pathArr.slice(0, -1), "object");
    }
    const key = pathArr.join(".");
    if (!t.methods[key]) {
      t.methods[key] = { argCounts: new Set() };
    }
    if (typeof argCount === "number") t.methods[key].argCounts.add(argCount);
  }

  function recordCommand(group, cmd, stateful, argCount) {
    if (!group || !cmd) return;
    if (!info.commandGroups[group]) info.commandGroups[group] = { commands: {} };
    if (!info.commandGroups[group].commands[cmd]) {
      info.commandGroups[group].commands[cmd] = { stateful: !!stateful, argCounts: new Set() };
    }
    if (stateful) info.commandGroups[group].commands[cmd].stateful = true;
    if (typeof argCount === "number") info.commandGroups[group].commands[cmd].argCounts.add(argCount);
  }

  // -------------------------------------------------------------------------
  // Pass 0: Collect unambiguous string constants, TS enums, wrapper definitions,
  //         named lookup tables ($9, Fue, etc.), CSS class vars, routes, SolidJS bindings
  // -------------------------------------------------------------------------
  const strConsts = Object.create(null);
  const strConstCounts = Object.create(null);
  const classConsts = Object.create(null); // sym -> cssClass string or { k: cssClass }
  const funcDeclMap = new Map(); // sym -> FunctionDeclaration | FunctionExpression | ArrowFunction
  const combinatorSet = new Set();
  const facetWrapSet = new Set();
  const facetUnwrapSet = new Set();
  const arrayFindHelpers = new Set();   // e.g. yC(arr, pred) -> returns element of arr
  const arrayBucketHelpers = new Map(); // e.g. YC(arr) -> returns { inProgress, locked, completed, suggested }

  function inspectHelperSignature(name, fnNode, src) {
    if (!name || !fnNode) return;
    if (fnNode.parameters.length >= 2 && fnNode.parameters.length <= 4) {
      if ((src.includes("useMemo") || src.includes("useCallback") || src.includes("useEffect")) && src.includes(".map(") && (src.includes("observe") || src.includes("NO_VALUE") || src.includes("initialValue"))) {
        combinatorSet.add(name);
      }
    }
    if (fnNode.parameters.length >= 1 && fnNode.parameters.length <= 2 && src.includes("useState") && src.includes(".get()") && src.includes(".observe(") && src.length < 700) {
      facetUnwrapSet.add(name);
      info.wrappers.facetUnwrap = name;
    }
    if (fnNode.parameters.length === 1 && src.includes("useMemo") && src.includes("?e:") && src.length < 220) {
      facetWrapSet.add(name);
    }
    if (fnNode.parameters.length === 1 && src.includes("get:()=>") && src.includes("observe:") && src.length < 220) {
      facetWrapSet.add(name);
    }
    // Custom array find helper: `function yC(e,t){for(let n=0;n<e.length;n++)if(t(e[n],n,e))return e[n]}`
    if (fnNode.parameters.length === 2 && src.length < 180 && src.includes(".length") && /return\s+[A-Za-z_$]\w*\[[A-Za-z_$]\w*\]/.test(src)) {
      arrayFindHelpers.add(name);
    }
    // Array bucket partition helper: `function YC(e){const t=[],...;e.forEach(e=>{...push(e)...});...return{inProgress:t,locked:l,...}}`
    if (fnNode.parameters.length === 1 && src.length < 600 && src.includes(".forEach(") && src.includes(".push(") && fnNode.body && ts.isBlock(fnNode.body)) {
      const stmts = fnNode.body.statements;
      if (stmts.length > 0 && ts.isReturnStatement(stmts[stmts.length - 1]) && stmts[stmts.length - 1].expression) {
        const retObj = unwrapParens(stmts[stmts.length - 1].expression);
        if (ts.isObjectLiteralExpression(retObj) && retObj.properties.length >= 2) {
          const keys = [];
          for (const p of retObj.properties) {
            if (ts.isPropertyAssignment(p) || ts.isShorthandPropertyAssignment(p)) {
              const k = getPropNameText(p.name);
              if (k) keys.push(k);
            }
          }
          if (keys.length >= 2) arrayBucketHelpers.set(name, keys);
        }
      }
    }
  }

  function pass0(node) {
    // 0a. Function declarations & variable-assigned functions
    if (ts.isFunctionDeclaration(node) && node.name) {
      const name = node.name.text;
      const modKey = getModuleKey(node);
      const src = code.slice(node.pos, node.end);
      inspectHelperSignature(name, node, src);
      funcDeclMap.set(modKey + "::" + name, node);
      if (src.includes("startSubscription:") && src.includes(".factory=")) {
        info.wrappers.facetFactory = name;
      } else if (src.includes(".factory=") && (src.includes(".map(") || (src.includes("const[") && src.includes("]=e(")))) {
        if (!info.wrappers.derivedFacetCombinators.includes(name)) info.wrappers.derivedFacetCombinators.push(name);
      } else if (src.includes("__query:{value:")) {
        info.wrappers.queryFactory = name;
      } else if (src.includes("query:subscribe/")) {
        if (!info.wrappers.solidQueryHooks.includes(name)) info.wrappers.solidQueryHooks.push(name);
      } else if (src.includes("window.__commands__") && src.includes("Command not found:")) {
        info.wrappers.solidCommandHook = name;
      } else if (src.includes(".observe(") && src.includes("startSubscription:") && src.includes("useContext") && src.includes("useEffect")) {
        info.wrappers.queryReactiveHook = name;
      } else if (src.includes("useContext") && src.includes("useEffect") && src.includes("useMemo") && node.parameters.length === 2 && node.parameters[1].dotDotDotToken) {
        // lr(e, ...n)
        if (src.includes("[") && src.includes("...")) {
          info.wrappers.queryHook = name;
        }
      } else if (src.includes("listeners.add(") && src.includes("listeners.delete(") && src.includes("onUpdate:")) {
        if (!info.wrappers.solidQueryHooks.includes(name)) info.wrappers.solidQueryHooks.push(name);
      }
    }

    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer) {
      const sym = node.name.text;
      const init = unwrapParens(node.initializer);

      if (ts.isStringLiteral(init) || ts.isNoSubstitutionTemplateLiteral(init)) {
        const val = init.text;
        strConstCounts[sym] = (strConstCounts[sym] || 0) + 1;
        if (strConstCounts[sym] === 1) {
          strConsts[sym] = val;
        } else {
          delete strConsts[sym];
        }
        if (/^[a-f0-9]{20}$/.test(val)) {
          classConsts[sym] = val;
        }
      } else if (ts.isObjectLiteralExpression(init)) {
        // Check if CSS module map (values are 20-char hex strings)
        const entries = {};
        let hexCount = 0;
        let totalProps = 0;
        for (const prop of init.properties) {
          if (ts.isPropertyAssignment(prop)) {
            totalProps++;
            const k = getPropNameText(prop.name);
            if (k && ts.isStringLiteral(prop.initializer) && /^[a-f0-9]{20}$/.test(prop.initializer.text)) {
              entries[k] = prop.initializer.text;
              hexCount++;
            }
          }
        }
        if (totalProps > 0 && hexCount === totalProps) {
          classConsts[sym] = entries;
        }

        // Capture notable named lookup tables: $9 (ServerTab variants), Fue (Settings icon keys), UOe (MarketplacePass Fabs), etc.
        if (sym === "$9" || sym === "Fue" || sym === "UOe" || sym === "C9") {
          const tableKeys = [];
          const tableMap = {};
          for (const prop of init.properties) {
            if (ts.isPropertyAssignment(prop) || ts.isMethodDeclaration(prop)) {
              const k = getPropNameText(prop.name);
              if (k) {
                tableKeys.push(k);
                const valText = code.slice(prop.initializer ? prop.initializer.pos : prop.pos, prop.end).trim();
                tableMap[k] = valText.length > 80 ? valText.slice(0, 80) + "..." : valText;
              }
            }
          }
          info.namedTables[sym] = { keys: tableKeys, preview: tableMap };
        }
      } else if (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) {
        const src = code.slice(init.pos, init.end);
        inspectHelperSignature(sym, init, src);
        funcDeclMap.set(getModuleKey(node) + "::" + sym, init);
        if (init.parameters.length === 2 && src.includes("callable:") && src.includes("core.commandState")) {
          info.wrappers.statefulCommandHook = sym;
        } else if (init.parameters.length === 2 && src.includes("callable:") && (src.includes("__collection") || src.includes("useContext"))) {
          if (src.includes("useContext") && src.includes("{callable:") && !src.includes("core.commandState")) {
            info.wrappers.commandHook = sym;
          }
        }
      }
    }

    // 0b. Image component (`ap.AspectRatio = ...`) & AnimatedImage (`gifSrc` + `imageSrc`)
    if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
      if (ts.isPropertyAccessExpression(node.left) && node.left.name.text === "AspectRatio" && ts.isIdentifier(node.left.expression)) {
        info.wrappers.imageComponent = node.left.expression.text;
      }
    }

    // 0c. TypeScript compiled enums: `!function(e){e[e.Foo=0]="Foo",...}(Sym||(Sym={}))` or `function(e){e.Foo="bar",...}(Sym||(Sym={}))`
    if (ts.isCallExpression(node) && node.arguments.length === 1) {
      const callee = unwrapParens(node.expression);
      const arg = unwrapParens(node.arguments[0]);
      if (ts.isFunctionExpression(callee) && callee.parameters.length === 1 && ts.isIdentifier(callee.parameters[0].name)
          && ts.isBinaryExpression(arg) && arg.operatorToken.kind === ts.SyntaxKind.BarBarToken
          && ts.isIdentifier(arg.left)) {
        const enumSym = arg.left.text;
        const paramName = callee.parameters[0].name.text;
        const members = {};
        let isNumeric = false;
        let isString = false;
        function extractEnumAssign(expr) {
          if (!expr) return;
          if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.CommaToken) {
            extractEnumAssign(expr.left);
            extractEnumAssign(expr.right);
            return;
          }
          if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
            // Numeric: e[e.Foo = 0] = "Foo"
            if (ts.isElementAccessExpression(expr.left) && ts.isIdentifier(expr.left.expression) && expr.left.expression.text === paramName
                && ts.isBinaryExpression(expr.left.argumentExpression) && expr.left.argumentExpression.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
              const inner = expr.left.argumentExpression;
              if (ts.isPropertyAccessExpression(inner.left) && ts.isIdentifier(inner.left.expression) && inner.left.expression.text === paramName) {
                const k = inner.left.name.text;
                const valTxt = code.slice(inner.right.pos, inner.right.end).trim();
                const num = Number(valTxt);
                members[k] = Number.isNaN(num) ? valTxt : num;
                isNumeric = true;
              }
            } else if (ts.isPropertyAccessExpression(expr.left) && ts.isIdentifier(expr.left.expression) && expr.left.expression.text === paramName) {
              const k = expr.left.name.text;
              const strVal = getStringLiteral(expr.right, null);
              if (strVal !== null) {
                members[k] = strVal;
                isString = true;
              } else {
                const valTxt = code.slice(expr.right.pos, expr.right.end).trim();
                const num = Number(valTxt);
                members[k] = Number.isNaN(num) ? valTxt : num;
                isNumeric = true;
              }
            }
          }
        }
        for (const stmt of callee.body.statements) {
          if (ts.isExpressionStatement(stmt)) extractEnumAssign(stmt.expression);
        }
        if (Object.keys(members).length > 0) {
          // If enumSym collides in rare cases, merge or keep unique key
          const key = info.tsEnums[enumSym] ? `${enumSym}@${node.pos}` : enumSym;
          info.tsEnums[key] = {
            symbol: enumSym,
            kind: isNumeric && isString ? "mixed" : isString ? "string" : "numeric",
            members,
          };
          // Capture Editor:: events
          for (const v of Object.values(members)) {
            if (typeof v === "string" && v.startsWith("Editor::")) {
              info.editorEvents[enumSym] = members;
              break;
            }
          }
        }
      }
    }

    // 0d. Routes: `{ route: "/..." }`
    if (ts.isObjectLiteralExpression(node)) {
      let routeVal = null;
      let compVal = null;
      for (const prop of node.properties) {
        if (ts.isPropertyAssignment(prop)) {
          const k = getPropNameText(prop.name);
          if (k === "route" && ts.isStringLiteral(prop.initializer)) routeVal = prop.initializer.text;
          if (k === "component") compVal = code.slice(prop.initializer.pos, prop.initializer.end).trim();
        }
      }
      if (routeVal && routeVal.startsWith("/")) {
        info.routes.push({ route: routeVal, component: compVal });
      }
    }

    // 0e. Sound references (`eventName:"..."` or `sound:{...}`)
    if (ts.isPropertyAssignment(node)) {
      const k = getPropNameText(node.name);
      if (k === "eventName") {
        const sv = getStringLiteral(node.initializer, strConsts);
        if (sv && sv.includes(".")) {
          if (!info.sounds[sv]) info.sounds[sv] = [];
          info.sounds[sv].push({ kind: "eventName" });
        }
      } else if (k === "sound" && ts.isObjectLiteralExpression(node.initializer)) {
        for (const roleProp of node.initializer.properties) {
          if (ts.isPropertyAssignment(roleProp) && ts.isObjectLiteralExpression(roleProp.initializer)) {
            const roleName = getPropNameText(roleProp.name);
            for (const actProp of roleProp.initializer.properties) {
              if (ts.isPropertyAssignment(actProp)) {
                const actName = getPropNameText(actProp.name);
                const sv = getStringLiteral(actProp.initializer, strConsts);
                if (sv && sv.includes(".")) {
                  if (!info.sounds[sv]) info.sounds[sv] = [];
                  info.sounds[sv].push({ kind: "theme_sound", role: roleName, action: actName });
                }
              }
            }
          }
        }
      }
    }

    ts.forEachChild(node, pass0);
  }
  pass0(sf);

  // Also scan ALL string literals for gameplay-solid `data-bind-*` and `{{...}}` models and known sounds
  const solidBindAttrSet = new Set();
  const solidModelExprs = new Set();
  function passSolid(node) {
    if (ts.isStringLiteral(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
      const s = node.text;
      if (s.startsWith("data-bind-")) solidBindAttrSet.add(s);
      if (s.includes("{{") && s.includes("}}")) {
        const re = /\{\{([^}]+)\}\}/g;
        let m;
        while ((m = re.exec(s))) solidModelExprs.add(m[1].trim());
      }
    }
    ts.forEachChild(node, passSolid);
  }
  passSolid(sf);
  info.solidAttributes = [...solidBindAttrSet].sort();
  // Collect loop variable names from `data-bind-for="varName:{{...}}"` so they are not reported as top-level SolidJS models
  const solidLoopVars = new Set(["index", "cellData", "item", "pattern", "tab", "entry"]);
  const itemVarToModel = {};
  if (info.bundle.startsWith("gameplay-solid")) {
    const forRe = /data-bind-for["']?\s*[:=]\s*["']([A-Za-z_$][\w$]*):\{\{([^}]+)\}\}/g;
    let fm;
    while ((fm = forRe.exec(code))) {
      solidLoopVars.add(fm[1]);
      itemVarToModel[fm[1]] = fm[2].trim();
    }
    const forIdxRe = /data-bind-for["']?\s*[:=]\s*["']([A-Za-z_$][\w$]*):/g;
    while ((fm = forIdxRe.exec(code))) {
      solidLoopVars.add(fm[1]);
    }
  }
  for (const expr of [...solidModelExprs].sort()) {
    // Strip leading `!` or `this.`
    const cleaned = expr.replace(/^!+/, "").trim();
    const parts = cleaned.split(".");
    const root = parts[0];
    if (!root || root === "this" || solidLoopVars.has(root) || !/^[A-Za-z_$][\w$]*$/.test(root)) continue;
    if (!info.solidModels[root]) info.solidModels[root] = { paths: new Set(), rawExpressions: new Set() };
    info.solidModels[root].rawExpressions.add(expr);
    if (parts.length > 1) info.solidModels[root].paths.add(parts.slice(1).join("."));
  }
  // Check `window.inputModel` etc. in gameplay-solid
  if (info.bundle.startsWith("gameplay-solid")) {
    const winRe = /window\.([A-Za-z_$][\w$]*Model)\.([A-Za-z_$][\w$]*)/g;
    let wm;
    while ((wm = winRe.exec(code))) {
      const root = wm[1], prop = wm[2];
      if (!info.solidModels[root]) info.solidModels[root] = { paths: new Set(), rawExpressions: new Set() };
      info.solidModels[root].paths.add(prop);
    }
    // Attach loop-var sub-properties (`{{item.xyz}}`, `{{pattern.iconUrl}}`, `{{tab.id}}`) onto parent model
    for (const [ivar, modelPath] of Object.entries(itemVarToModel)) {
      const mParts = modelPath.split(".");
      const mRoot = mParts[0];
      if (!info.solidModels[mRoot]) info.solidModels[mRoot] = { paths: new Set(), rawExpressions: new Set() };
      for (const expr of solidModelExprs) {
        const cleaned = expr.replace(/^!+/, "").trim();
        if (cleaned.startsWith(ivar + ".")) {
          const sub = cleaned.slice(ivar.length + 1);
          const full = mParts.length > 1 ? mParts.slice(1).join(".") + "[]." + sub : "[]." + sub;
          info.solidModels[mRoot].paths.add(full);
        }
      }
    }
    // Also attach `ContainerItem` slot fields from `cellData.*` if any
    for (const expr of solidModelExprs) {
      const cleaned = expr.replace(/^!+/, "").trim();
      if (cleaned.startsWith("cellData.")) {
        if (!info.solidModels.ContainerItem) info.solidModels.ContainerItem = { paths: new Set(), rawExpressions: new Set() };
        info.solidModels.ContainerItem.paths.add(cleaned.slice("cellData.".length));
        info.solidModels.ContainerItem.rawExpressions.add(expr);
      }
    }
  }

  // Refine wrapper detection for `queryHook` (`lr`/`Wr`/`Lr`/`Mr`) & `commandHook` (`mr`/`Vr`/`Hr`/`zr`)
  // and `react-facet` combinators (`Wo`, `T`, `J`, `ee`, `p`, `Wg`, `nu`, `ko`)
  const facetTokens = new Map();     // sym -> { kind: "facet", name, path: [] }
  const queryHooks = new Map();      // sym -> { kind: "query", name, path: [] }
  const commandHookSyms = new Map(); // sym -> { group, cmd, stateful }
  const featureToggleWrappers = new Map(); // sym -> queryName (e.g. Go -> core.featureToggle)

  // Find exact `useFacet` hook (`Wo` / `vl` / `dl`) by checking who is called on facetTokens,
  // and find `react-facet` combinators by analyzing call patterns!
  // First discover all direct `facetFactory("...")`, `queryFactory("...")`, `queryHook("...")`, `queryReactiveHook("...")`, `commandHook(...)`
  function discoverTokens(node) {
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression)) {
      const fn = node.expression.text;
      const arg0 = node.arguments[0] ? getStringLiteral(node.arguments[0], strConsts) : null;
      const arg1 = node.arguments[1] ? getStringLiteral(node.arguments[1], strConsts) : null;

      // Direct facet factory call
      if (fn === info.wrappers.facetFactory && arg0) {
        ensureTarget("facet", arg0);
        if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) {
          facetTokens.set(node.parent.name.text, { kind: "facet", name: arg0, path: [] });
        }
      }
      // Query factory call (`or("...")`)
      if (fn === info.wrappers.queryFactory && arg0) {
        ensureTarget("query", arg0);
        if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) {
          queryHooks.set(node.parent.name.text, { kind: "query", name: arg0, path: [] });
        }
      }
      // Direct query hook call (`lr("...", ...)` or `dr("...", ...)` or Solid `it`/`nt`)
      if ((fn === info.wrappers.queryHook || fn === info.wrappers.queryReactiveHook || info.wrappers.solidQueryHooks.includes(fn)) && arg0) {
        const q = ensureTarget("query", arg0);
        q.argCounts.add(Math.max(0, node.arguments.length - 1));
        if (node.arguments.length > 1) {
          const a1 = getStringLiteral(node.arguments[1], strConsts);
          if (a1 !== null && q.sampleArgs.size < 12) q.sampleArgs.add(a1);
        }
      }
      // Command hook call (`mr(group, cmd)` / `pr(group, cmd)` / `je(group, cmd)`)
      if ((fn === info.wrappers.commandHook || fn === info.wrappers.statefulCommandHook || fn === info.wrappers.solidCommandHook) && arg0 && arg1) {
        const isStateful = fn === info.wrappers.statefulCommandHook;
        recordCommand(arg0, arg1, isStateful, null);
        if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) {
          commandHookSyms.set(node.parent.name.text, { group: arg0, cmd: arg1, stateful: isStateful });
        }
      }
      // Also catch inline `r("coreCommandStateCommandGroup", "acknowledge")`
      if (arg0 && arg1 && (arg0.endsWith("CommandGroup") || arg0.endsWith("Commands") || arg0.endsWith("APICommands"))) {
        recordCommand(arg0, arg1, false, null);
      }
      // Catch `t("vanilla.ddui.bool")` / `t("vanilla.ddui.string")` etc. in gameplay
      if (arg0 && arg0.startsWith("vanilla.ddui.")) {
        ensureTarget("query", arg0);
      }
    }
    ts.forEachChild(node, discoverTokens);
  }
  discoverTokens(sf);

  // Detect `useFacet` hook (`Wo`, `vl`, `dl`) & `react-facet` combinators (`T`, `J`, `ee`, `k`, `F`, `$`, `S`, `C`, `G`, `p`, `Wg`, `nu`, `ko`)
  const useFacetCounts = Object.create(null);
  function detectReactFacetHelpers(node) {
    // 1. Callers of facetTokens -> useFacetHook
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.arguments.length === 1 && ts.isIdentifier(node.arguments[0])) {
      if (facetTokens.has(node.arguments[0].text)) {
        const fn = node.expression.text;
        useFacetCounts[fn] = (useFacetCounts[fn] || 0) + 1;
      }
    }
    // 2. AnimatedImage component (`function TY({gifSrc:e,imageSrc:n,...})`) & Avatar (`gP`)
    if ((ts.isFunctionDeclaration(node) || ts.isFunctionExpression(node) || ts.isArrowFunction(node)) && node.parameters.length === 1) {
      const p0 = node.parameters[0].name;
      if (ts.isObjectBindingPattern(p0)) {
        const keys = p0.elements.map(el => el.propertyName ? getPropNameText(el.propertyName) : (ts.isIdentifier(el.name) ? el.name.text : ""));
        if (keys.includes("gifSrc") && keys.includes("imageSrc") && keys.includes("aspectRatio")) {
          if (ts.isFunctionDeclaration(node) && node.name) info.wrappers.animatedImageComponent = node.name.text;
          else if (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) info.wrappers.animatedImageComponent = node.parent.name.text;
        }
        if (keys.includes("statusBadge") && keys.includes("src") && keys.includes("variant")) {
          const name = (ts.isFunctionDeclaration(node) && node.name) ? node.name.text :
            (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) ? node.parent.name.text : null;
          if (name) info.wrappers.avatarComponent = name;
        }
      }
    }
    // 3. Detect `Wg`/`ko` (`createElement(X, { data: obs }, e => ...)`) and `nu` (`createElement(X, { array: obs }, (e, i) => ...)`)
    if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === "createElement" && node.arguments.length >= 3) {
      const comp = node.arguments[0];
      const props = node.arguments[1];
      const child = node.arguments[2];
      if (ts.isIdentifier(comp) && ts.isObjectLiteralExpression(props) && (ts.isArrowFunction(child) || ts.isFunctionExpression(child))) {
        const propNames = props.properties.filter(ts.isPropertyAssignment).map(p => getPropNameText(p.name));
        if (propNames.includes("array") && !info.wrappers.facetMap) {
          info.wrappers.facetMap = comp.text;
        }
        if (propNames.includes("data")) {
          // Distinguish `Wg` (With) vs `ko` (Mount): both take `data` + child fn, track both!
          if (!info.wrappers.facetWith) info.wrappers.facetWith = comp.text;
          else if (info.wrappers.facetWith !== comp.text && !info.wrappers.facetMount) info.wrappers.facetMount = comp.text;
        }
      }
    }
    ts.forEachChild(node, detectReactFacetHelpers);
  }
  detectReactFacetHelpers(sf);

  // Pick top caller of facetTokens as useFacetHook
  let bestUseFacet = null, bestCnt = 0;
  for (const [fn, cnt] of Object.entries(useFacetCounts)) {
    if (cnt > bestCnt) { bestCnt = cnt; bestUseFacet = fn; }
  }
  info.wrappers.useFacetHook = bestUseFacet;

  // Detect helper wrappers returning a query/facet directly (e.g., `const Zee = () => lr("...")`, `const Jde = e => dr("...", e)`, `const Go = e => lr("core.featureToggle", e)`)
  // Also detect `hC(fn, [facet1, facet2])` derived facet tokens!
  function discoverDerivedTokensAndHooks(node) {
    // Pattern A: `const X = (...) => lr("Q", ...)` or `function X(...) { return lr("Q", ...); }`
    let sym = null, fnNode = null;
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer) {
      const init = unwrapParens(node.initializer);
      if (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) {
        sym = node.name.text;
        fnNode = init;
      }
    } else if (ts.isFunctionDeclaration(node) && node.name) {
      sym = node.name.text;
      fnNode = node;
    }
    if (sym && fnNode) {
      let retExpr = null;
      if (ts.isArrowFunction(fnNode) && !ts.isBlock(fnNode.body)) {
        retExpr = unwrapParens(fnNode.body);
      } else if (fnNode.body && ts.isBlock(fnNode.body) && fnNode.body.statements.length === 1 && ts.isReturnStatement(fnNode.body.statements[0])) {
        retExpr = unwrapParens(fnNode.body.statements[0].expression);
      }
      if (retExpr && ts.isCallExpression(retExpr) && ts.isIdentifier(retExpr.expression)) {
        const callee = retExpr.expression.text;
        const a0 = retExpr.arguments[0] ? getStringLiteral(retExpr.arguments[0], strConsts) : null;
        if ((callee === info.wrappers.queryHook || callee === info.wrappers.queryReactiveHook) && a0) {
          queryHooks.set(sym, { kind: "query", name: a0, path: [] });
          if (a0 === "core.featureToggle" || a0 === "core.flightingToggle" || a0 === "core.staticFeatureFlag") {
            featureToggleWrappers.set(sym, a0);
          }
        } else if (queryHooks.has(callee)) {
          queryHooks.set(sym, queryHooks.get(callee));
        } else if (callee === info.wrappers.useFacetHook && retExpr.arguments[0] && ts.isIdentifier(retExpr.arguments[0]) && facetTokens.has(retExpr.arguments[0].text)) {
          queryHooks.set(sym, facetTokens.get(retExpr.arguments[0].text));
        } else if (combinatorSet.has(callee) && retExpr.arguments.length >= 2 && retExpr.arguments.length <= 4) {
          // Helper returning a combinator projection over `Wo(facetTok)` (e.g., `function eB(){ return T((e,t)=>...e.playerProfiles.find(...), [], [Wo(BD), Wo(PR)]) }`)
          const cb = unwrapParens(retExpr.arguments[0]);
          const depsArr = unwrapParens(retExpr.arguments[retExpr.arguments.length - 1]);
          if ((ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && ts.isArrayLiteralExpression(depsArr)) {
            const depOrigins = depsArr.elements.map(el => {
              el = unwrapParens(el);
              if (ts.isIdentifier(el) && facetTokens.has(el.text)) return facetTokens.get(el.text);
              if (ts.isCallExpression(el) && ts.isIdentifier(el.expression)) {
                const efn = el.expression.text;
                if (efn === info.wrappers.useFacetHook && el.arguments[0] && ts.isIdentifier(el.arguments[0]) && facetTokens.has(el.arguments[0].text)) {
                  return facetTokens.get(el.arguments[0].text);
                }
                if (queryHooks.has(efn)) return queryHooks.get(efn);
              }
              return null;
            });
            if (depOrigins.some(Boolean)) {
              const proj = inferProjection(cb, depOrigins);
              if (proj) queryHooks.set(sym, proj);
            }
          }
        }
      }
    }

    // Pattern B: `const X = hC(e => e.sub, [facetTok])` or `const X = vC(arg => [cb, [facetTok]])`
    if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer && ts.isCallExpression(node.initializer)) {
      const call = node.initializer;
      if (ts.isIdentifier(call.expression) && info.wrappers.derivedFacetCombinators.includes(call.expression.text)) {
        if (call.arguments.length >= 2) {
          const cb = unwrapParens(call.arguments[0]);
          const depsArr = unwrapParens(call.arguments[1]);
          if ((ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && ts.isArrayLiteralExpression(depsArr)) {
            const depOrigins = depsArr.elements.map(el => ts.isIdentifier(el) ? facetTokens.get(el.text) || null : null);
            const proj = inferProjection(cb, depOrigins);
            if (proj) facetTokens.set(node.name.text, proj);
          }
        } else if (call.arguments.length === 1) {
          // `vC(arg => [cb, [dep1, dep2]])` -> parameterized derived facet factory!
          const outer = unwrapParens(call.arguments[0]);
          if ((ts.isArrowFunction(outer) || ts.isFunctionExpression(outer))) {
            let tupleExpr = null;
            if (ts.isArrowFunction(outer) && !ts.isBlock(outer.body)) tupleExpr = unwrapParens(outer.body);
            else if (outer.body && ts.isBlock(outer.body) && outer.body.statements.length > 0 && ts.isReturnStatement(outer.body.statements[outer.body.statements.length - 1])) {
              tupleExpr = unwrapParens(outer.body.statements[outer.body.statements.length - 1].expression);
            }
            if (tupleExpr && ts.isArrayLiteralExpression(tupleExpr) && tupleExpr.elements.length >= 2) {
              const cb = unwrapParens(tupleExpr.elements[0]);
              const depsArr = unwrapParens(tupleExpr.elements[1]);
              if ((ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && ts.isArrayLiteralExpression(depsArr)) {
                const depOrigins = depsArr.elements.map(el => ts.isIdentifier(el) ? facetTokens.get(el.text) || null : null);
                const proj = inferProjection(cb, depOrigins);
                if (proj) queryHooks.set(node.name.text, proj); // `X(arg)` returns derived facet token -> `Wo(X(arg))`!
              }
            }
          }
        }
      }
    }

    // Pattern C: Feature toggle wrapper calls `Go("vanilla.xyz")`
    ts.forEachChild(node, discoverDerivedTokensAndHooks);
  }

  // Helper: given a callback `(e, t) => e.foo.bar` and origins for its params, infer returned projection origin if simple
  function inferProjection(fnNode, paramOrigins) {
    if (!fnNode) return null;
    const localMap = new Map();
    fnNode.parameters.forEach((p, idx) => {
      if (ts.isIdentifier(p.name) && paramOrigins[idx]) {
        localMap.set(p.name.text, paramOrigins[idx]);
      }
    });
    let retExpr = null;
    if (ts.isArrowFunction(fnNode) && !ts.isBlock(fnNode.body)) {
      retExpr = unwrapParens(fnNode.body);
    } else if (fnNode.body && ts.isBlock(fnNode.body)) {
      const stmts = fnNode.body.statements;
      if (stmts.length > 0 && ts.isReturnStatement(stmts[stmts.length - 1])) {
        retExpr = unwrapParens(stmts[stmts.length - 1].expression);
      }
    }
    if (!retExpr) return null;
    return resolveExprOriginSimple(retExpr, localMap);
  }

  function resolveExprOriginSimple(expr, scopeMap) {
    expr = unwrapParens(expr);
    if (!expr) return null;
    if (ts.isIdentifier(expr)) return scopeMap.get(expr.text) || null;
    if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.EqualsToken && ts.isIdentifier(expr.left)) {
      const rhs = resolveExprOriginSimple(expr.right, scopeMap);
      if (rhs) scopeMap.set(expr.left.text, rhs);
      return rhs;
    }
    if (ts.isPropertyAccessExpression(expr)) {
      const base = resolveExprOriginSimple(expr.expression, scopeMap);
      if (!base) return null;
      const prop = expr.name.text;
      if (base.kind === "__obj__") return base.fields[prop] || null;
      if (JS_BUILTIN_PROPS.has(prop)) return null;
      return extendOrigin(base, prop);
    }
    if (ts.isElementAccessExpression(expr)) {
      const base = resolveExprOriginSimple(expr.expression, scopeMap);
      if (!base || base.kind === "__obj__") return null;
      return extendOrigin(base, "[]");
    }
    // Object literal projection: `({ isLoaded: n, achievement: yC(t.data.achievements, ...) })`
    if (ts.isObjectLiteralExpression(expr)) {
      const fields = {};
      let any = false;
      for (const p of expr.properties) {
        if (ts.isPropertyAssignment(p)) {
          const k = getPropNameText(p.name);
          if (!k) continue;
          const v = resolveExprOriginSimple(p.initializer, scopeMap);
          if (v) { fields[k] = v; any = true; }
        } else if (ts.isShorthandPropertyAssignment(p)) {
          const k = p.name.text;
          const v = scopeMap.get(k);
          if (v) { fields[k] = v; any = true; }
        }
      }
      return any ? { kind: "__obj__", fields } : null;
    }
    // Array-find helper `yC(arr, pred)` and array-bucket helper `YC(arr)`
    if (ts.isCallExpression(expr) && ts.isIdentifier(expr.expression) && expr.arguments.length >= 1) {
      const fn = expr.expression.text;
      if (arrayFindHelpers.has(fn)) {
        const arg0 = resolveExprOriginSimple(expr.arguments[0], scopeMap);
        if (arg0 && arg0.kind !== "__obj__") return extendOrigin(arg0, "[]");
      }
      if (arrayBucketHelpers.has(fn)) {
        const arg0 = resolveExprOriginSimple(expr.arguments[0], scopeMap);
        if (arg0 && arg0.kind !== "__obj__") {
          const fields = {};
          for (const bk of arrayBucketHelpers.get(fn)) fields[bk] = arg0;
          return { kind: "__obj__", fields };
        }
      }
    }
    // `e.arr.slice().filter(...).sort(...)` or `e.arr.find(...)`
    if (ts.isCallExpression(expr) && ts.isPropertyAccessExpression(expr.expression)) {
      const mname = expr.expression.name.text;
      const base = resolveExprOriginSimple(expr.expression.expression, scopeMap);
      if (!base || base.kind === "__obj__") return null;
      if (mname === "find" || mname === "findLast" || mname === "at") {
        return extendOrigin(base, "[]");
      }
      if (mname === "filter" || mname === "slice" || mname === "sort" || mname === "reverse" || mname === "concat") {
        return base;
      }
    }
    // Logical OR fallback: `e.playerProfiles.find(...) || null`
    if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.BarBarToken) {
      return resolveExprOriginSimple(expr.left, scopeMap) || resolveExprOriginSimple(expr.right, scopeMap);
    }
    // IIFE returning element of array: `(function(e,t,n){ ... e.find(...) })(e.inboxMessages, n, a)`
    if (ts.isCallExpression(expr)) {
      const callee = unwrapParens(expr.expression);
      if ((ts.isFunctionExpression(callee) || ts.isArrowFunction(callee)) && expr.arguments.length >= 1) {
        const arg0Orig = resolveExprOriginSimple(expr.arguments[0], scopeMap);
        if (arg0Orig && arg0Orig.kind !== "__obj__") {
          const bodySrc = code.slice(callee.body.pos, callee.body.end);
          if (bodySrc.includes(".find(") || bodySrc.includes("[0]")) {
            return extendOrigin(arg0Orig, "[]");
          }
        }
      }
    }
    // Babel optional chaining / nullish fallback: `null !== (t = expr) && void 0 !== t ? t : fallback`
    if (ts.isConditionalExpression(expr)) {
      // Scan condition for `(t = expr)` bindings!
      function scanCondAssigns(c) {
        c = unwrapParens(c);
        if (!c) return;
        if (ts.isBinaryExpression(c)) {
          if (c.operatorToken.kind === ts.SyntaxKind.EqualsToken && ts.isIdentifier(c.left)) {
            const rhs = resolveExprOriginSimple(c.right, scopeMap);
            if (rhs) scopeMap.set(c.left.text, rhs);
          } else {
            scanCondAssigns(c.left);
            scanCondAssigns(c.right);
          }
        }
      }
      scanCondAssigns(expr.condition);
      const o1 = resolveExprOriginSimple(expr.whenTrue, scopeMap);
      if (o1) return o1;
      const o2 = resolveExprOriginSimple(expr.whenFalse, scopeMap);
      if (o2) return o2;
    }
    if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken) {
      return resolveExprOriginSimple(expr.left, scopeMap) || resolveExprOriginSimple(expr.right, scopeMap);
    }
    if (ts.isSpreadElement(expr)) {
      return resolveExprOriginSimple(expr.expression, scopeMap);
    }
    if (ts.isArrayLiteralExpression(expr) && expr.elements.length === 1 && ts.isSpreadElement(expr.elements[0])) {
      return resolveExprOriginSimple(expr.elements[0].expression, scopeMap);
    }
    return null;
  }

  // Run derived-token discovery twice so chains like `ZC -> ew -> tw` and `eB()` resolve completely
  discoverDerivedTokensAndHooks(sf);
  discoverDerivedTokensAndHooks(sf);
  // Record feature toggle sample args
  function recordFeatureToggleCalls(node) {
    if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && featureToggleWrappers.has(node.expression.text)) {
      const qname = featureToggleWrappers.get(node.expression.text);
      const a0 = node.arguments[0] ? getStringLiteral(node.arguments[0], strConsts) : null;
      if (a0) {
        const q = ensureTarget("query", qname);
        if (q.sampleArgs.size < 20) q.sampleArgs.add(a0);
      }
    }
    ts.forEachChild(node, recordFeatureToggleCalls);
  }
  recordFeatureToggleCalls(sf);
  info.wrappers.facetCombinators = [...combinatorSet].sort();

  // -------------------------------------------------------------------------
  // Pass 1..3: Scope-Aware Inter-Procedural AST Data-Flow Walk
  // -------------------------------------------------------------------------
  // Monomorphic + Domain-Compatible Shared-DTO Inter-Procedural Propagation:
  // 1) Monomorphic (1 target): always propagates cleanly.
  // 2) Domain-compatible shared DTO (2..4 targets sharing domain family, e.g.
  //    `vanilla.achievements` + `vanilla.playerAchievements` in `rX`, or
  //    `vanilla.social.*` in `GMe`): propagates to ALL compatible targets as a multi-origin,
  //    while generic UI props/atoms remain strictly blocked (zero cross-domain leakage!).
  const GENERIC_UI_PROPS = new Set([
    "children", "className", "style", "onClick", "onPress", "onChange", "onClose", "onFocus", "onBlur",
    "label", "text", "title", "subtitle", "description", "value", "src", "imgSrc", "disabled",
    "hide", "when", "visible", "loading", "isLoading", "error", "id", "name", "key", "index",
    "variant", "size", "type", "narrationText", "gamepadAlias", "listLength"
  ]);
  const compPropOriginSets = new Map(); // compSym -> Map<propName, Map<sig, Origin>>
  const fnArgOriginSets = new Map();    // fnSym -> Map<paramIdx, Map<sig, Origin>>

  function originTargets(origin) {
    if (!origin) return [];
    if (origin.kind === "__multi__") return origin.origins;
    if (origin.kind === "__obj__") return [];
    return [origin];
  }

  function areDomainCompatible(origins) {
    if (origins.length < 2 || origins.length > 4) return false;
    const names = origins.map(o => o.name);
    // Check shared 2-segment prefix (e.g. `vanilla.social.*`, `vanilla.realmsStories.*`, `vanilla.menus.settings*`)
    const pref2 = names.map(n => n.split(".").slice(0, 2).join("."));
    if (new Set(pref2).size === 1 && pref2[0] !== "vanilla" && pref2[0].includes(".")) return true;
    // Check shared domain family suffix/keyword (e.g. achievements + playerAchievements, screenshotGallery + playerShowcasedGallery)
    const families = ["achievements", "gallery", "screenshot", "realms", "inbox", "settings", "world", "social", "profile"];
    for (const fam of families) {
      if (names.every(n => n.toLowerCase().includes(fam))) return true;
    }
    return false;
  }

  function addOriginToMap(map, key, origin) {
    if (!map.has(key)) map.set(key, new Map());
    const sigMap = map.get(key);
    for (const o of originTargets(origin)) {
      const sig = `${o.kind}:${o.name}|${o.path.join(".")}`;
      if (!sigMap.has(sig)) sigMap.set(sig, o);
    }
  }

  function addCompPropOrigin(compSym, propName, origin) {
    if (!compSym || compSym.length < 2 || !propName || !origin || origin.kind === "__obj__") return;
    if (compSym === info.wrappers.imageComponent || compSym === info.wrappers.animatedImageComponent || compSym === info.wrappers.avatarComponent) return;
    if (!compPropOriginSets.has(compSym)) compPropOriginSets.set(compSym, new Map());
    addOriginToMap(compPropOriginSets.get(compSym), propName, origin);
  }

  function addFnArgOrigin(fnSym, idx, origin) {
    if (!fnSym || fnSym.length < 2 || !origin || origin.kind === "__obj__") return;
    if (!fnArgOriginSets.has(fnSym)) fnArgOriginSets.set(fnSym, new Map());
    addOriginToMap(fnArgOriginSets.get(fnSym), idx, origin);
  }

  function resolveOriginSet(sigMap, allowMulti) {
    if (!sigMap || sigMap.size === 0) return null;
    const all = [...sigMap.values()];
    const distinctTargets = new Set(all.map(o => `${o.kind}:${o.name}`));
    if (distinctTargets.size === 1) {
      return all.length === 1 ? all[0] : { kind: "__multi__", origins: all.slice(0, 4) };
    }
    if (allowMulti && distinctTargets.size <= 4) {
      // Deduplicate by target+path
      if (areDomainCompatible(all)) {
        return { kind: "__multi__", origins: all };
      }
    }
    return null;
  }

  function getMonoCompProp(compSym, propName) {
    const m = compPropOriginSets.get(compSym);
    if (!m || !m.has(propName)) return null;
    return resolveOriginSet(m.get(propName), !GENERIC_UI_PROPS.has(propName));
  }

  function getMonoFnArg(fnSym, idx) {
    const m = fnArgOriginSets.get(fnSym);
    if (!m || !m.has(idx)) return null;
    return resolveOriginSet(m.get(idx), true);
  }

  function extendOrigin(base, seg) {
    if (!base) return null;
    if (base.kind === "__obj__") return base.fields[seg] || null;
    if (base.kind === "__multi__") {
      return { kind: "__multi__", origins: base.origins.map(o => ({ kind: o.kind, name: o.name, path: o.path.concat(seg) })) };
    }
    return { kind: base.kind, name: base.name, path: base.path.concat(seg) };
  }

  function recordOriginProp(origin, typeHint) {
    for (const o of originTargets(origin)) {
      if (o.path.length > 0) recordProp(o.kind, o.name, o.path, typeHint);
    }
  }

  function forEachOriginProp(origin, fn) {
    for (const o of originTargets(origin)) {
      if (o.path.length > 0) {
        const p = ensureProp(o.kind, o.name, o.path);
        if (p) fn(p, o);
      }
    }
  }

  function recordOriginMethod(base, mname, argCount) {
    for (const o of originTargets(base)) {
      recordMethod(o.kind, o.name, o.path.concat(mname), argCount);
    }
  }

  // Extract CSS class strings from an AST expression (literal, const ref, `yo()(...)`, template)
  function extractCssClasses(expr) {
    const out = [];
    function scan(n) {
      if (!n) return;
      if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) {
        for (const tok of n.text.split(/\s+/)) {
          if (tok) out.push(tok);
        }
      } else if (ts.isIdentifier(n)) {
        const c = classConsts[n.text];
        if (typeof c === "string") out.push(c);
      } else if (ts.isPropertyAccessExpression(n) && ts.isIdentifier(n.expression)) {
        const c = classConsts[n.expression.text];
        if (c && typeof c === "object" && c[n.name.text]) out.push(c[n.name.text]);
      } else if (ts.isObjectLiteralExpression(n)) {
        for (const p of n.properties) {
          if (ts.isPropertyAssignment(p)) {
            if (ts.isComputedPropertyName(p.name)) scan(p.name.expression);
            else {
              const k = getPropNameText(p.name);
              if (k) out.push(k);
            }
          }
        }
      } else if (ts.isCallExpression(n)) {
        for (const a of n.arguments) scan(a);
      } else if (ts.isConditionalExpression(n)) {
        scan(n.whenTrue);
        scan(n.whenFalse);
      } else if (ts.isTemplateExpression(n)) {
        if (n.head.text.trim()) out.push(...n.head.text.trim().split(/\s+/));
        for (const sp of n.templateSpans) {
          scan(sp.expression);
          if (sp.literal.text.trim()) out.push(...sp.literal.text.trim().split(/\s+/));
        }
      }
    }
    scan(expr);
    return [...new Set(out)];
  }

  function extractAspectRatioProp(expr) {
    if (!expr) return null;
    const raw = code.slice(expr.pos, expr.end).trim();
    const m = /AspectRatio\["([^"]+)"\]/.exec(raw);
    if (m) return m[1];
    if (raw.includes('"16:9"') || raw.includes("'16:9'")) return "16:9";
    if (raw.includes('"1:1"') || raw.includes("'1:1'")) return "1:1";
    if (raw.includes('"10:3"') || raw.includes("'10:3'")) return "10:3";
    const mw = /width\s*:\s*([\d.]+)\s*,\s*height\s*:\s*([\d.]+)/.exec(raw);
    if (mw) {
      const r = parseFloat(mw[1]) / parseFloat(mw[2]);
      if (Math.abs(r - 1) <= 0.1) return "1:1";
      if (Math.abs(r - 16 / 9) <= 0.25) return "16:9";
      return `${mw[1]}:${mw[2]}`;
    }
    const mh = /height\s*:\s*([\d.]+)\s*,\s*width\s*:\s*([\d.]+)/.exec(raw);
    if (mh) {
      const r = parseFloat(mh[2]) / parseFloat(mh[1]);
      if (Math.abs(r - 1) <= 0.1) return "1:1";
      if (Math.abs(r - 16 / 9) <= 0.25) return "16:9";
      return `${mh[2]}:${mh[1]}`;
    }
    return null;
  }

  const seenImageRecords = new Set();
  function recordImageUsage(origin, aspectInfo, componentName, cssClass) {
    for (const o of originTargets(origin)) {
      if (!o || o.path.length === 0) continue;
      const propEntry = ensureProp(o.kind, o.name, o.path);
      if (propEntry) propEntry.types.add("image_url");
      const sig = `${o.kind}|${o.name}|${o.path.join(".")}|${aspectInfo.ratio}|${componentName}|${cssClass || ""}`;
      if (seenImageRecords.has(sig)) continue;
      seenImageRecords.add(sig);
      if (propEntry) propEntry.imageContainers.push({
        ratio: aspectInfo.ratio,
        component: componentName,
        cssClass: cssClass || null,
        width: aspectInfo.width || null,
        height: aspectInfo.height || null,
      });
      info.imageUsages.push({
        targetKind: o.kind,
        targetName: o.name,
        property: o.path.join("."),
        containerRatio: aspectInfo.ratio,
        component: componentName,
        cssClass: cssClass || null,
        width: aspectInfo.width || null,
        height: aspectInfo.height || null,
      });
    }
  }

  function runDataFlowPass(passIdx) {
    const useInterProc = passIdx >= 1;
    const isFinalPass = passIdx === 3;

    class Scope {
      constructor(parent) {
        this.parent = parent;
        this.vars = new Map(); // varName -> Origin | null (null explicitly shadows outer binding!)
      }
      set(k, v) { if (k) this.vars.set(k, v || null); }
      get(k) {
        if (this.vars.has(k)) return this.vars.get(k);
        return this.parent ? this.parent.get(k) : null;
      }
    }

    const rootScope = new Scope(null);

    function shadowPattern(pat, scope) {
      if (!pat) return;
      if (ts.isIdentifier(pat)) {
        scope.set(pat.text, null);
      } else if (ts.isObjectBindingPattern(pat) || ts.isArrayBindingPattern(pat)) {
        for (const el of pat.elements) {
          if (ts.isBindingElement(el)) shadowPattern(el.name, scope);
        }
      }
    }

    function bindPattern(pat, origin, scope) {
      if (!pat) return;
      if (!origin) { shadowPattern(pat, scope); return; }
      if (ts.isIdentifier(pat)) {
        scope.set(pat.text, origin);
      } else if (ts.isObjectBindingPattern(pat)) {
        for (const el of pat.elements) {
          if (el.dotDotDotToken) continue;
          const propKey = el.propertyName ? getPropNameText(el.propertyName) : (ts.isIdentifier(el.name) ? el.name.text : null);
          if (!propKey) { shadowPattern(el.name, scope); continue; }
          if (origin.kind === "__obj__") {
            const fieldOrig = origin.fields[propKey] || null;
            bindPattern(el.name, fieldOrig, scope);
            continue;
          }
          if (JS_BUILTIN_PROPS.has(propKey)) { shadowPattern(el.name, scope); continue; }
          const subOrigin = extendOrigin(origin, propKey);
          recordOriginProp(subOrigin, null);
          bindPattern(el.name, subOrigin, scope);
        }
      } else if (ts.isArrayBindingPattern(pat)) {
        for (const el of pat.elements) {
          if (ts.isBindingElement(el)) {
            const subOrigin = extendOrigin(origin, "[]");
            bindPattern(el.name, subOrigin, scope);
          }
        }
      }
    }

    function resolveOrigin(expr, scope) {
      expr = unwrapParens(expr);
      if (!expr) return null;

      if (ts.isIdentifier(expr)) {
        return scope.get(expr.text);
      }

      // Assignment inside Babel optional chaining: `(t = e.foo)`
      if (ts.isBinaryExpression(expr) && expr.operatorToken.kind === ts.SyntaxKind.EqualsToken && ts.isIdentifier(expr.left)) {
        const rhs = resolveOrigin(expr.right, scope);
        if (rhs) scope.set(expr.left.text, rhs);
        return rhs;
      }

      // Property access: `x.prop`
      if (ts.isPropertyAccessExpression(expr)) {
        const base = resolveOrigin(expr.expression, scope);
        if (!base) return null;
        const prop = expr.name.text;
        if (base.kind === "__obj__") return base.fields[prop] || null;
        if (JS_BUILTIN_PROPS.has(prop)) return null;
        const sub = extendOrigin(base, prop);
        if (expr.questionDotToken) {
          forEachOriginProp(base, p => p.nullableChecks.add("optional_chain"));
        }
        return sub;
      }

      // Element access: `x[i]` or `x["literal"]`
      if (ts.isElementAccessExpression(expr)) {
        const base = resolveOrigin(expr.expression, scope);
        if (!base) return null;
        const litKey = getStringLiteral(expr.argumentExpression, null);
        if (litKey !== null) {
          if (base.kind === "__obj__") return base.fields[litKey] || null;
          if (!JS_BUILTIN_PROPS.has(litKey)) return extendOrigin(base, litKey);
        }
        if (base.kind === "__obj__") return null;
        return extendOrigin(base, "[]");
      }

      // Call expressions
      if (ts.isCallExpression(expr)) {
        // 1. Direct identifier call
        if (ts.isIdentifier(expr.expression)) {
          const fn = expr.expression.text;
          const a0 = expr.arguments[0] ? getStringLiteral(expr.arguments[0], strConsts) : null;
          // `Wo(facetToken)` or `Wo(derivedFactory(arg))`
          if (fn === info.wrappers.useFacetHook && expr.arguments.length >= 1) {
            const arg0 = unwrapParens(expr.arguments[0]);
            if (ts.isIdentifier(arg0) && facetTokens.has(arg0.text)) return facetTokens.get(arg0.text);
            const argOrig = resolveOrigin(arg0, scope);
            if (argOrig) return argOrig;
          }
          // `lr("Q", ...)` / `dr("Q", ...)` / `it("Q", ...)`
          if ((fn === info.wrappers.queryHook || fn === info.wrappers.queryReactiveHook || info.wrappers.solidQueryHooks.includes(fn)) && a0) {
            return { kind: "query", name: a0, path: [] };
          }
          // Known query hook (`Zee()`, `Jde(x)`, `eB()`, `or("...")` result, `vC(...)` factory)
          if (queryHooks.has(fn)) {
            return queryHooks.get(fn);
          }
          // Array find / bucket helpers (`yC(arr, pred)`, `YC(arr)`)
          if (arrayFindHelpers.has(fn) && expr.arguments.length >= 1) {
            const arrOrig = resolveOrigin(expr.arguments[0], scope);
            if (arrOrig && arrOrig.kind !== "__obj__") return extendOrigin(arrOrig, "[]");
          }
          if (arrayBucketHelpers.has(fn) && expr.arguments.length >= 1) {
            const arrOrig = resolveOrigin(expr.arguments[0], scope);
            if (arrOrig && arrOrig.kind !== "__obj__") {
              const fields = {};
              for (const bk of arrayBucketHelpers.get(fn)) fields[bk] = arrOrig;
              return { kind: "__obj__", fields };
            }
          }
          // `p(obs)` unwrap or `Q(obs)` wrap
          if ((facetUnwrapSet.has(fn) || facetWrapSet.has(fn)) && expr.arguments.length >= 1) {
            return resolveOrigin(expr.arguments[0], scope);
          }
          // `T(cb, deps, [obs1, obs2])` / `k(cb, deps, [obs...])` / `hC(cb, [tok...])` -> projection!
          if (expr.arguments.length >= 2 && expr.arguments.length <= 4) {
            const cb = unwrapParens(expr.arguments[0]);
            const lastArg = unwrapParens(expr.arguments[expr.arguments.length - 1]);
            if ((ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && ts.isArrayLiteralExpression(lastArg)) {
              const depOrigins = lastArg.elements.map(el => {
                if (ts.isIdentifier(el) && facetTokens.has(el.text)) return facetTokens.get(el.text);
                return resolveOrigin(el, scope);
              });
              if (depOrigins.some(Boolean)) {
                const proj = inferProjection(cb, depOrigins);
                if (proj) return proj;
              }
            }
          }
        }
        // 2. Method call on origin: `arr.find(...)`, `arr.filter(...)`, `arr.slice()`, `arr.sort(...)`
        if (ts.isPropertyAccessExpression(expr.expression)) {
          const base = resolveOrigin(expr.expression.expression, scope);
          const mname = expr.expression.name.text;
          if (base && base.kind !== "__obj__") {
            if (mname === "find" || mname === "findLast" || mname === "at") {
              return extendOrigin(base, "[]");
            }
            if (ARRAY_PASS_METHODS.has(mname) || mname === "filter" || mname === "sort") {
              return base;
            }
          }
        }
        // 3. IIFE or `((...e) => lr("Q", ...e))(...)`
        const innerCallee = unwrapParens(expr.expression);
        if (ts.isArrowFunction(innerCallee) && !ts.isBlock(innerCallee.body)) {
          const bodyCall = unwrapParens(innerCallee.body);
          if (ts.isCallExpression(bodyCall) && ts.isIdentifier(bodyCall.expression)) {
            const fn = bodyCall.expression.text;
            const a0 = bodyCall.arguments[0] ? getStringLiteral(bodyCall.arguments[0], strConsts) : null;
            if ((fn === info.wrappers.queryHook || fn === info.wrappers.queryReactiveHook) && a0) {
              return { kind: "query", name: a0, path: [] };
            }
          }
        }
        // 4. IIFE taking origin array and returning element: `(function(e,t,n){...})(e.inboxMessages, n, a)`
        if ((ts.isFunctionExpression(innerCallee) || ts.isArrowFunction(innerCallee)) && expr.arguments.length >= 1) {
          const arg0Orig = resolveOrigin(expr.arguments[0], scope);
          if (arg0Orig && arg0Orig.kind !== "__obj__") {
            const bodySrc = code.slice(innerCallee.body.pos, innerCallee.body.end);
            if (bodySrc.includes(".find(") || bodySrc.includes("[0]")) {
              return extendOrigin(arg0Orig, "[]");
            }
          }
        }
      }

      // Conditional: `null === (t = e.a) || void 0 === t ? void 0 : t.b` or `null !== (t = e.a) && void 0 !== t ? t : ""`
      if (ts.isConditionalExpression(expr)) {
        resolveNullCheckTempBindings(expr.condition, scope);
        const o1 = resolveOrigin(expr.whenTrue, scope);
        if (o1) return o1;
        return resolveOrigin(expr.whenFalse, scope);
      }
      if (ts.isBinaryExpression(expr) && (expr.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken || expr.operatorToken.kind === ts.SyntaxKind.BarBarToken)) {
        return resolveOrigin(expr.left, scope) || resolveOrigin(expr.right, scope);
      }

      return null;
    }

    // Bind `(t = expr)` temps inside Babel optional-chaining/nullish conditions and record nullable checks
    function resolveNullCheckTempBindings(cond, scope) {
      if (!cond) return;
      if (ts.isBinaryExpression(cond)) {
        const op = cond.operatorToken.kind;
        if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.AmpersandAmpersandToken) {
          resolveNullCheckTempBindings(cond.left, scope);
          resolveNullCheckTempBindings(cond.right, scope);
          return;
        }
        const checkOpMap = {
          [ts.SyntaxKind.EqualsEqualsToken]: "==",
          [ts.SyntaxKind.ExclamationEqualsToken]: "!=",
          [ts.SyntaxKind.EqualsEqualsEqualsToken]: "===",
          [ts.SyntaxKind.ExclamationEqualsEqualsToken]: "!==",
        };
        const opStr = checkOpMap[op];
        if (opStr) {
          const L = unwrapParens(cond.left);
          const R = unwrapParens(cond.right);
          let targetExpr = null, checkKind = null;
          if (isNullNode(L)) { targetExpr = R; checkKind = `null ${opStr}`; }
          else if (isNullNode(R)) { targetExpr = L; checkKind = `${opStr} null`; }
          else if (isUndefinedNode(L)) { targetExpr = R; checkKind = `void0 ${opStr}`; }
          else if (isUndefinedNode(R)) { targetExpr = L; checkKind = `${opStr} void0`; }
          else if (isEmptyStringNode(L)) { targetExpr = R; checkKind = `"" ${opStr}`; }
          else if (isEmptyStringNode(R)) { targetExpr = L; checkKind = `${opStr} ""`; }

          if (targetExpr) {
            const orig = resolveOrigin(targetExpr, scope);
            if (orig) {
              recordOriginProp(orig, checkKind.includes('""') ? "string" : null);
              forEachOriginProp(orig, p => {
                if (checkKind.includes('""')) p.emptyStringChecks.add(checkKind);
                else p.nullableChecks.add(checkKind);
              });
            }
          }
        }
      }
    }

    function walkNode(node, scope) {
      if (!node) return;

      // Skip non-protocol webpack vendor modules (React, ReactDOM Fiber reconciler, lodash, etc.)
      if (ts.isMethodDeclaration(node) && ts.isNumericLiteral(node.name) && node.parent && ts.isObjectLiteralExpression(node.parent)) {
        if (!isProtocolContainingWebpackModule(node, code)) return;
      }

      // 1. Function / ArrowFunction creates a new lexical scope and SHADOWS all its parameters!
      if (ts.isFunctionDeclaration(node) || ts.isFunctionExpression(node) || ts.isArrowFunction(node)) {
        const fnScope = new Scope(scope);
        for (const p of node.parameters) shadowPattern(p.name, fnScope);

        const fnName = (ts.isFunctionDeclaration(node) && node.name) ? node.name.text :
          (node.parent && ts.isVariableDeclaration(node.parent) && ts.isIdentifier(node.parent.name)) ? node.parent.name.text : null;
        const scopedFnKey = fnName ? (getModuleKey(node) + "::" + fnName) : null;

        if (useInterProc && fnName && fnName.length >= 2) {
          if (compPropOriginSets.has(scopedFnKey) && node.parameters.length >= 1) {
            const p0 = node.parameters[0].name;
            if (ts.isObjectBindingPattern(p0)) {
              for (const el of p0.elements) {
                const propKey = el.propertyName ? getPropNameText(el.propertyName) : (ts.isIdentifier(el.name) ? el.name.text : null);
                const mono = propKey ? getMonoCompProp(scopedFnKey, propKey) : null;
                if (mono) bindPattern(el.name, mono, fnScope);
              }
            }
          }
          if (fnArgOriginSets.has(scopedFnKey)) {
            node.parameters.forEach((p, idx) => {
              const mono = getMonoFnArg(scopedFnKey, idx);
              if (mono) bindPattern(p.name, mono, fnScope);
            });
          }
        }
        walkNode(node.body, fnScope);
        return;
      }

      // 2. Variable declaration: `const a = expr;` or `const { x, y } = expr;` (shadow if unknown!)
      if (ts.isVariableDeclaration(node)) {
        if (node.initializer) {
          walkNode(node.initializer, scope);
          const orig = resolveOrigin(node.initializer, scope);
          bindPattern(node.name, orig, scope);
        } else {
          shadowPattern(node.name, scope);
        }
        return;
      }

      // 3. For-of / For-in / CatchClause lexical shadowing
      if (ts.isForOfStatement(node)) {
        walkNode(node.expression, scope);
        const loopScope = new Scope(scope);
        const orig = resolveOrigin(node.expression, scope);
        if (ts.isVariableDeclarationList(node.initializer) && node.initializer.declarations.length === 1) {
          const itemOrig = (orig && orig.kind !== "__obj__") ? extendOrigin(orig, "[]") : null;
          bindPattern(node.initializer.declarations[0].name, itemOrig, loopScope);
        }
        walkNode(node.statement, loopScope);
        return;
      }
      if (ts.isCatchClause(node)) {
        const catchScope = new Scope(scope);
        if (node.variableDeclaration) shadowPattern(node.variableDeclaration.name, catchScope);
        walkNode(node.block, catchScope);
        return;
      }

      // 4. Binary expressions: nullable checks, enum comparisons, writes (`x.prop = val`), string/number hints
      if (ts.isBinaryExpression(node)) {
        const op = node.operatorToken.kind;
        // Write check: `x.prop = val`
        if (op === ts.SyntaxKind.EqualsToken) {
          if (ts.isPropertyAccessExpression(node.left)) {
            const base = resolveOrigin(node.left.expression, scope);
            const prop = node.left.name.text;
            if (base && base.kind !== "__obj__" && !JS_BUILTIN_PROPS.has(prop)) {
              const sub = extendOrigin(base, prop);
              recordOriginProp(sub, null);
              forEachOriginProp(sub, p => { p.writable = true; });
            }
          } else if (ts.isIdentifier(node.left)) {
            const rhs = resolveOrigin(node.right, scope);
            if (rhs) scope.set(node.left.text, rhs);
          }
        }

        resolveNullCheckTempBindings(node, scope);

        if (op === ts.SyntaxKind.QuestionQuestionToken) {
          const lo = resolveOrigin(node.left, scope);
          if (lo) {
            recordOriginProp(lo, null);
            forEachOriginProp(lo, p => p.nullableChecks.add("??"));
          }
        }

        const isEq = op === ts.SyntaxKind.EqualsEqualsToken || op === ts.SyntaxKind.EqualsEqualsEqualsToken ||
                     op === ts.SyntaxKind.ExclamationEqualsToken || op === ts.SyntaxKind.ExclamationEqualsEqualsToken;
        const isRel = op === ts.SyntaxKind.LessThanToken || op === ts.SyntaxKind.GreaterThanToken ||
                      op === ts.SyntaxKind.LessThanEqualsToken || op === ts.SyntaxKind.GreaterThanEqualsToken ||
                      op === ts.SyntaxKind.MinusToken || op === ts.SyntaxKind.AsteriskToken || op === ts.SyntaxKind.SlashToken;
        if (isEq || isRel) {
          const checkSide = (sideA, sideB) => {
            const orig = resolveOrigin(sideA, scope);
            if (!orig) return;
            const b = unwrapParens(sideB);
            if (isRel) {
              recordOriginProp(orig, "number");
            } else if (ts.isNumericLiteral(b) || (ts.isPrefixUnaryExpression(b) && ts.isNumericLiteral(b.operand))) {
              recordOriginProp(orig, "number");
            } else if (ts.isStringLiteral(b)) {
              recordOriginProp(orig, "string");
            } else if (b && (b.kind === ts.SyntaxKind.TrueKeyword || b.kind === ts.SyntaxKind.FalseKeyword)) {
              recordOriginProp(orig, "boolean");
            } else if (ts.isPropertyAccessExpression(b) && ts.isIdentifier(b.expression) && info.tsEnums[b.expression.text]) {
              const enumName = b.expression.text;
              const member = b.name.text;
              const val = info.tsEnums[enumName].members[member];
              recordOriginProp(orig, info.tsEnums[enumName].kind === "string" ? "string" : "number");
              forEachOriginProp(orig, p => p.enumComparisons.add(`${enumName}.${member}=${JSON.stringify(val)}`));
            }
          };
          checkSide(node.left, node.right);
          checkSide(node.right, node.left);
        }

        walkNode(node.left, scope);
        walkNode(node.right, scope);
        return;
      }

      // 5. Switch statement: `switch (e.invStatus) { case pq.ACCEPTED: ... }`
      if (ts.isSwitchStatement(node)) {
        walkNode(node.expression, scope);
        const orig = resolveOrigin(node.expression, scope);
        if (orig) {
          for (const cl of node.caseBlock.clauses) {
            if (ts.isCaseClause(cl)) {
              const e = unwrapParens(cl.expression);
              if (ts.isPropertyAccessExpression(e) && ts.isIdentifier(e.expression) && info.tsEnums[e.expression.text]) {
                const en = e.expression.text, mem = e.name.text;
                forEachOriginProp(orig, p => {
                  p.enumComparisons.add(`${en}.${mem}=${JSON.stringify(info.tsEnums[en].members[mem])}`);
                  p.types.add(info.tsEnums[en].kind === "string" ? "string" : "number");
                });
              } else if (ts.isStringLiteral(e)) {
                forEachOriginProp(orig, p => p.types.add("string"));
              } else if (ts.isNumericLiteral(e)) {
                forEachOriginProp(orig, p => p.types.add("number"));
              }
            }
          }
        }
        walkNode(node.caseBlock, scope);
        return;
      }

      // 6. Prefix `!e.prop` -> boolean hint
      if (ts.isPrefixUnaryExpression(node) && node.operator === ts.SyntaxKind.ExclamationToken) {
        const orig = resolveOrigin(node.operand, scope);
        if (orig) recordOriginProp(orig, "boolean");
        walkNode(node.operand, scope);
        return;
      }

      // 7. Property access: `x.prop` (when NOT the callee of a CallExpression, which is handled in #8)
      if (ts.isPropertyAccessExpression(node)) {
        const isCallee = node.parent && ts.isCallExpression(node.parent) && node.parent.expression === node;
        if (!isCallee) {
          const base = resolveOrigin(node.expression, scope);
          const prop = node.name.text;
          if (base && base.kind !== "__obj__") {
            if (prop === "length") {
              forEachOriginProp(base, p => p.types.add("array_or_string"));
            } else if (!JS_BUILTIN_PROPS.has(prop)) {
              recordOriginProp(extendOrigin(base, prop), null);
            }
          }
        }
        walkNode(node.expression, scope);
        return;
      }

      // 8. Call Expressions:
      //    - Method calls on origins (`x.foo(...)`, `arr.map(item => ...)`)
      //    - React-facet combinators (`T((a,b) => ..., deps, [o1, o2])`, `J(...)`, `ee(...)`, `hC(...)`)
      //    - React.createElement (`<Wg>`, `<nu>`, `<ap>`, `<TY>`, `<gP>`, `<img>`, user components)
      //    - Helper function calls (`fn(obs)`)
      //    - Command calls (`cmdFn(...)`)
      if (ts.isCallExpression(node)) {
        // 8a. `React.createElement(Comp, props, ...children)`
        if (ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === "createElement" && node.arguments.length >= 2) {
          const compExpr = node.arguments[0];
          const propsExpr = unwrapParens(node.arguments[1]);
          const children = node.arguments.slice(2);
          const compName = ts.isIdentifier(compExpr) ? compExpr.text :
            (ts.isStringLiteral(compExpr) ? compExpr.text : null);

          // Walk props object first
          walkNode(propsExpr, scope);

          // Extract prop origins & class/aspect info
          const propOrigMap = {};
          let classExpr = null;
          let aspectExpr = null;
          let styleExpr = null;
          let widthExpr = null;
          let heightExpr = null;
          if (propsExpr && ts.isObjectLiteralExpression(propsExpr)) {
            for (const p of propsExpr.properties) {
              if (ts.isPropertyAssignment(p)) {
                const k = getPropNameText(p.name);
                if (!k) continue;
                const po = resolveOrigin(p.initializer, scope);
                if (po) propOrigMap[k] = po;
                if (k === "className" || k === "imgClass") classExpr = p.initializer;
                if (k === "aspectRatio" || k === "imageAspectRatioOverride") aspectExpr = p.initializer;
                if (k === "style") styleExpr = p.initializer;
                if (k === "width") widthExpr = p.initializer;
                if (k === "height") heightExpr = p.initializer;
              }
            }
          }

          // Detect image rendering components (`<ap>`, `<TY>`, `<img>`, `<gP>`, `<eA>`, `backgroundImage`)
          if (isFinalPass && compName) {
            const isImgComp = compName === info.wrappers.imageComponent || compName === "img";
            const isAnimImg = compName === info.wrappers.animatedImageComponent;
            const isAvatar = compName === info.wrappers.avatarComponent;
            const srcOrig = propOrigMap.src || propOrigMap.imgSrc || propOrigMap.imageSrc || propOrigMap.iconSrc || propOrigMap.image;
            const gifOrig = propOrigMap.gifSrc;

            if (isImgComp || isAnimImg || isAvatar || propOrigMap.imgSrc || propOrigMap.iconSrc) {
              const classes = classExpr ? extractCssClasses(classExpr) : [];
              let aspectInfo = null;
              let matchedCls = null;
              const arProp = extractAspectRatioProp(aspectExpr);
              if (arProp) {
                aspectInfo = { ratio: arProp };
              }
              if (!aspectInfo) {
                for (const c of classes) {
                  const dim = classifyCssDimensions(cssMap[c]);
                  if (dim) { aspectInfo = dim; matchedCls = c; break; }
                }
              }
              if (!aspectInfo && isAvatar) {
                aspectInfo = { ratio: "1:1" };
              }
              if (!aspectInfo && propOrigMap.iconSrc) {
                aspectInfo = { ratio: "1:1" };
              }
              if (!aspectInfo && widthExpr && heightExpr) {
                const wv = parseFloat(code.slice(widthExpr.pos, widthExpr.end));
                const hv = parseFloat(code.slice(heightExpr.pos, heightExpr.end));
                if (!Number.isNaN(wv) && !Number.isNaN(hv) && hv > 0) {
                  aspectInfo = { ratio: Math.abs(wv / hv - 1) <= 0.1 ? "1:1" : (Math.abs(wv / hv - 16/9) <= 0.2 ? "16:9" : `${wv}:${hv}`), width: String(wv), height: String(hv) };
                }
              }
              if (!aspectInfo) {
                aspectInfo = { ratio: "unspecified" };
              }
              if (srcOrig) recordImageUsage(srcOrig, aspectInfo, compName, matchedCls || classes[0] || null);
              if (gifOrig) recordImageUsage(gifOrig, aspectInfo, compName, matchedCls || classes[0] || null);
            }
          }

          // Special react-facet JSX components: `<Wg data={obs}>{e => ...}</Wg>`, `<ko data={obs}>{e => ...}</ko>`, `<nu array={arrObs}>{(item, i) => ...}</nu>`
          if (compName && (compName === info.wrappers.facetMap || propOrigMap.array) && children.length >= 1) {
            const arrOrig = propOrigMap.array;
            const ch0 = unwrapParens(children[0]);
            if (arrOrig && arrOrig.kind !== "__obj__" && (ts.isArrowFunction(ch0) || ts.isFunctionExpression(ch0))) {
              const itemScope = new Scope(scope);
              for (const p of ch0.parameters) shadowPattern(p.name, itemScope);
              if (ch0.parameters[0]) {
                bindPattern(ch0.parameters[0].name, extendOrigin(arrOrig, "[]"), itemScope);
              }
              walkNode(ch0.body, itemScope);
              for (let ci = 1; ci < children.length; ci++) walkNode(children[ci], scope);
              return;
            }
          }
          if (compName && (compName === info.wrappers.facetWith || compName === info.wrappers.facetMount || propOrigMap.data) && children.length >= 1) {
            const dataOrig = propOrigMap.data;
            const ch0 = unwrapParens(children[0]);
            if (dataOrig && (ts.isArrowFunction(ch0) || ts.isFunctionExpression(ch0))) {
              const dataScope = new Scope(scope);
              for (const p of ch0.parameters) shadowPattern(p.name, dataScope);
              if (ch0.parameters[0]) {
                bindPattern(ch0.parameters[0].name, dataOrig, dataScope);
              }
              walkNode(ch0.body, dataScope);
              for (let ci = 1; ci < children.length; ci++) walkNode(children[ci], scope);
              return;
            }
          }

          // Propagate props into user-defined React components (same webpack module only)!
          const scopedCompKey = compName ? (getModuleKey(node) + "::" + compName) : null;
          if (compName && funcDeclMap.has(scopedCompKey)) {
            for (const [pk, po] of Object.entries(propOrigMap)) {
              addCompPropOrigin(scopedCompKey, pk, po);
            }
          }

          // Walk children normally
          for (const ch of children) walkNode(ch, scope);
          return;
        }

        // 8b. Method call on an origin: `x.foo(...)` or `arr.map(item => ...)`
        if (ts.isPropertyAccessExpression(node.expression)) {
          const base = resolveOrigin(node.expression.expression, scope);
          const mname = node.expression.name.text;
          walkNode(node.expression.expression, scope);

          if (base && base.kind !== "__obj__") {
            if (ARRAY_ITER_METHODS.has(mname) && node.arguments.length >= 1) {
              const cb = unwrapParens(node.arguments[0]);
              recordOriginProp(base, "array");
              if (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) {
                const cbScope = new Scope(scope);
                for (const p of cb.parameters) shadowPattern(p.name, cbScope);
                if (cb.parameters[0]) {
                  bindPattern(cb.parameters[0].name, extendOrigin(base, "[]"), cbScope);
                }
                walkNode(cb.body, cbScope);
                for (let ai = 1; ai < node.arguments.length; ai++) walkNode(node.arguments[ai], scope);
                return;
              }
            } else if (ARRAY_SORT_METHODS.has(mname) && node.arguments.length >= 1) {
              const cb = unwrapParens(node.arguments[0]);
              recordOriginProp(base, "array");
              if (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) {
                const cbScope = new Scope(scope);
                for (const p of cb.parameters) shadowPattern(p.name, cbScope);
                const itemOrig = extendOrigin(base, "[]");
                if (cb.parameters[0]) bindPattern(cb.parameters[0].name, itemOrig, cbScope);
                if (cb.parameters[1]) bindPattern(cb.parameters[1].name, itemOrig, cbScope);
                walkNode(cb.body, cbScope);
                return;
              }
            } else if (ARRAY_REDUCE_METHODS.has(mname) && node.arguments.length >= 1) {
              const cb = unwrapParens(node.arguments[0]);
              recordOriginProp(base, "array");
              if (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) {
                const cbScope = new Scope(scope);
                for (const p of cb.parameters) shadowPattern(p.name, cbScope);
                if (cb.parameters[1]) {
                  bindPattern(cb.parameters[1].name, extendOrigin(base, "[]"), cbScope);
                }
                walkNode(cb.body, cbScope);
                for (let ai = 1; ai < node.arguments.length; ai++) walkNode(node.arguments[ai], scope);
                return;
              }
            } else if (!JS_BUILTIN_PROPS.has(mname)) {
              recordOriginMethod(base, mname, node.arguments.length);
            } else if (mname === "toString") {
              recordOriginProp(base, "number_or_string");
            } else if (mname === "startsWith" || mname === "endsWith" || mname === "trim" || mname === "split" || mname === "toLowerCase" || mname === "toUpperCase") {
              recordOriginProp(base, "string");
            }
          }
          for (const a of node.arguments) walkNode(a, scope);
          return;
        }

        // 8c. React-facet combinator call: `T((e, t) => ..., deps, [obs1, obs2])`, `J(...)`, `ee(...)`, `hC((e,t) => ..., [tok1, tok2])`
        if (ts.isIdentifier(node.expression)) {
          const fn = node.expression.text;
          // Custom array-find helper `yC(arr, item => ...)` -> walk predicate with element origin!
          if (arrayFindHelpers.has(fn) && node.arguments.length >= 2) {
            walkNode(node.arguments[0], scope);
            const arrOrig = resolveOrigin(node.arguments[0], scope);
            const cb = unwrapParens(node.arguments[1]);
            if (arrOrig && arrOrig.kind !== "__obj__" && (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb))) {
              recordOriginProp(arrOrig, "array");
              const cbScope = new Scope(scope);
              for (const p of cb.parameters) shadowPattern(p.name, cbScope);
              if (cb.parameters[0]) bindPattern(cb.parameters[0].name, extendOrigin(arrOrig, "[]"), cbScope);
              walkNode(cb.body, cbScope);
              return;
            }
          }
          if (node.arguments.length >= 2 && node.arguments.length <= 4) {
            const cb = unwrapParens(node.arguments[0]);
            const lastArg = unwrapParens(node.arguments[node.arguments.length - 1]);
            if ((ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) && ts.isArrayLiteralExpression(lastArg)) {
              for (let ai = 1; ai < node.arguments.length; ai++) walkNode(node.arguments[ai], scope);
              const depOrigins = lastArg.elements.map(el => {
                if (ts.isIdentifier(el) && facetTokens.has(el.text)) return facetTokens.get(el.text);
                return resolveOrigin(el, scope);
              });
              if (depOrigins.some(Boolean)) {
                const cbScope = new Scope(scope);
                for (const p of cb.parameters) shadowPattern(p.name, cbScope);
                cb.parameters.forEach((p, idx) => {
                  if (depOrigins[idx]) bindPattern(p.name, depOrigins[idx], cbScope);
                });
                walkNode(cb.body, cbScope);
                return;
              }
            }
          }

          // SolidJS `it("Q")(e => ...)` or `nt("Q", e => ...)`
          if (info.wrappers.solidQueryHooks.includes(fn) && node.arguments.length >= 2) {
            const a0 = getStringLiteral(node.arguments[0], strConsts);
            const cb = unwrapParens(node.arguments[1]);
            if (a0 && (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb))) {
              const cbScope = new Scope(scope);
              for (const p of cb.parameters) shadowPattern(p.name, cbScope);
              if (cb.parameters[0]) bindPattern(cb.parameters[0].name, { kind: "query", name: a0, path: [] }, cbScope);
              walkNode(cb.body, cbScope);
              return;
            }
          }

          // SolidJS `rt(e => ...)` where `rt = it("core.device.display")`
          if (queryHooks.has(fn) && node.arguments.length === 1) {
            const cb = unwrapParens(node.arguments[0]);
            if (ts.isArrowFunction(cb) || ts.isFunctionExpression(cb)) {
              const cbScope = new Scope(scope);
              for (const p of cb.parameters) shadowPattern(p.name, cbScope);
              if (cb.parameters[0]) bindPattern(cb.parameters[0].name, queryHooks.get(fn), cbScope);
              walkNode(cb.body, cbScope);
              return;
            }
          }

          // Propagate argument origins into user-defined helper functions (same webpack module only)!
          const scopedHelperKey = getModuleKey(node) + "::" + fn;
          if (funcDeclMap.has(scopedHelperKey) && fn.length >= 2 && !combinatorSet.has(fn) && fn !== info.wrappers.useFacetHook && !facetUnwrapSet.has(fn) && !facetWrapSet.has(fn)) {
            node.arguments.forEach((arg, idx) => {
              const o = resolveOrigin(arg, scope);
              if (o) addFnArgOrigin(scopedHelperKey, idx, o);
            });
          }
        }

        // 8d. Immediate IIFE call `(function(e,t){...})(arg0, arg1)` -> bind params directly!
        const iifeCallee = unwrapParens(node.expression);
        if (ts.isFunctionExpression(iifeCallee) || ts.isArrowFunction(iifeCallee)) {
          const argOrigins = node.arguments.map(a => { walkNode(a, scope); return resolveOrigin(a, scope); });
          if (argOrigins.some(Boolean)) {
            const iifeScope = new Scope(scope);
            for (const p of iifeCallee.parameters) shadowPattern(p.name, iifeScope);
            iifeCallee.parameters.forEach((p, idx) => {
              if (argOrigins[idx]) bindPattern(p.name, argOrigins[idx], iifeScope);
            });
            walkNode(iifeCallee.body, iifeScope);
            return;
          }
        }

        // Default call walk
        walkNode(node.expression, scope);
        for (const a of node.arguments) walkNode(a, scope);
        return;
      }

      ts.forEachChild(node, child => walkNode(child, scope));
    }

    walkNode(sf, rootScope);
  }

  // Run 4 fixed-point passes: pass 0 collects caller sets across the entire bundle,
  // passes 1..3 propagate strictly monomorphic origins through component chains (e.g. wJ->CJ->PJ->gJ->TY)!
  runDataFlowPass(0);
  runDataFlowPass(1);
  runDataFlowPass(2);
  runDataFlowPass(3);

  // Convert Sets to sorted arrays for deterministic JSON serialization
  function finalizeBucket(bucket) {
    const out = {};
    for (const name of Object.keys(bucket).sort()) {
      const item = bucket[name];
      const propsOut = {};
      for (const p of Object.keys(item.properties).sort()) {
        const pd = item.properties[p];
        propsOut[p] = {
          types: [...pd.types].sort(),
          writable: pd.writable,
          nullable_checks: [...pd.nullableChecks].sort(),
          empty_string_checks: [...pd.emptyStringChecks].sort(),
          enum_comparisons: [...pd.enumComparisons].sort(),
          image_containers: pd.imageContainers,
        };
      }
      const methodsOut = {};
      for (const m of Object.keys(item.methods).sort()) {
        methodsOut[m] = { arg_counts: [...item.methods[m].argCounts].sort((a, b) => a - b) };
      }
      out[name] = {
        properties: propsOut,
        methods: methodsOut,
        arg_counts: [...item.argCounts].sort((a, b) => a - b),
        sample_args: [...item.sampleArgs].sort(),
      };
    }
    return out;
  }

  const cmdOut = {};
  for (const g of Object.keys(info.commandGroups).sort()) {
    const cmds = {};
    for (const c of Object.keys(info.commandGroups[g].commands).sort()) {
      const cd = info.commandGroups[g].commands[c];
      cmds[c] = {
        stateful: cd.stateful,
        arg_counts: [...cd.argCounts].sort((a, b) => a - b),
      };
    }
    cmdOut[g] = cmds;
  }

  const solidOut = {};
  for (const r of Object.keys(info.solidModels).sort()) {
    solidOut[r] = {
      paths: [...info.solidModels[r].paths].sort(),
      raw_expressions: [...info.solidModels[r].rawExpressions].sort(),
    };
  }

  return {
    bundle: info.bundle,
    bytes: info.bytes,
    wrappers: info.wrappers,
    facets: finalizeBucket(info.facets),
    queries: finalizeBucket(info.queries),
    command_groups: cmdOut,
    solid_models: solidOut,
    solid_attributes: info.solidAttributes,
    editor_events: info.editorEvents,
    ts_enums: info.tsEnums,
    named_tables: info.namedTables,
    image_usages: info.imageUsages,
    routes: info.routes,
    sounds: info.sounds,
  };
}

const results = [];
for (const item of cfg.bundles) {
  results.push(analyzeBundle(item.js, item.css));
}
process.stdout.write(JSON.stringify({ bundles: results }));
"""


# =============================================================================
# 2. Embedded Read-Only Node VM Inspector for `offline/harness/mock_data.js`
# =============================================================================
NODE_MOCK_INSPECTOR_JS = r"""
"use strict";
const fs = require("fs");
const vm = require("vm");

const mockPath = process.env.MOCK_DATA_PATH;
const src = fs.readFileSync(mockPath, "utf8");
const sandbox = { window: {}, console: { log() {}, warn() {}, error() {} }, Date, Math, Object, Array, String, Number, Boolean, RegExp, Map, Set, JSON, parseInt, parseFloat, isNaN, isFinite };
sandbox.window = sandbox;
vm.runInNewContext(src, sandbox, { filename: mockPath });

const api = sandbox.__OREUI_MOCK_DATA__;
const state = api.createMockState({ entry: "index.html", route: "/play/all", locale: "zh_CN", guiScale: 3, inputMethod: 2, animations: true, preset: "default" });

function inspectValue(val, depth) {
  if (depth > 6) return { type: "max_depth" };
  if (val === null) return { type: "null", value: null };
  if (val === undefined) return { type: "undefined" };
  const t = typeof val;
  if (t === "function") return { type: "function" };
  if (t === "boolean" || t === "number") return { type: t, value: val };
  if (t === "string") return { type: "string", value: val.length > 120 ? val.slice(0, 120) + "..." : val, isEmpty: val === "" };
  if (Array.isArray(val)) {
    const items = [];
    for (let i = 0; i < Math.min(val.length, 6); i++) {
      items.push(inspectValue(val[i], depth + 1));
    }
    return { type: "array", length: val.length, sampleItems: items };
  }
  const props = {};
  for (const k of Object.keys(val)) {
    props[k] = inspectValue(val[k], depth + 1);
  }
  return { type: "object", props };
}

// Representative args for parameterized queries in mock_data.js
const QUERY_SAMPLE_ARGS = {
  "vanilla.menus.localWorldQuery": [["world-1"]],
  "vanilla.menus.layoutQuery": [["ServerTab"], ["MppPdp"], ["wishlist"]],
  "vanilla.menus.fabQuery": [["server-hero-1"], ["server-shelf-winter"], ["mpp-hero"], ["mpp-new-content"], ["mpp-faq"], ["wishlist-fab-1"]],
  "vanilla.menus.imageQuery": [["id://world-1"]],
  "vanilla.menus.settingsGroupQuery": [["settings-tabs-groups"], ["accessibility"], ["general"], ["video"]],
  "vanilla.menus.settingsGroupInfoQuery": [["accessibility"], ["general"]],
  "vanilla.menus.settingsBooleanQuery": [["acc-ui-tts"]],
  "vanilla.menus.settingsNumberQuery": [["acc-tts-volume"], ["vid-render-distance"]],
  "vanilla.menus.settingsOptionQuery": [["acc-chat-font"], ["vid-graphics-mode"]],
  "vanilla.menus.settingsStringQuery": [["gen-player-name"]],
  "vanilla.menus.settingsActionQuery": [["acc-reset-btn"]],
  "vanilla.menus.settingsTextQuery": [["gen-version-text"]],
  "vanilla.menus.settingsBannerQuery": [["acc-banner-tip"]],
  "vanilla.menus.storageContentQuery": [["worlds"], ["resourcePacks"]],
  "vanilla.menus.worldStorageInfoQuery": [["worlds", "world-1"]],
  "vanillaGameplayTradeTierQuery": [[0]],
  "vanillaGameplayTradeOfferQuery": [[0, 0]],
  "vanillaGameplayContainerSizeQuery": [[28]],
  "vanillaGameplayContainerItemQuery": [[28, 0]],
  "vanilla.ddui.string": [["title"]],
  "vanilla.ddui.bool": [["visible"]],
  "vanilla.ddui.number": [["value"]],
  "vanilla.ddui.object": [["minecraft.custom_form_data_0"]],
  "vanilla.ddui.objectArray": [["layout"]],
  "core.option.bool": [["gfx_fancygraphics"]],
  "core.option.int": [["gfx_renderdistance"]],
  "core.option.float": [["gfx_gamma"]],
  "core.option.string": [["player_name"]],
  "core.featureToggle": [["vanilla.parties"]],
  "core.staticFeatureFlag": [["vanilla.parties"]],
  "core.flightingToggle": [["mc-servers-tab-v2"]],
  "core.editorFeatureFlag": [["editor.v2"]],
};

const out = {
  core: {},
  facets: {},
  queries: {},
  solidModels: {},
  commandGroups: api.COMMAND_GROUP_METHODS || {},
  verified347Keys: {
    core: Object.keys((api.VERIFIED_347_SCHEMA_DEFAULTS && api.VERIFIED_347_SCHEMA_DEFAULTS.core) || {}).sort(),
    facets: Object.keys((api.VERIFIED_347_SCHEMA_DEFAULTS && api.VERIFIED_347_SCHEMA_DEFAULTS.facets) || {}).sort(),
    queries: Object.keys((api.VERIFIED_347_SCHEMA_DEFAULTS && api.VERIFIED_347_SCHEMA_DEFAULTS.queries) || {}).sort(),
  },
};

for (const [k, v] of Object.entries(state.core || {})) {
  out.core[k] = inspectValue(v, 0);
}
for (const [k, v] of Object.entries(state.facets || {})) {
  out.facets[k] = inspectValue(v, 0);
}
for (const [k, v] of Object.entries(state.queries || {})) {
  if (typeof v === "function") {
    const argSets = QUERY_SAMPLE_ARGS[k] || [[]];
    const samples = [];
    for (const args of argSets) {
      try {
        samples.push(inspectValue(v(...args), 0));
      } catch (e) {
        samples.push({ type: "error", error: String(e) });
      }
    }
    out.queries[k] = samples.length === 1 ? samples[0] : { type: "multi_sample", samples };
  } else {
    out.queries[k] = inspectValue(v, 0);
  }
}
for (const [k, v] of Object.entries(state.solidModels || {})) {
  out.solidModels[k] = inspectValue(v, 0);
}

process.stdout.write(JSON.stringify(out));
"""


# =============================================================================
# 3. Sound Definitions Extractor (loose + .brarchive across all packs)
# =============================================================================
def _pack_version_key(name: str) -> Tuple[int, Any]:
    if name == "vanilla":
        return (0, ())
    m = re.match(r"^vanilla_(\d+(?:\.\d+)*)$", name)
    if m:
        return (1, tuple(int(x) for x in m.group(1).split(".")))
    if name.startswith("chemistry"):
        return (2, (name,))
    return (3, (name,))


def _strip_json_comments(txt: str) -> str:
    txt = re.sub(r"//[^\n]*", "", txt)
    txt = re.sub(r",\s*([}\]])", r"\1", txt)
    return txt


def extract_sound_definitions(
    mc_root: Path,
    hbui_sound_refs: Dict[str, Dict[str, Any]],
    js_texts: Dict[str, str],
) -> Dict[str, Any]:
    rp_dir = mc_root / "data" / "resource_packs"
    pack_dirs = sorted(
        [d for d in rp_dir.iterdir() if d.is_dir()],
        key=lambda d: _pack_version_key(d.name),
    )

    merged_defs: Dict[str, Any] = {}
    source_pack_map: Dict[str, str] = {}
    packs_loaded: List[str] = []

    for pdir in pack_dirs:
        raw: Optional[bytes] = None
        origin: Optional[str] = None
        br = pdir / "__brarchive" / "sounds.brarchive"
        if br.is_file():
            entries = read_brarchive(br)
            if "sound_definitions.json" in entries:
                raw = entries["sound_definitions.json"]
                origin = f"{pdir.name}/__brarchive/sounds.brarchive:sound_definitions.json"
        loose = pdir / "sounds" / "sound_definitions.json"
        if loose.is_file():
            raw = loose.read_bytes()
            origin = f"{pdir.name}/sounds/sound_definitions.json"
        if raw is None or origin is None:
            continue
        packs_loaded.append(origin)
        data = json.loads(_strip_json_comments(raw.decode("utf-8-sig", errors="replace")))
        sdefs = data.get("sound_definitions", data)
        if isinstance(sdefs, dict):
            for k, v in sdefs.items():
                if k == "format_version":
                    continue
                merged_defs[k] = v
                source_pack_map[k] = origin

    # Also match every quoted sound key from any of the 6 JS bundles against merged_defs
    all_keys = set(merged_defs.keys())
    for bname, text in js_texts.items():
        for m in re.finditer(r'["\']([a-z0-9_]+(?:\.[a-z0-9_]+)+)["\']', text):
            sid = m.group(1)
            if sid in all_keys:
                entry = hbui_sound_refs.setdefault(sid, {"bundles": set(), "usages": []})
                entry["bundles"].add(bname)

    # Index all existing sound audio files (.fsb / .ogg / .wav) across packs (reverse priority: newest pack wins)
    pack_dirs_newest_first = list(reversed(pack_dirs))
    audio_file_cache: Dict[str, Optional[str]] = {}

    def resolve_audio_path(sound_rel: str) -> Tuple[str, Optional[str]]:
        norm = sound_rel.strip().lstrip("/").replace("\\", "/")
        base_no_ext = re.sub(r"\.(fsb|ogg|wav)$", "", norm, flags=re.I)
        fsb_rel = base_no_ext + ".fsb"
        if base_no_ext in audio_file_cache:
            return fsb_rel, audio_file_cache[base_no_ext]
        found: Optional[str] = None
        for pdir in pack_dirs_newest_first:
            for ext in (".fsb", ".ogg", ".wav"):
                fp = pdir / (base_no_ext + ext)
                if fp.is_file():
                    found = f"{pdir.name}/{base_no_ext}{ext}"
                    break
            if found:
                break
        audio_file_cache[base_no_ext] = found
        return fsb_rel, found

    def normalize_sound_def(sid: str) -> Dict[str, Any]:
        raw_def = merged_defs.get(sid)
        ref_info = hbui_sound_refs.get(sid)
        bundles = sorted(ref_info["bundles"]) if ref_info else []
        usages = ref_info["usages"] if ref_info else []
        if not isinstance(raw_def, dict):
            return {
                "found_in_sound_definitions": False,
                "referenced_in_hbui_js": bool(bundles),
                "hbui_bundles": bundles,
                "hbui_usages": usages,
            }
        sound_entries = []
        for s_item in raw_def.get("sounds", []):
            if isinstance(s_item, str):
                fsb_path, resolved = resolve_audio_path(s_item)
                sound_entries.append({
                    "name": s_item,
                    "fsb_path": fsb_path,
                    "resolved_file": resolved,
                    "volume": 1.0,
                    "volume_explicit": False,
                    "pitch": 1.0,
                    "pitch_explicit": False,
                    "weight": 1,
                    "load_on_low_memory": False,
                    "stream": False,
                })
            elif isinstance(s_item, dict):
                sname = str(s_item.get("name", ""))
                fsb_path, resolved = resolve_audio_path(sname)
                sound_entries.append({
                    "name": sname,
                    "fsb_path": fsb_path,
                    "resolved_file": resolved,
                    "volume": s_item.get("volume", 1.0),
                    "volume_explicit": "volume" in s_item,
                    "pitch": s_item.get("pitch", 1.0),
                    "pitch_explicit": "pitch" in s_item,
                    "weight": s_item.get("weight", 1),
                    "load_on_low_memory": bool(s_item.get("load_on_low_memory", False)),
                    "stream": bool(s_item.get("stream", False)),
                })
        return {
            "found_in_sound_definitions": True,
            "source_pack": source_pack_map.get(sid),
            "category": raw_def.get("category", "neutral"),
            "max_distance": raw_def.get("max_distance"),
            "min_distance": raw_def.get("min_distance"),
            "subtitle": raw_def.get("subtitle"),
            "referenced_in_hbui_js": bool(bundles),
            "hbui_bundles": bundles,
            "hbui_usages": usages,
            "sounds": sound_entries,
        }

    # Collect:
    # 1. All sounds referenced in official hbui JS bundles
    # 2. All category == "ui" or key.startswith("ui.") sounds
    # 3. Extra gameplay-UI sounds used by Bedrock container/menu screens & server.py
    extra_gameplay_ui_sounds = {
        "random.click",
        "random.wood_click",
        "random.pop",
        "random.anvil_use",
        "random.anvil_land",
        "random.anvil_break",
        "random.toast",
        "random.toast_recipe_unlocking_in",
        "random.toast_recipe_unlocking_out",
        "random.screenshot",
        "note.bass",
        "item.book.page_turn",
        "hud.bubble.pop",
        "block.barrel.open",
        "block.barrel.close",
        "random.chestopen",
        "random.chestclosed",
        "random.shulkerboxopen",
        "random.shulkerboxclosed",
        "block.grindstone.use",
    }

    hbui_referenced = {
        sid: normalize_sound_def(sid)
        for sid in sorted(hbui_sound_refs.keys())
    }

    ui_and_gameplay_keys: Set[str] = set(hbui_sound_refs.keys()) | extra_gameplay_ui_sounds
    for k, v in merged_defs.items():
        if isinstance(v, dict) and (v.get("category") == "ui" or k.startswith("ui.")):
            ui_and_gameplay_keys.add(k)

    ui_and_gameplay_sounds = {
        sid: normalize_sound_def(sid)
        for sid in sorted(ui_and_gameplay_keys)
    }

    return {
        "total_merged_definitions_in_packs": len(merged_defs),
        "packs_with_sound_definitions_count": len(packs_loaded),
        "packs_loaded": packs_loaded,
        "hbui_referenced_count": len(hbui_referenced),
        "hbui_referenced_sounds": hbui_referenced,
        "ui_and_gameplay_ui_count": len(ui_and_gameplay_sounds),
        "ui_and_gameplay_ui_sounds": ui_and_gameplay_sounds,
        "server_py_sound_audit_notes": [
            "Official `random.click` specifies explicit `volume: 0.2` (playing at 1.0 makes clicks 5x louder than Bedrock).",
            "Official `ui.drawer_open`, `ui.drawer_close`, `ui.hardcore_enable`, and `ui.hardcore_disable` specify explicit `volume: 0.4`.",
            "Official `ui.hardcore_toggle_press` maps to `sounds/fire/ignite.fsb` with explicit `volume: 0.5`.",
            "Official `item.book.page_turn` specifies explicit `volume: 2` across 3 variants (`open_flip1..3.fsb`).",
            "Official `ui.stonecutter.take_result` includes 4 variants: `cut1`/`cut2` at pitch `1.0` and `0.92`.",
            "Official toast unlock sound keys are `random.toast_recipe_unlocking_in` and `random.toast_recipe_unlocking_out` (not `ui.toast_in` / `ui.toast_out`).",
        ],
    }


# =============================================================================
# 4. IDA Pro C++ Verification Facts (Minecraft.Windows.exe.i64, Bedrock 1.26.71)
# =============================================================================
def build_ida_cpp_verification() -> Dict[str, Any]:
    return {
        "binary": r"C:\Users\Happy2018new\Desktop\Server\Minecraft.Windows.exe.i64",
        "verified_targets": {
            "vanilla.inbox": {
                "cohtml_bind_addr": "0x14EE882D0",
                "nested_item_type": "InboxMessageData",
                "nested_item_bind_addr": "0x14EE8A060",
                "properties": [
                    "inboxMessages",
                    "realmsSubscriber",
                    "categoryData",
                    "settings",
                    "marketplacePassSubscriber",
                    "messagingServiceFailed",
                ],
                "methods": [
                    "setNotificationRead",
                    "acceptInvitation",
                    "rejectInvitation",
                    "deleteNotification",
                    "saveSettings",
                    "reloadInvites",
                    "markAllRead",
                    "deleteAllRead",
                    "reportClick",
                    "requestMessages",
                ],
                "inbox_message_data_fields": [
                    "id", "dateReceived", "dateString", "title", "subtitle",
                    "sender", "senderXuid", "senderProfileImage", "worldName",
                    "content", "inboxCategory", "read", "invitationId", "invType",
                    "expiryDaysLeft", "invStatus", "instanceId", "worldId",
                    "template", "images", "buttons", "items", "gamedrop",
                    "sentimentQuestion", "giftId", "style",
                ],
                "verified_discrepancies_vs_mock_data": [
                    "C++ InboxMessageData uses `content` (NOT `body`) and `title` (NOT `header`).",
                    "C++ InboxMessageData `images[*]` items carry `nonAnimatedUrl`, `animatedUrl`, and `isLoaded` (mock_data.js only set `url` + `id`, causing `"" != undefined` to pass `undefined` to `<img src>` -> 404 `/harness/undefined`).",
                    "C++ `InboxMessageData` exposes `senderXuid`, `senderProfileImage`, `worldName`, `invitationId`, `expiryDaysLeft`, `worldId`, `items`, `gamedrop`, `sentimentQuestion`, `giftId`, `style` (all omitted in mock_data.js inboxMessages).",
                    "C++ `vanilla.inbox` does NOT have `messages` array; the authoritative field is `inboxMessages`.",
                ],
            },
            "vanilla.social_and_playerSocialManager": {
                "player_social_manager_bind_addr": "0x14EEE4800",
                "social_player_bind_addr": "0x149524700",
                "realms_stories_player_bind_addr": "0x149531D90",
                "received_friend_requests_query_addr": "0x14EDD7A00",
                "player_social_manager_methods": [
                    "addFriend", "removeFriend", "block", "unblock",
                    "mute", "unmute", "favorite", "unfavorite", "showXboxProfileCard",
                ],
                "social_player_fields": [
                    "actorId", "xuid", "platformId", "gamerTag", "playingOnServerId",
                    "playingOnRealmId", "gamerIcon", "presence", "partyPresence",
                    "titleName", "isInSameGame", "presenceMessage", "titleHistory",
                    "isCurrentlyPlaying", "favoriteStatus", "permissionLevel",
                    "isBlocked", "isMuted", "relation",
                ],
                "realms_stories_player_fields": [
                    "xuid", "gamerTag", "gamerIcon", "realmStoriesRole", "realmsRole",
                    "isOnline", "isInRealm", "lastSeenTime", "fetchProfileStatus",
                    "hasOptedIn", "hasAccepted",
                ],
                "verified_discrepancies_vs_mock_data": [
                    "C++ `SocialPlayer` (`vanilla.social.friendsList.xblFriends`), `vanilla.realmsStories.player`, and `vanilla.giftingFriends.purchaseConfirmationQuery` strictly spell `gamerTag` (camelCase with capital `T`) and `gamerIcon`, NEVER `gamertag` or `gamerpic`.",
                    "By contrast, official `index-*.js::GMe` proves `vanilla.social.recommendedFriendsList`, `recentlyPlayedWithList`, `followersList`, `vanilla.social.search`, and `vanilla.menus.xboxLiveUserQuery` read lowercase `gamertag` (distinct C++ DTOs!).",
                    "In mock_data.js `vanilla.social.friendsList.xblFriends[*]` is missing `actorId`, `platformId`, `playingOnServerId`, `playingOnRealmId`, `isInSameGame`, `isCurrentlyPlaying`, `permissionLevel`, `isBlocked`, `isMuted`, `relation`.",
                ],
            },
            "vanilla.worldEditor": {
                "cohtml_bind_addr": "0x149A7F450",
                "nested_structs": {
                    "GeneralData": {
                        "bind_addr": "0x149A92830",
                        "fields": ["worldName", "gameMode", "isHardcore", "playerHasDied", "difficulty"],
                    },
                    "AdvancedData": {
                        "bind_addr": "0x149A92D10",
                        "fields": [
                            "useFlatWorld", "generatorType", "simulationDistance", "startWithMap",
                            "bonusChest", "showCoordinates", "showDaysPlayed", "invisibleArmor",
                            "friendlyFire", "firesSpreads", "recipesUnlock", "tntExplodes",
                            "respawnBlocksExplode", "mobLoot", "naturalRegeneration", "tileDrops",
                            "sleepSkipNight", "sleepSkipNightPercent", "immediateRespawn",
                            "respawnRadius", "worldSeed", "flatWorldPreset",
                        ],
                    },
                    "CheatsData": {
                        "bind_addr": "0x149A95D60",
                        "fields": [
                            "cheatsEnabled", "daylightCycle", "keepInventory", "mobSpawning",
                            "mobGriefing", "entitiesDropLoot", "weather", "commandBlocks",
                            "educationEdition", "tickSpeed",
                        ],
                    },
                    "MultiplayerData": {
                        "bind_addr": "0x149A95350",
                        "fields": [
                            "multiplayerSupported", "multiplayerGame", "platformPlayerAccess",
                            "platformPlayerAccessSupported", "platformPlayerAccessEnabled",
                            "platformPlayerInviteAccessSupported",
                            "platformPlayerFriendsOfFriendsAccessSupported",
                            "generalWarningState", "playerAccess", "playerPermissions",
                            "visibleToLanPlayers", "friendlyFire", "playerWaypointsMode",
                        ],
                    },
                    "ResourcePacksData": {
                        "bind_addr": "0x149A97140",
                        "fields": ["sharedPacksEnabled"],
                    },
                },
                "properties": [
                    "worldData", "worldSummary", "isAchievementsEditDisabled", "isEditorWorld",
                    "currentWorldId", "worldIsInitialized", "worldHasBeenModified",
                    "saveLocalWorldError", "saveLocalWorldTaskState",
                    "saveRealmsWorldError", "saveRealmsWorldTaskState",
                    "loadWorldError", "loadWorldTaskState",
                ],
                "methods": [
                    "saveLocalWorld", "clearSaveLocalWorldTaskState",
                    "saveRealmsWorld", "clearSaveRealmsWorld",
                    "addWorld", "loadWorld", "closeWorld", "reloadWorld",
                ],
            },
            "vanilla.achievements": {
                "cohtml_bind_addr": "0x14EE4CCF0",
                "nested_item_type": "AchievementData",
                "nested_item_bind_addr": "0x14EE4D450",
                "properties": ["status", "data"],
                "methods": ["setTrackedStatus"],
                "achievement_data_fields": [
                    "id", "platformIndependentId", "name", "description", "gamerScore",
                    "dateUnlocked", "isLocked", "isSecret", "progress", "progressTarget",
                    "trackedByUser", "image", "hasReward", "isReward", "rewardName",
                    "rewardImage", "rewardRarity", "rewardId", "suggestedOrder",
                ],
                "verified_discrepancies_vs_mock_data": [
                    "C++ `AchievementData` binds `isReward` (offset +297), `isSecret`, `progressTarget`, `rewardRarity`, `rewardId` — mock_data.js omits `isSecret`, `progressTarget`, `rewardRarity`, `rewardId`, and uses `isRewardOwned` instead of `isReward` (note JS also checks `isRewardOwned` via wrapper or `isReward`!).",
                    "C++ `AchievementData` uses `image` (16:9 banner) and `rewardImage` (1:1 icon). mock_data.js set `ach-1.rewardImage` to `id://world-1` (800x450 16:9), stretching inside `.ed9bf7a83394165d7ea8` (4.8rem x 4.8rem = 72x72 1:1).",
                ],
            },
            "vanilla.menus.settings": {
                "base_setting_query_addr": "0x14F02B9E0",
                "base_fields": {
                    "id": "string",
                    "name": "string",
                    "state": "int (SettingState: 0=Enabled, 1=Disabled, 2=Hidden)",
                    "description": "optional<string> (null when absent)",
                },
                "queries": {
                    "vanilla.menus.settingsGroupQuery": {
                        "ctor_addr": "0x14F02A360",
                        "fields": ["settings"],
                    },
                    "vanilla.menus.settingsBooleanQuery": {
                        "ctor_addr": "0x14F02FD50",
                        "fields": ["id", "name", "state", "description?", "value", "confirmationRequests"],
                    },
                    "vanilla.menus.settingsNumberQuery": {
                        "ctor_addr": "0x14F02BE70",
                        "fields": ["id", "name", "state", "description?", "value", "valueText?", "min", "max", "step?"],
                    },
                    "vanilla.menus.settingsOptionQuery": {
                        "ctor_addr": "0x14F033650",
                        "fields": ["id", "name", "state", "description?", "value", "extraInformation?", "options", "confirmationRequests"],
                    },
                    "vanilla.menus.settingsStringQuery": {
                        "ctor_addr": "0x14F038890",
                        "fields": ["id", "name", "state", "description?", "value", "placeholder?", "maxLength", "isValid", "fallbackValue?"],
                    },
                    "vanilla.menus.settingsActionQuery": {
                        "ctor_addr": "0x14F03AFF0",
                        "fields": ["id", "name", "state", "description?", "actionLabel", "actionType", "confirmationRequest?", "asyncProgressInformation?"],
                    },
                    "vanilla.menus.settingsBannerQuery": {
                        "ctor_addr": "0x14F0427A0",
                        "fields": ["id", "name", "state", "description?", "type", "ctaText?", "confirmationRequest?"],
                    },
                },
                "verified_discrepancies_vs_mock_data": [
                    "Base `OreUISettingQuery` (`sub_14F02B9E0`) always exposes `id` and uses `std::optional<std::string>` (`null` when absent) for `description` — mock_data.js omits `id` and uses `""` for empty `description`.",
                    "`vanilla.menus.settingsOptionQuery` (`sub_14F033650`) exposes optional `extraInformation` — completely missing from mock_data.js `settings.options`.",
                ],
            },
            "vanilla.offerRepository_and_ddui": {
                "offer_repository_bind_addr": "0x14EEA35F0",
                "offer_repository_fields": [
                    "isFinishedQueryingProducts",
                    "isFinishedQueryingProductsAndPurchases",
                    "isRealmsTrialOfferAvailable",
                    "isRealmsCoreOfferAvailable",
                    "isRealmsPlusOfferAvailable",
                    "coreSubscriptionTerms",
                    "coreSubscriptionTermsExtra",
                    "plusSubscriptionTerms",
                    "plusSubscriptionTermsExtra",
                    "coreSubscriptionPrice",
                    "plusSubscriptionPrice",
                    "storeId",
                ],
                "ddui_definition_query_addr": "0x14740F960",
                "ddui_definition_query_fields": ["children", "sourcePackId"],
                "ddui_bool_query_addr": "0x1415A6DF0",
                "ddui_bool_query_fields": ["value"],
            },
            "vanilla.screenshot_galleries": {
                "player_showcased_gallery_bind_addr": "0x14EEE19A0",
                "player_showcased_gallery_fields": [
                    "screenshots", "count", "featuredScreenshot", "maxScreenshots",
                    "isLoadingScreenshots", "isLoadingFeaturedScreenshot", "isLoadingCount",
                ],
                "player_showcased_gallery_methods": [
                    "loadGallery", "loadCount", "loadShowcasedScreenshot", "loadFeaturedScreenshot",
                ],
                "screenshot_gallery_bind_addr": "0x14EF37580",
                "screenshot_gallery_fields": [
                    "screenshots", "count", "undownloadedCount", "featuredScreenshot",
                    "maxScreenshots", "isLoadingFeaturedScreenshot", "isLoadingCount",
                    "isLoadGalleryInProgress", "loadGalleryError",
                    "isAddFeaturedImageInProgress", "isAddShowcasedImageInProgress",
                    "isModifyShowcaseGalleryInProgress", "modifyShowcaseGalleryError",
                    "isDeleteScreenshotsInProgress", "deleteScreenshotsError",
                ],
                "screenshot_gallery_methods": [
                    "clearLoadGalleryError", "clearModifyShowcaseGalleryError",
                    "clearDeleteScreenshotsError", "retryLoadGallery",
                    "addScreenshotToShowcase", "removeShowcasedScreenshot", "deleteScreenshots",
                ],
            },
        },
    }


# =============================================================================
# 5. Diff Official Extracted Schema vs Read-Only Live `mock_data.js`
# =============================================================================
def _lookup_mock_path(node: Optional[Dict[str, Any]], path_parts: List[str]) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
    """Walk an inspected mock_data object tree along `path_parts` (which may include `[]`).

    Returns `(found, matched_leaf_nodes, case_mismatch_key_if_missing)`.
    """
    if node is None:
        return False, [], None

    def expand(cur: Dict[str, Any]) -> List[Dict[str, Any]]:
        if cur.get("type") == "multi_sample":
            return cur.get("samples", [])
        return [cur]

    current_nodes = expand(node)
    case_hint: Optional[str] = None

    for part in path_parts:
        next_nodes: List[Dict[str, Any]] = []
        if part == "[]":
            for cn in current_nodes:
                if cn.get("type") == "array":
                    samples = cn.get("sampleItems") or []
                    next_nodes.extend(samples)
            if not next_nodes:
                # Empty mock array: we know the array exists, cannot inspect item props
                return False, [{"type": "empty_array"}], None
            current_nodes = next_nodes
            continue

        for cn in current_nodes:
            if cn.get("type") == "object":
                props = cn.get("props", {})
                if part in props:
                    next_nodes.append(props[part])
                else:
                    # Check case-insensitive match!
                    lower_part = part.lower()
                    for mk in props.keys():
                        if mk.lower() == lower_part:
                            case_hint = mk
                            break
        if not next_nodes:
            return False, [], case_hint
        current_nodes = next_nodes

    return True, current_nodes, None


def build_mock_diff(
    merged_facets: Dict[str, Any],
    merged_queries: Dict[str, Any],
    merged_commands: Dict[str, Any],
    merged_solid: Dict[str, Any],
    mock_dump: Dict[str, Any],
    visual_report_path: Optional[Path],
) -> Dict[str, Any]:
    missing_targets: Dict[str, List[str]] = {"facets": [], "queries": [], "command_groups": [], "solid_models": []}
    missing_properties: List[Dict[str, Any]] = []
    missing_methods: List[Dict[str, Any]] = []
    case_mismatches: List[Dict[str, Any]] = []
    nullable_and_type_mismatches: List[Dict[str, Any]] = []
    image_aspect_mismatches: List[Dict[str, Any]] = []

    def check_bucket(kind: str, official_map: Dict[str, Any], mock_primary: Dict[str, Any], mock_alt: Dict[str, Any]):
        for name, spec in sorted(official_map.items()):
            mock_obj = mock_primary.get(name) or mock_alt.get(name)
            if mock_obj is None:
                missing_targets["facets" if kind == "facet" else "queries"].append(name)
                continue

            # Check properties
            for prop_path, pinfo in sorted(spec["properties"].items()):
                parts = prop_path.split(".")
                found, leaves, case_hit = _lookup_mock_path(mock_obj, parts)
                if not found:
                    if leaves and leaves[0].get("type") == "empty_array":
                        # Array is present in mock_data.js but empty so item sub-properties are unpopulated
                        missing_properties.append({
                            "kind": kind,
                            "target": name,
                            "property": prop_path,
                            "reason": "empty_array_in_mock",
                            "expected_types": pinfo["types"],
                            "nullable_checks": pinfo["nullable_checks"],
                            "empty_string_checks": pinfo["empty_string_checks"],
                        })
                    elif case_hit:
                        case_mismatches.append({
                            "kind": kind,
                            "target": name,
                            "official_property": prop_path,
                            "mock_property": ".".join(parts[:-1] + [case_hit]),
                        })
                    else:
                        missing_properties.append({
                            "kind": kind,
                            "target": name,
                            "property": prop_path,
                            "reason": "missing_key",
                            "expected_types": pinfo["types"],
                            "nullable_checks": pinfo["nullable_checks"],
                            "empty_string_checks": pinfo["empty_string_checks"],
                            "risk": (
                                "HIGH: official JS checks `\"\" !== prop` or `\"\" != prop` which evaluates TRUE for `undefined`!"
                                if any("!" in c for c in pinfo["empty_string_checks"])
                                else "normal"
                            ),
                        })
                    continue

                # Property exists: check nullable/empty-string/type/image mismatches
                leaf_types = sorted({lf.get("type") for lf in leaves})
                expected_types = set(pinfo["types"])

                # 1. Nullable mismatch (`""` when official JS checks `null !=` / `null ==`)
                if pinfo["nullable_checks"]:
                    for lf in leaves:
                        if lf.get("type") == "string" and lf.get("isEmpty"):
                            nullable_and_type_mismatches.append({
                                "kind": kind,
                                "target": name,
                                "property": prop_path,
                                "mismatch_type": "empty_string_instead_of_null",
                                "mock_value": "",
                                "official_checks": pinfo["nullable_checks"],
                            })
                            break

                # 2. Type mismatches (e.g., `boolean` where `string`/`image_url` expected, `string` where `number`/`boolean` expected, `number` where `boolean` expected)
                if "image_url" in expected_types:
                    for lf in leaves:
                        if lf.get("type") != "string":
                            nullable_and_type_mismatches.append({
                                "kind": kind,
                                "target": name,
                                "property": prop_path,
                                "mismatch_type": "wrong_type_for_image_url",
                                "mock_type": lf.get("type"),
                                "mock_value": lf.get("value"),
                            })
                            break
                        elif lf.get("isEmpty"):
                            if not pinfo["empty_string_checks"]:
                                image_aspect_mismatches.append({
                                    "kind": kind,
                                    "target": name,
                                    "property": prop_path,
                                    "issue": "empty_image_url_causes_broken_img",
                                    "mock_value": "",
                                    "containers": pinfo["image_containers"],
                                })
                                break
                        else:
                            val = str(lf.get("value") or "")
                            # Check 16:9 `id://` in 1:1 container!
                            is_16_9_mock = val.startswith("id://") and not val.startswith("id://icon")
                            has_1_1_container = any(c.get("ratio") == "1:1" for c in pinfo["image_containers"])
                            if is_16_9_mock and has_1_1_container:
                                image_aspect_mismatches.append({
                                    "kind": kind,
                                    "target": name,
                                    "property": prop_path,
                                    "issue": "16:9_id_image_in_1:1_container",
                                    "mock_value": val,
                                    "containers": [c for c in pinfo["image_containers"] if c.get("ratio") == "1:1"],
                                })
                                break

                if "boolean" in expected_types and not ({"string", "number", "object", "array", "image_url"} & expected_types):
                    for lf in leaves:
                        if lf.get("type") in ("string", "number") and lf.get("value") in ("", 0, 1):
                            nullable_and_type_mismatches.append({
                                "kind": kind,
                                "target": name,
                                "property": prop_path,
                                "mismatch_type": "non_boolean_for_boolean_prop",
                                "mock_type": lf.get("type"),
                                "mock_value": lf.get("value"),
                            })
                            break

                if "number" in expected_types and not ({"string", "boolean", "object", "array", "number_or_string"} & expected_types):
                    for lf in leaves:
                        if lf.get("type") in ("string", "array"):
                            nullable_and_type_mismatches.append({
                                "kind": kind,
                                "target": name,
                                "property": prop_path,
                                "mismatch_type": "non_number_for_numeric_prop",
                                "mock_type": lf.get("type"),
                                "mock_value": lf.get("value"),
                            })
                            break

            # Check methods
            for mpath in sorted(spec["methods"].keys()):
                parts = mpath.split(".")
                found, leaves, case_hit = _lookup_mock_path(mock_obj, parts)
                if not found:
                    missing_methods.append({
                        "kind": kind,
                        "target": name,
                        "method": mpath,
                        "case_mismatch": case_hit,
                    })
                elif all(lf.get("type") != "function" for lf in leaves):
                    nullable_and_type_mismatches.append({
                        "kind": kind,
                        "target": name,
                        "property": mpath,
                        "mismatch_type": "method_is_not_function_in_mock",
                        "mock_types": sorted({lf.get("type") for lf in leaves}),
                    })

    check_bucket("facet", merged_facets, mock_dump.get("facets", {}), mock_dump.get("core", {}))
    check_bucket("query", merged_queries, mock_dump.get("queries", {}), mock_dump.get("core", {}))

    # Check command groups & commands
    mock_cmds = mock_dump.get("commandGroups", {})
    missing_commands: List[Dict[str, Any]] = []
    for grp, cmds in sorted(merged_commands.items()):
        if grp not in mock_cmds:
            missing_targets["command_groups"].append(grp)
            continue
        mock_set = set(mock_cmds[grp])
        for c in sorted(cmds.keys()):
            if c not in mock_set:
                missing_commands.append({"command_group": grp, "command": c, "stateful": cmds[c]["stateful"]})

    # Check SolidJS models
    mock_solid = mock_dump.get("solidModels", {})
    for mroot, mspec in sorted(merged_solid.items()):
        if mroot not in mock_solid:
            missing_targets["solid_models"].append(mroot)
            continue
        for p in mspec["paths"]:
            parts = [seg for seg in p.replace("[]", ".[]").split(".") if seg]
            found, leaves, case_hit = _lookup_mock_path(mock_solid[mroot], parts)
            if not found:
                if case_hit:
                    case_mismatches.append({
                        "kind": "solid_model",
                        "target": mroot,
                        "official_property": p,
                        "mock_property": ".".join(parts[:-1] + [case_hit]),
                    })
                elif not (leaves and leaves[0].get("type") == "empty_array"):
                    missing_properties.append({
                        "kind": "solid_model",
                        "target": mroot,
                        "property": p,
                        "reason": "missing_key",
                        "expected_types": [],
                        "nullable_checks": [],
                        "empty_string_checks": [],
                    })

    # Explicit semantic misspellings caught via IDA + JS cross-check that don't share identical lowercase letters
    semantic_misspellings = [
        {
            "target": "vanilla.inbox",
            "mock_path": "inboxMessages[].images[].url",
            "official_path": "inboxMessages[].images[].nonAnimatedUrl & animatedUrl",
            "impact": "CRITICAL: gJ checks `\"\" != images[r]?.nonAnimatedUrl && isLoaded` which evaluates TRUE for `undefined`, firing 2x 404 `/harness/undefined` and broken hero image on `/message/msg-news-1`.",
        },
        {
            "target": "vanilla.inbox",
            "mock_path": "inboxMessages[].body & inboxMessages[].header",
            "official_path": "inboxMessages[].content & inboxMessages[].title",
            "impact": "HIGH: PJ reads `message.content`; body text renders empty on `/message/msg-news-1`.",
        },
        {
            "target": "vanilla.achievements & vanilla.playerAchievements",
            "mock_path": "data.achievements[0].rewardImage = \"id://world-1\"",
            "official_path": "1:1 square icon (e.g. `geo-item://...`)",
            "impact": "HIGH: `.ed9bf7a83394165d7ea8` is `4.8rem x 4.8rem` (72x72px 1:1); 800x450 `id://world-1` stretches at ratio 1.78 on `/achievements`, `/profile/overview`, and `/profile`.",
        },
        {
            "target": "vanilla.social.* (per-DTO casing contrast)",
            "mock_path": "friendsList/realmsStories/giftingFriends vs recommendedFriendsList/recentlyPlayedWithList/followersList/search/xboxLiveUserQuery",
            "official_path": "`gamerTag` (camelCase) on SocialPlayer / realmsStories.player / giftingFriends vs `gamertag` (lowercase) on GMe list queries & xboxLiveUserQuery",
            "impact": "INFO: Official Bedrock 1.26.71 uses camelCase `gamerTag` in `SocialPlayer`, `realmsStories.player`, and `giftingFriends.purchaseConfirmationQuery`, but lowercase `gamertag` in `recommendedFriendsList`, `recentlyPlayedWithList`, `followersList`, `social.search`, and `xboxLiveUserQuery` (verified in IDA + `index-*.js::GMe`).",
        },
    ]

    # Exact root causes of all 16 flagged routes from visual_integrity_report.json
    flagged_routes_root_causes = build_16_flagged_routes_analysis(visual_report_path)

    return {
        "summary": {
            "missing_facets": len(missing_targets["facets"]),
            "missing_queries": len(missing_targets["queries"]),
            "missing_command_groups": len(missing_targets["command_groups"]),
            "missing_commands": len(missing_commands),
            "missing_solid_models": len(missing_targets["solid_models"]),
            "missing_properties_total": len(missing_properties),
            "missing_properties_missing_key": sum(1 for x in missing_properties if x["reason"] == "missing_key"),
            "missing_properties_empty_array": sum(1 for x in missing_properties if x["reason"] == "empty_array_in_mock"),
            "missing_methods": len(missing_methods),
            "case_mismatches": len(case_mismatches),
            "nullable_and_type_mismatches": len(nullable_and_type_mismatches),
            "image_aspect_mismatches": len(image_aspect_mismatches),
            "flagged_routes_diagnosed": len(flagged_routes_root_causes),
        },
        "missing_targets": missing_targets,
        "missing_commands": missing_commands,
        "missing_properties": missing_properties,
        "missing_methods": missing_methods,
        "case_mismatches": case_mismatches,
        "semantic_misspellings": semantic_misspellings,
        "nullable_and_type_mismatches": nullable_and_type_mismatches,
        "image_aspect_mismatches": image_aspect_mismatches,
        "flagged_routes_root_causes": flagged_routes_root_causes,
    }


def build_16_flagged_routes_analysis(visual_report_path: Optional[Path]) -> List[Dict[str, Any]]:
    report_by_id: Dict[str, Any] = {}
    if visual_report_path and visual_report_path.is_file():
        rep = json.loads(visual_report_path.read_text(encoding="utf-8"))
        for item in rep.get("flagged", []):
            report_by_id[item["id"]] = item

    known_diagnoses = [
        {
            "id": "inbox_message_details",
            "entry": "index.html",
            "route": "/message/msg-news-1",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::wJ -> CJ -> PJ -> gJ -> TY",
            "offending_protocol": "vanilla.inbox.inboxMessages[0]",
            "root_cause": (
                "1) `mock_data.js` defines `images: [{ id: 'Primary', url: 'id://world-1', isLoaded: true }]` "
                "using `url` instead of the official `nonAnimatedUrl` and `animatedUrl` fields (verified in `gJ` "
                "and IDA `InboxMessageData`). Because `'' != undefined && isLoaded(true)` evaluates to `true`, "
                "`gJ` passes `undefined` for both `imageSrc` and `gifSrc` into `<TY>` -> `<ap>`, firing 2x HTTP 404 "
                "`/harness/undefined` and leaving a broken hero image (`naturalWidth=0`). "
                "2) `mock_data.js` also uses `body` instead of official `content` (verified in IDA `sub_14EE8A060` + `PJ`), "
                "so the message body text is missing."
            ),
            "exact_fix": (
                "In `mock_data.js` `vanilla.inbox.inboxMessages[*]`, add `nonAnimatedUrl: 'id://...'`, `animatedUrl: ''`, "
                "`content: ...` (matching C++ `InboxMessageData`), plus `senderXuid: ''`, `senderProfileImage: ''`, `giftId: null`, `style: 0`."
            ),
        },
        {
            "id": "screenshot_showcase",
            "entry": "index.html",
            "route": "/screenshot-showcase?xuid=2535412345678901&playerName=SteveBuilder&relation=0",
            "category": "mock_data_bug + official_cohtml_quirk",
            "bundle_component": "index-*.js::a5 -> q1 -> X1.Empty",
            "offending_protocol": "vanilla.playerShowcasedGallery.screenshots",
            "root_cause": (
                "In official `q1`, non-featured empty placeholder slots (`4 - nonFeaturedScreenshots.length`) render "
                "`<X1.Empty>` WITHOUT passing `imgSrc`. Inside `X1.Empty`, `y = T(e => 'url(' + e + ')', [], [Q(l)])` "
                "produces `backgroundImage: 'url(undefined)'`! Cohtml ignores invalid `url(undefined)` silently, while "
                "Chromium issues HTTP GET `/harness/undefined` -> 404. Because `mock_data.js` only provides 1 non-featured "
                "showcased screenshot (`shot-2`), 3 empty slots trigger `url(undefined)`."
            ),
            "exact_fix": (
                "1) Populate 5 showcased screenshots (1 featured + 4 non-featured) in `vanilla.playerShowcasedGallery.screenshots` "
                "OR 2) filter `url(undefined)` / `url(null)` to `none` in `cohtml_mock_engine.js` `rewriteCssValue`."
            ),
        },
        {
            "id": "manage_showcase",
            "entry": "index.html",
            "route": "/manage-showcase",
            "category": "mock_data_bug + official_cohtml_quirk",
            "bundle_component": "index-*.js::R2 -> q1 -> X1.Empty",
            "offending_protocol": "vanilla.screenshotGallery.screenshots",
            "root_cause": (
                "Exact same mechanism as `/screenshot-showcase`: `mock_data.js` `vanilla.screenshotGallery.screenshots` "
                "only marks 1 non-featured item as `showcased: true` (`shot-2`), so `q1` renders 3 `<X1.Empty>` slots "
                "with `imgSrc = undefined` -> `backgroundImage: 'url(undefined)'` -> HTTP 404 `/harness/undefined`."
            ),
            "exact_fix": (
                "Filter `url(undefined)`/`url(null)` in `cohtml_mock_engine.js` `rewriteCssValue` (preserving the 'Pick a Screenshot' "
                "empty-slot UI cleanly with 0 network 404s) and ensure every screenshot has `lastModifiedTime`."
            ),
        },
        {
            "id": "moderate_realms_feed",
            "entry": "index.html",
            "route": "/moderate-realms-feed/world-1",
            "category": "mock_data_bug + harness_engine_bug",
            "bundle_component": "index-*.js::zIe -> DIe",
            "offending_protocol": "vanilla.realmsStories.reports.reports[0]",
            "root_cause": (
                "1) `mock_data.js` `reports[0]` omits `image` (`undefined`). `DIe` checks `m = ('' !== e.image)`, which "
                "evaluates `'' !== undefined` === `true` and renders `<img src={undefined}>` -> HTTP 404 `/harness/undefined`. "
                "2) `reports[0]` omits `deleteStatus`, `reportToXboxStatus`, `reportStatus`, `imageStatus`, `feedItemId`, `isEvent`, `isComment`. "
                "Because `cohtml_mock_engine.js` `FN_NAME_RE` matches `deleteStatus` (starts with `delete` + uppercase `S`, and `STATE_PROP_OVERRIDE_RE` "
                "requires characters between `[A-Z]` and `Status`), `deepReactiveWrap` returns a noop function for `e.deleteStatus`. "
                "`DIe` evaluates `K = null != e.deleteStatus && e.deleteStatus !== 0/1/2/8` -> `true`, falsely popping up the `FIe` "
                "'关闭最新资讯失败' error modal!"
            ),
            "exact_fix": (
                "Populate `feedItemId: 'story-1'`, `image: 'id://shot-1'` (or `''`), `imageStatus: 2`, `deleteStatus: 0`, "
                "`reportToXboxStatus: 0`, `reportStatus: 2`, `isEvent: false`, `isComment: false`, `timePosted: '...'`, "
                "`timePostedNarration: '...'` on `vanilla.realmsStories.reports.reports[*]`, and fix `STATE_PROP_OVERRIDE_RE` "
                "in `cohtml_mock_engine.js` so `deleteStatus` is not treated as a method."
            ),
        },
        {
            "id": "gifting_purchase_confirm",
            "entry": "index.html",
            "route": "/gifting-purchase-confirm",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::gte -> fte (query: Zee = vanilla.giftingFriends.purchaseConfirmationQuery)",
            "offending_protocol": "vanilla.giftingFriends.purchaseConfirmationQuery",
            "root_cause": (
                "`mock_data.js` has NO curated handler for `vanilla.giftingFriends.purchaseConfirmationQuery` and falls back to "
                "`VERIFIED_347_SCHEMA_DEFAULTS` where `offerImagePath: ''`, `gamerTag: ''`, `offerTitle: ''`, `gamerIcon: false` (wrong type!), "
                "`minecoinPrice: ''`, `purchaseInProgress: 0` (wrong type!). `<img src=''>` resolves to the HTML page URL "
                "`/harness/index.html?route=...`, causing `naturalWidth=0` broken image and blank gift card/recipient."
            ),
            "exact_fix": (
                "Add curated `vanilla.giftingFriends.purchaseConfirmationQuery` in `mock_data.js` with `offerTitle`, "
                "`offerImagePath: 'id://wish-1'`, `isPersona: false`, `gamerTag: 'AlexCrafter'`, `gamerIcon: 'profile-img://AlexCrafter'`, "
                "`minecoinPrice: 830`, `cashPrice: '$4.99'`, `currencyDisclaimer: '...'`, `purchaseInProgress: false`."
            ),
        },
        {
            "id": "gifting_purchase_complete",
            "entry": "index.html",
            "route": "/gifting-purchase-complete",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::ute -> dte (query: Zee = vanilla.giftingFriends.purchaseConfirmationQuery)",
            "offending_protocol": "vanilla.giftingFriends.purchaseConfirmationQuery",
            "root_cause": (
                "Exact same root cause as `/gifting-purchase-confirm`: `vanilla.giftingFriends.purchaseConfirmationQuery` "
                "returns fallback `offerImagePath: ''` -> `<img src=''>` resolves to HTML document -> broken image, and empty `gamerTag`/`offerTitle`."
            ),
            "exact_fix": "Fixed simultaneously by populating `vanilla.giftingFriends.purchaseConfirmationQuery` in `mock_data.js`.",
        },
        {
            "id": "priority_achievements",
            "entry": "index.html",
            "route": "/achievements",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::cX -> achievement row `.ed9bf7a83394165d7ea8`",
            "offending_protocol": "vanilla.achievements.data.achievements[0].rewardImage",
            "root_cause": (
                "`ach-1` ('Taking Inventory') sets `rewardImage: 'id://world-1'`, which serves `CreateNewProject.png` "
                "at `800x450` (16:9, aspect ratio `1.78`). Official CSS `.ed9bf7a83394165d7ea8` sizes `rewardImage` to "
                "`width: 4.8rem; height: 4.8rem` (`72x72px` at guiScale=3, strict `1:1` square!), stretching the 16:9 image by 1.78x. "
                "(All other achievements already use `geo-item://...` 1:1 icons for `rewardImage`.)"
            ),
            "exact_fix": "Change `ach-1.rewardImage` in `vanilla.achievements` (and `vanilla.playerAchievements`) from `'id://world-1'` to a 1:1 icon such as `'geo-item://elytra'` or `'geo-item://chest'`.",
        },
        {
            "id": "priority_profile",
            "entry": "index.html",
            "route": "/profile/overview",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::PDe -> TDe -> recent achievements row `.ed9bf7a83394165d7ea8`",
            "offending_protocol": "vanilla.playerAchievements.data.achievements[0].rewardImage",
            "root_cause": (
                "Exact same 16:9-in-1:1 mismatch: `vanilla.playerAchievements.data.achievements[0]` (`ach-1`) sets "
                "`rewardImage: 'id://world-1'` (`800x450`), rendered inside the `4.8rem x 4.8rem` (`72x72px`) 1:1 reward icon box."
            ),
            "exact_fix": "Change `ach-1.rewardImage` in `vanilla.playerAchievements` to a 1:1 `geo-item://...` icon.",
        },
        {
            "id": "redirect_profile",
            "entry": "index.html",
            "route": "/profile",
            "category": "mock_data_bug",
            "bundle_component": "index-*.js::PDe (normalized to `/profile/overview`)",
            "offending_protocol": "vanilla.playerAchievements.data.achievements[0].rewardImage",
            "root_cause": "Redirects to `/profile/overview` and hits the exact same `ach-1.rewardImage: 'id://world-1'` (800x450 in 72x72 1:1 box) stretch.",
            "exact_fix": "Fixed simultaneously by changing `ach-1.rewardImage` in `vanilla.playerAchievements` to a 1:1 `geo-item://...` icon.",
        },
        {
            "id": "priority_editor_menu",
            "entry": "editor-menu.html",
            "route": "/editor-menu",
            "category": "official_hbui_unmatched_route",
            "bundle_component": "editor-menu-*.js::OD (`<UE defaultRoute='/editor-menu/play'>`)",
            "offending_protocol": "core:router (route table mismatch)",
            "root_cause": (
                "Official `editor-menu-*.js` (`routes.json`) ONLY registers `/editor-menu/play/servers/add`, "
                "`/editor-menu/play/servers/:id/:type/edit`, `/editor-menu/play/:tab/:id?/:type?`, and redirect "
                "`/editor-menu/play` -> `/editor-menu/play/projects`. Bare `/editor-menu` does not match any `<Route>`, "
                "so React Router renders empty `#root` (0 text)."
            ),
            "exact_fix": "Use `/editor-menu/play/projects` as the route in visual audit / harness navigation (or normalize `/editor-menu` -> `/editor-menu/play/projects` in `cohtml_mock_engine.js`).",
        },
        {
            "id": "global_error_modal_editor_menu",
            "entry": "editor-menu.html",
            "route": "/None",
            "category": "official_hbui_unmatched_route",
            "bundle_component": "editor-menu-*.js::OD (`errorComponent: cS`)",
            "offending_protocol": "core:router",
            "root_cause": (
                "`/None` is not a registered route in `editor-menu.html`. `errorComponent: cS` is a React ErrorBoundary "
                "(only shown when a runtime exception is thrown), NOT a 404 fallback, so unmatched routes intentionally render empty."
            ),
            "exact_fix": "Not a mock_data defect; exclude synthetic error-boundary sentinel route `/None` from blank-screen failures or trigger error state explicitly.",
        },
        {
            "id": "gameplay.pause_menu_debug_drawer",
            "entry": "gameplay.html",
            "route": "/gameplay/pause-menu/debug-drawer",
            "category": "official_hbui_retail_stripped_stub",
            "bundle_component": "gameplay-*.js::_k -> Ik -> xk",
            "offending_protocol": "none (compile-time stripped in retail Bedrock 1.26.71)",
            "root_cause": (
                "In retail Bedrock 1.26.71 `gameplay-5676b62d55c3faa505e6.js`, `Ik` literally renders "
                "`drawerContent: t => e.createElement(e.Fragment, null)` and `xk` returns `e.createElement(e.Fragment, null)`. "
                "The debug drawer content is compiled out in non-dev retail builds, so it intentionally renders 0 text."
            ),
            "exact_fix": "Not a mock_data defect; mark `/gameplay/pause-menu/debug-drawer` as retail-stripped overlay in audit expectations.",
        },
        {
            "id": "gameplay.error_modal",
            "entry": "gameplay.html",
            "route": "/<routerdefault",
            "category": "official_hbui_unmatched_route",
            "bundle_component": "gameplay-*.js::Lk (`errorComponent: gO`)",
            "offending_protocol": "core:router",
            "root_cause": "Synthetic unmatched sentinel path `/<routerdefault` matches no `<Route>` in `gameplay.html`; `errorComponent` only renders on thrown exceptions.",
            "exact_fix": "Not a mock_data defect; exclude sentinel route `/<routerdefault` from blank-screen assertions.",
        },
        {
            "id": "gameplay_react.block_actors_stub",
            "entry": "gameplay-react.html",
            "route": "/gameplay/block-actors/chest",
            "category": "official_hbui_retail_stripped_stub",
            "bundle_component": "gameplay-react-*.js::cN -> dO",
            "offending_protocol": "none (official stub `function dO(){return null}`)",
            "root_cause": (
                "In official Bedrock 1.26.71 `gameplay-react-b834e454e638f910f359.js` (@538548), the route component "
                "for `/gameplay/block-actors/:id` is literally `function dO(){return null}`. Bedrock 1.26.71 migrated "
                "all block-actor containers to `gameplay-solid.html`."
            ),
            "exact_fix": "Not a mock_data defect; official retired stub (active implementation lives in `gameplay-solid.html`).",
        },
        {
            "id": "gameplay_react.inventory_stub",
            "entry": "gameplay-react.html",
            "route": "/gameplay/inventory",
            "category": "official_hbui_retail_stripped_stub",
            "bundle_component": "gameplay-react-*.js::cN -> fO",
            "offending_protocol": "none (official stub `function fO(){return null}`)",
            "root_cause": (
                "In official Bedrock 1.26.71 `gameplay-react-b834e454e638f910f359.js` (@538574), the route component "
                "for `/gameplay/inventory` is literally `function fO(){return null}` (superseded by `gameplay-solid.html`)."
            ),
            "exact_fix": "Not a mock_data defect; official retired stub (active implementation lives in `gameplay-solid.html`).",
        },
        {
            "id": "gameplay_react.error_modal",
            "entry": "gameplay-react.html",
            "route": "/<routerdefault",
            "category": "official_hbui_unmatched_route",
            "bundle_component": "gameplay-react-*.js::cN (`errorComponent: uO`)",
            "offending_protocol": "core:router",
            "root_cause": "Synthetic unmatched sentinel path `/<routerdefault` matches no `<Route>` in `gameplay-react.html`; `errorComponent` only renders on thrown exceptions.",
            "exact_fix": "Not a mock_data defect; exclude sentinel route `/<routerdefault` from blank-screen assertions.",
        },
    ]

    for diag in known_diagnoses:
        rep_item = report_by_id.get(diag["id"])
        if rep_item:
            diag["observed_issues"] = rep_item.get("issues", [])
            diag["bad_reqs"] = rep_item.get("bad_reqs", [])
            diag["broken_imgs"] = rep_item.get("info", {}).get("brokenImgs", [])
            diag["stretched_imgs"] = rep_item.get("info", {}).get("stretchedImgs", [])
    return known_diagnoses


# =============================================================================
# 6. Merge Per-Bundle Results & Build Curated Variant/Enum Catalog
# =============================================================================
def _merge_protocol_bucket(bundle_results: List[Dict[str, Any]], field: str) -> Dict[str, Any]:
    merged: Dict[str, Any] = {}
    for br in bundle_results:
        bname = br["bundle"]
        for name, spec in br[field].items():
            entry = merged.setdefault(name, {
                "bundles": [],
                "arg_counts": set(),
                "sample_args": set(),
                "properties": {},
                "methods": {},
            })
            if bname not in entry["bundles"]:
                entry["bundles"].append(bname)
            entry["arg_counts"].update(spec.get("arg_counts", []))
            entry["sample_args"].update(spec.get("sample_args", []))

            for p, pd in spec.get("properties", {}).items():
                pe = entry["properties"].setdefault(p, {
                    "types": set(),
                    "writable": False,
                    "nullable_checks": set(),
                    "empty_string_checks": set(),
                    "enum_comparisons": set(),
                    "image_containers": [],
                })
                pe["types"].update(pd.get("types", []))
                pe["writable"] = pe["writable"] or bool(pd.get("writable", False))
                pe["nullable_checks"].update(pd.get("nullable_checks", []))
                pe["empty_string_checks"].update(pd.get("empty_string_checks", []))
                pe["enum_comparisons"].update(pd.get("enum_comparisons", []))
                for ic in pd.get("image_containers", []):
                    if ic not in pe["image_containers"]:
                        pe["image_containers"].append(ic)

            for m, md in spec.get("methods", {}).items():
                me = entry["methods"].setdefault(m, {"arg_counts": set()})
                me["arg_counts"].update(md.get("arg_counts", []))

    out: Dict[str, Any] = {}
    for name in sorted(merged.keys()):
        e = merged[name]
        props_out = {}
        for p in sorted(e["properties"].keys()):
            pd = e["properties"][p]
            props_out[p] = {
                "types": sorted(pd["types"]),
                "writable": pd["writable"],
                "nullable_checks": sorted(pd["nullable_checks"]),
                "empty_string_checks": sorted(pd["empty_string_checks"]),
                "enum_comparisons": sorted(pd["enum_comparisons"]),
                "image_containers": pd["image_containers"],
            }
        methods_out = {
            m: {"arg_counts": sorted(md["arg_counts"])}
            for m, md in sorted(e["methods"].items())
        }
        out[name] = {
            "bundles": sorted(e["bundles"]),
            "arg_counts": sorted(e["arg_counts"]),
            "sample_args": sorted(e["sample_args"]),
            "properties": props_out,
            "methods": methods_out,
        }
    return out


def _identify_key_enums(bundle_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Identify semantically named key enums & variant tables across all 6 bundles."""
    key_enum_signatures = {
        "SettingState": {"Enabled", "Disabled", "Hidden"},
        "SettingType": {"Number", "Boolean", "String", "Option", "Action", "Text", "GroupInfo", "Banner"},
        "SettingError": {"SettingNotFound", "WrongType"},
        "SettingActionType": {"ExternalLink"},
        "SettingBannerType": {"Notice", "Neutral"},
        "InboxInvType": {"NONE", "REALMS", "GAME"},
        "InboxInvStatus": {"NONE", "ACCEPTED", "REJECTED", "EXPIRED", "JOIN"},
        "InboxCategory": {"NEWS", "INVITES", "REALMS", "MARKETPLACEPASS", "GIFTS", "FEEDBACK"},
        "InboxTemplate": {"IMAGETEXT", "GAMEDROP", "RECEIVEDGIFT"},
        "ReceivedGiftStatus": {"UNKNOWN", "LOADING", "ACCEPTED"},
        "ServerTabFabType": {"ExperienceFab", "BannerFab", "ExperienceListFab", "TileListFab"},
        "DynamicFabType": {"ClientDrivenRecentlyPlayedFab", "SubscriptionUpsellSlimBannerFab", "TileListFab"},
        "RealmsStoriesFetchStatus": {"Idle", "InProgress", "Success", "InternalError", "FetchFailed", "RateLimit"},
        "RealmsStoriesMutationStatus": {"Idle", "InProgress", "Success", "UploadFailed", "PostingFailed", "RateLimit"},
        "RealmsModerationDeletionState": {"Idle", "DeleteComment", "DeletePost", "Dismiss", "isDeleting", "isDismissing"},
        "PlatformType": {"iOS", "Google", "UWP_GDK_PC", "Xbox", "PS4", "Win32"},
        "InputMethod": {"Gamepad", "Touch", "Mouse", "Keyboard"},
        "GameplayContainerEnum": {"AnvilInputContainer", "AnvilMaterialContainer", "AnvilResultPreviewContainer"},
        "EditorServerUXEventChannels": {"ServerActionEvents", "ServerUXEvents"},
        "EditorClientUXEventChannels": {"ClientActionEvents", "ClientUXEvents", "ClientLifecycleEvents"},
        "EditorModalTool": {"Selection", "BrushPaint", "PastePreview"},
        "EditorActionBarItem": {"Settings", "Realms", "Fill"},
        "EditorDataStoreAction": {"Create", "Update", "Destroy", "Custom", "Passthrough"},
        "DduiDefinitionType": {"Composition", "Root"},
        "AsyncTaskState": {"Idle", "Working", "Done"},
    }

    named_enums: Dict[str, Any] = {}
    all_ts_enums_by_bundle: Dict[str, Any] = {}
    named_tables: Dict[str, Any] = {}

    for br in bundle_results:
        bname = br["bundle"]
        all_ts_enums_by_bundle[bname] = br["ts_enums"]
        for tsym, tval in br.get("named_tables", {}).items():
            label = {
                "$9": "ServerTab_ExperienceList_Variants ($9)",
                "Fue": "Settings_SideMenu_IconKeys (Fue)",
                "UOe": "MarketplacePass_PDP_FabComponents (UOe)",
                "C9": "ServerTab_BadgeRoleMap (C9)",
            }.get(tsym, tsym)
            named_tables[label] = {"bundle": bname, "symbol": tsym, **tval}

        for esym, edata in br["ts_enums"].items():
            mkeys = set(edata["members"].keys())
            for kname, required in key_enum_signatures.items():
                if required.issubset(mkeys) and kname not in named_enums:
                    named_enums[kname] = {
                        "bundle": bname,
                        "symbol": edata["symbol"],
                        "kind": edata["kind"],
                        "members": edata["members"],
                    }

    return {
        "key_enums": dict(sorted(named_enums.items())),
        "named_variant_tables": dict(sorted(named_tables.items())),
        "all_ts_enums_by_bundle": all_ts_enums_by_bundle,
    }


def _consolidate_image_properties(
    bundle_results: List[Dict[str, Any]],
    merged_facets: Dict[str, Any],
    merged_queries: Dict[str, Any],
) -> Dict[str, Any]:
    by_ratio: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    seen: Set[Tuple[str, str, str, str]] = set()

    for br in bundle_results:
        bname = br["bundle"]
        for u in br.get("image_usages", []):
            key = (u["targetKind"], u["targetName"], u["property"], u["containerRatio"])
            if key in seen:
                continue
            seen.add(key)
            bucket_ratio = u["containerRatio"]
            if bucket_ratio not in ("16:9", "1:1", "10:3", "unspecified"):
                bucket_ratio = "custom"
            by_ratio[bucket_ratio].append({
                "bundle": bname,
                **u,
            })

    # Also collect any property named like an image/icon/thumbnail/avatar/qr/banner that wasn't directly traced to JSX
    heuristic_img_re = re.compile(
        r"(?:image|img|icon|thumb|thumbnail|avatar|pic|photo|banner|logo|qrCode|screenshot|nonAnimatedUrl|animatedUrl|localPath)$",
        re.I,
    )
    heuristic_list: List[Dict[str, Any]] = []
    for kind, bucket in (("facet", merged_facets), ("query", merged_queries)):
        for tname, spec in bucket.items():
            for prop, pinfo in spec["properties"].items():
                leaf = prop.split(".")[-1]
                if heuristic_img_re.search(leaf):
                    containers = pinfo["image_containers"]
                    if containers:
                        inferred = containers[0]["ratio"]
                    elif re.search(r"(?:icon|avatar|profilePic|gamerIcon|rewardImage|qrCode)$", leaf, re.I):
                        inferred = "1:1 (semantic)"
                    elif re.search(r"(?:thumbnail|screenshot|previewImg|offerImage|banner|nonAnimatedUrl|animatedUrl|displayImage|slotImage|backgroundImage)$", leaf, re.I):
                        inferred = "16:9 (semantic)"
                    else:
                        inferred = "unspecified"
                    heuristic_list.append({
                        "kind": kind,
                        "target": tname,
                        "property": prop,
                        "container_ratio": inferred,
                        "direct_jsx_evidence": containers,
                    })

    return {
        "direct_jsx_image_usages_by_ratio": {
            k: sorted(v, key=lambda x: (x["targetKind"], x["targetName"], x["property"]))
            for k, v in sorted(by_ratio.items())
        },
        "all_image_url_properties": sorted(
            heuristic_list, key=lambda x: (x["kind"], x["target"], x["property"])
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Bedrock 1.26.71 Ore UI Protocol Schema & Native Sounds")
    parser.add_argument("--mc-root", type=Path, default=DEFAULT_MC_ROOT)
    parser.add_argument("--mock-data", type=Path, default=DEFAULT_MOCK_PATH)
    parser.add_argument("--visual-report", type=Path, default=DEFAULT_VISUAL_REPORT)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_PATH)
    args = parser.parse_args()

    hbui_dir = args.mc_root / "data" / "gui" / "dist" / "hbui"
    js_files = sorted(hbui_dir.glob("*.js"))
    if len(js_files) != 6:
        raise RuntimeError(f"Expected 6 official hbui JS bundles in {hbui_dir}, found {len(js_files)}")

    # Pair each JS bundle with its corresponding CSS bundle
    bundle_pairs = []
    js_texts: Dict[str, str] = {}
    for jf in js_files:
        prefix = jf.name.rsplit("-", 1)[0]
        css_matches = sorted(hbui_dir.glob(f"{prefix}-*.css"))
        css_path = str(css_matches[0]) if css_matches else None
        bundle_pairs.append({"js": str(jf), "css": css_path})
        js_texts[jf.name] = jf.read_text(encoding="utf-8", errors="replace")

    # 1. Run TypeScript AST analyzer via Node.js
    env = dict(**__import__("os").environ)
    env["EXTRACT_CFG"] = json.dumps({
        "tsModulePath": str(TS_MODULE_PATH),
        "bundles": bundle_pairs,
    })
    ast_proc = subprocess.run(
        ["node", "-"],
        input=NODE_AST_EXTRACTOR_JS,
        text=True,
        capture_output=True,
        encoding="utf-8",
        env=env,
    )
    if ast_proc.returncode != 0:
        raise RuntimeError(f"Node AST extractor failed ({ast_proc.returncode}):\n{ast_proc.stderr}")
    ast_data = json.loads(ast_proc.stdout)
    bundle_results: List[Dict[str, Any]] = ast_data["bundles"]

    # 2. Merge facets, queries, commands, solid models, editor events, sounds across all 6 bundles
    merged_facets = _merge_protocol_bucket(bundle_results, "facets")
    merged_queries = _merge_protocol_bucket(bundle_results, "queries")

    merged_commands: Dict[str, Dict[str, Any]] = {}
    for br in bundle_results:
        bname = br["bundle"]
        for grp, cmds in br["command_groups"].items():
            g_entry = merged_commands.setdefault(grp, {})
            for cmd, cdata in cmds.items():
                ce = g_entry.setdefault(cmd, {"bundles": [], "stateful": False, "arg_counts": set()})
                if bname not in ce["bundles"]:
                    ce["bundles"].append(bname)
                ce["stateful"] = ce["stateful"] or bool(cdata.get("stateful"))
                ce["arg_counts"].update(cdata.get("arg_counts", []))
    merged_commands_clean = {
        grp: {
            cmd: {
                "bundles": sorted(cd["bundles"]),
                "stateful": cd["stateful"],
                "arg_counts": sorted(cd["arg_counts"]),
            }
            for cmd, cd in sorted(cmds.items())
        }
        for grp, cmds in sorted(merged_commands.items())
    }

    merged_solid: Dict[str, Any] = {}
    solid_attributes: List[str] = []
    editor_events: Dict[str, Any] = {}
    hbui_sound_refs: Dict[str, Dict[str, Any]] = {}
    for br in bundle_results:
        bname = br["bundle"]
        for r, mdata in br.get("solid_models", {}).items():
            merged_solid[r] = mdata
        if br.get("solid_attributes"):
            solid_attributes = br["solid_attributes"]
        if br.get("editor_events"):
            editor_events[bname] = br["editor_events"]
        for sid, usages in br.get("sounds", {}).items():
            se = hbui_sound_refs.setdefault(sid, {"bundles": set(), "usages": []})
            se["bundles"].add(bname)
            for u in usages:
                u_rec = {"bundle": bname, **u}
                if u_rec not in se["usages"]:
                    se["usages"].append(u_rec)

    # 3. Extract official sound_definitions.json across all packs (loose + .brarchive)
    sound_definitions = extract_sound_definitions(args.mc_root, hbui_sound_refs, js_texts)

    # 4. Inspect mock_data.js live runtime state (strictly read-only in Node vm)
    env_mock = dict(**__import__("os").environ)
    env_mock["MOCK_DATA_PATH"] = str(args.mock_data)
    mock_proc = subprocess.run(
        ["node", "-"],
        input=NODE_MOCK_INSPECTOR_JS,
        text=True,
        capture_output=True,
        encoding="utf-8",
        env=env_mock,
        check=True,
    )
    mock_dump = json.loads(mock_proc.stdout)

    # 5. Diff official schema vs mock_data.js + diagnose all 16 flagged routes
    mock_diff = build_mock_diff(
        merged_facets,
        merged_queries,
        merged_commands_clean,
        merged_solid,
        mock_dump,
        args.visual_report,
    )

    # 6. Consolidate enums, variant tables, image properties, IDA C++ verification, and routes
    enums_and_variants = _identify_key_enums(bundle_results)
    image_url_properties = _consolidate_image_properties(bundle_results, merged_facets, merged_queries)
    ida_verification = build_ida_cpp_verification()

    routes_manifest = {}
    for rjson in sorted(hbui_dir.glob("routes*.json")):
        routes_manifest[rjson.name] = json.loads(rjson.read_text(encoding="utf-8"))

    total_facet_props = sum(len(v["properties"]) for v in merged_facets.values())
    total_facet_methods = sum(len(v["methods"]) for v in merged_facets.values())
    total_query_props = sum(len(v["properties"]) for v in merged_queries.values())
    total_query_methods = sum(len(v["methods"]) for v in merged_queries.values())
    total_commands = sum(len(v) for v in merged_commands_clean.values())
    total_ts_enums = sum(len(br["ts_enums"]) for br in bundle_results)

    schema = {
        "metadata": {
            "bedrock_version": "1.26.71",
            "hbui_root": str(hbui_dir),
            "bundles_scanned": [br["bundle"] for br in bundle_results],
            "summary": {
                "legacy_facets_count": len(merged_facets),
                "legacy_facet_properties_count": total_facet_props,
                "legacy_facet_methods_count": total_facet_methods,
                "modern_queries_count": len(merged_queries),
                "modern_query_properties_count": total_query_props,
                "modern_query_methods_count": total_query_methods,
                "command_groups_count": len(merged_commands_clean),
                "commands_count": total_commands,
                "solid_model_roots_count": len(merged_solid),
                "solid_data_bind_attributes_count": len(solid_attributes),
                "ts_enums_total_across_bundles": total_ts_enums,
                "key_enums_identified": len(enums_and_variants["key_enums"]),
                "named_variant_tables": len(enums_and_variants["named_variant_tables"]),
                "image_url_properties_total": len(image_url_properties["all_image_url_properties"]),
                "direct_jsx_image_usages": sum(len(v) for v in image_url_properties["direct_jsx_image_usages_by_ratio"].values()),
                "sound_definitions_merged_total": sound_definitions["total_merged_definitions_in_packs"],
                "hbui_referenced_sounds_count": sound_definitions["hbui_referenced_count"],
                "ui_and_gameplay_ui_sounds_count": sound_definitions["ui_and_gameplay_ui_count"],
                "ida_cpp_verified_domains": len(ida_verification["verified_targets"]),
            },
        },
        "bundles": {
            br["bundle"]: {
                "bytes": br["bytes"],
                "wrappers": br["wrappers"],
                "facets_count": len(br["facets"]),
                "queries_count": len(br["queries"]),
                "command_groups_count": len(br["command_groups"]),
                "routes_count": len(br["routes"]),
                "routes": br["routes"],
            }
            for br in bundle_results
        },
        "routes_manifests": routes_manifest,
        "facets": merged_facets,
        "queries": merged_queries,
        "command_groups": merged_commands_clean,
        "solid_models": {
            "data_bind_attributes": solid_attributes,
            "models": merged_solid,
        },
        "editor_events": editor_events,
        "enums_and_variants": enums_and_variants,
        "image_url_properties": image_url_properties,
        "sound_definitions": sound_definitions,
        "ida_cpp_verification": ida_verification,
        "mock_diff": mock_diff,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({
        "output": str(args.out),
        "output_bytes": args.out.stat().st_size,
        "summary": schema["metadata"]["summary"],
        "mock_diff_summary": schema["mock_diff"]["summary"],
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
