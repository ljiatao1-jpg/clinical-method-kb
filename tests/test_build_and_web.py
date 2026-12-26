"""Black-box tests for scripts/build.py, docs/, kb_bundle.json, and standalone index.html."""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any

from scripts.build import _render_ai_index, build_all
from scripts.schema import MAIN_CATEGORY_IDS, SIDE_CATEGORY_IDS, load_json, load_kb_tracks, save_json
from tests import (
    CHROME_EXE,
    DATA_DIR,
    DOCS_DIR,
    EDGE_EXE,
    INDEX_HTML_PATH,
    NODE_EXE,
    REPO_ROOT,
    TEMPLATE_PATH,
    build_fixture_kb,
)

NODE_INTERACTION_HARNESS = r"""
const fs = require('fs');
const vm = require('vm');
const assert = require('assert');

const htmlPath = process.argv[2];
const expectedMain = Number(process.argv[3]);
const expectedSide = Number(process.argv[4]);
const htmlText = fs.readFileSync(htmlPath, 'utf8');

function unescapeEntities(s) {
  return String(s || '')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/&middot;/g, '·')
    .replace(/&times;/g, '×')
    .replace(/&amp;/g, '&');
}

function parseAttrs(attrStr) {
  const attrs = {};
  const re = /([A-Za-z_:][A-Za-z0-9_.:-]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?/g;
  let m;
  while ((m = re.exec(attrStr)) !== null) {
    const key = m[1];
    const val = m[2] !== undefined ? m[2] : (m[3] !== undefined ? m[3] : (m[4] !== undefined ? m[4] : ''));
    attrs[key] = unescapeEntities(val);
  }
  return attrs;
}

class MockClassList {
  constructor(el) { this.el = el; }
  _set() {
    const raw = this.el.attrs['class'] || '';
    return new Set(raw.split(/\s+/).filter(Boolean));
  }
  _save(set) {
    if (set.size === 0) delete this.el.attrs['class'];
    else this.el.attrs['class'] = Array.from(set).join(' ');
  }
  contains(c) { return this._set().has(c); }
  add(c) { const s = this._set(); s.add(c); this._save(s); }
  remove(c) { const s = this._set(); s.delete(c); this._save(s); }
  toggle(c, force) {
    const s = this._set();
    const shouldAdd = force === undefined ? !s.has(c) : Boolean(force);
    if (shouldAdd) s.add(c); else s.delete(c);
    this._save(s);
    return shouldAdd;
  }
}

class MockElement {
  constructor(tag, attrs = {}) {
    this.tagName = String(tag || 'div').toUpperCase();
    this.attrs = { ...attrs };
    this.children = [];
    this.parentNode = null;
    this._text = '';
    this._rawHtml = '';
    this.style = {};
    this.listeners = {};
    this.classList = new MockClassList(this);
    this._value = attrs.value !== undefined ? String(attrs.value) : '';
  }
  get id() { return this.attrs.id || ''; }
  set id(v) { this.attrs.id = String(v); }
  get hidden() { return Object.prototype.hasOwnProperty.call(this.attrs, 'hidden'); }
  set hidden(v) {
    if (v) this.attrs.hidden = '';
    else delete this.attrs.hidden;
  }
  get value() { return this._value; }
  set value(v) { this._value = String(v ?? ''); }
  get textContent() {
    if (this.children.length === 0) return this._text;
    return this._text + this.children.map((c) => c.textContent).join('');
  }
  set textContent(v) {
    this.children = [];
    this._rawHtml = '';
    this._text = String(v ?? '');
  }
  get innerHTML() {
    if (this._rawHtml) return this._rawHtml;
    return this.children.map((c) => c.outerHTML).join('');
  }
  get outerHTML() {
    const attrPairs = Object.entries(this.attrs).map(([k, v]) => v === '' ? k : `${k}="${v}"`);
    const open = `<${this.tagName.toLowerCase()}${attrPairs.length ? ' ' + attrPairs.join(' ') : ''}>`;
    return `${open}${this.innerHTML || this._text}</${this.tagName.toLowerCase()}>`;
  }
  set innerHTML(html) {
    this._rawHtml = String(html ?? '');
    this._text = '';
    this.children = [];
    parseFragmentInto(this._rawHtml, this);
    if (this.tagName === 'SELECT') {
      const opts = this.querySelectorAll('option');
      if (opts.length > 0 && !this._value) {
        this._value = opts[0].getAttribute('value') || '';
      }
    }
  }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attrs, k) ? this.attrs[k] : null; }
  setAttribute(k, v) { this.attrs[k] = String(v ?? ''); }
  removeAttribute(k) { delete this.attrs[k]; }
  appendChild(child) {
    child.parentNode = this;
    this.children.push(child);
    return child;
  }
  removeChild(child) {
    this.children = this.children.filter((c) => c !== child);
    child.parentNode = null;
    return child;
  }
  remove() {
    if (this.parentNode) this.parentNode.removeChild(this);
  }
  focus() {}
  select() {}
  addEventListener(type, fn) {
    if (!this.listeners[type]) this.listeners[type] = [];
    this.listeners[type].push(fn);
  }
  dispatchEvent(type, extra = {}) {
    let cur = this;
    while (cur) {
      const fns = cur.listeners[type] || [];
      const ev = {
        type,
        target: this,
        currentTarget: cur,
        preventDefault() {},
        stopPropagation() {},
        ...extra,
      };
      for (const fn of fns) fn.call(cur, ev);
      cur = cur.parentNode;
    }
  }
  _matchesSimple(sel) {
    if (!sel) return false;
    if (sel.startsWith('#')) return this.id === sel.slice(1);
    if (sel.startsWith('.')) return this.classList.contains(sel.slice(1));
    const attrM = /^\[([A-Za-z0-9_-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\]]*)))?\]$/.exec(sel);
    if (attrM) {
      const key = attrM[1];
      if (!Object.prototype.hasOwnProperty.call(this.attrs, key)) return false;
      const expected = attrM[2] ?? attrM[3] ?? attrM[4];
      return expected === undefined ? true : this.attrs[key] === expected;
    }
    const dotIdx = sel.indexOf('.');
    if (dotIdx > 0) {
      return this.tagName.toLowerCase() === sel.slice(0, dotIdx).toLowerCase() &&
        this.classList.contains(sel.slice(dotIdx + 1));
    }
    return this.tagName.toLowerCase() === sel.toLowerCase();
  }
  matches(selector) {
    const parts = selector.trim().split(/\s+/);
    if (parts.length === 1) return this._matchesSimple(parts[0]);
    if (!this._matchesSimple(parts[parts.length - 1])) return false;
    let p = this.parentNode;
    for (let i = parts.length - 2; i >= 0; i--) {
      while (p && !p._matchesSimple(parts[i])) p = p.parentNode;
      if (!p) return false;
      p = p.parentNode;
    }
    return true;
  }
  closest(selector) {
    let cur = this;
    while (cur) {
      if (cur.matches(selector)) return cur;
      cur = cur.parentNode;
    }
    return null;
  }
  querySelectorAll(selector) {
    const out = [];
    const walk = (node) => {
      for (const ch of node.children) {
        if (ch.matches(selector)) out.push(ch);
        walk(ch);
      }
    };
    walk(this);
    return out;
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
}

const VOID_TAGS = new Set(['input', 'meta', 'link', 'br', 'hr', 'img']);
function parseFragmentInto(html, rootEl) {
  const stack = [rootEl];
  const tokenRe = /<(\/?)([A-Za-z][A-Za-z0-9-]*)((?:\s+[^<>]*?)?)(\/?)>|([^<]+)/g;
  let m;
  while ((m = tokenRe.exec(html)) !== null) {
    if (m[5] !== undefined) {
      const txt = unescapeEntities(m[5]);
      if (stack[stack.length - 1].children.length === 0) {
        stack[stack.length - 1]._text += txt;
      }
      continue;
    }
    const isClose = m[1] === '/';
    const tag = m[2].toLowerCase();
    const attrStr = m[3] || '';
    const selfClose = m[4] === '/' || VOID_TAGS.has(tag);
    if (isClose) {
      for (let i = stack.length - 1; i >= 1; i--) {
        if (stack[i].tagName.toLowerCase() === tag) {
          stack.length = i;
          break;
        }
      }
    } else {
      const el = new MockElement(tag, parseAttrs(attrStr));
      stack[stack.length - 1].appendChild(el);
      if (!selfClose) stack.push(el);
    }
  }
}

// Parse static HTML shell without script body
const scriptOpen = htmlText.indexOf('<script>');
const scriptClose = htmlText.lastIndexOf('</script>');
assert(scriptOpen !== -1 && scriptClose > scriptOpen, 'Missing inline <script> block');
const scriptBody = htmlText.slice(scriptOpen + '<script>'.length, scriptClose);
const bodyMatch = /<body[^>]*>([\s\S]*?)<script>/i.exec(htmlText);
assert(bodyMatch, 'Missing <body> shell');

const docRoot = new MockElement('body');
parseFragmentInto(bodyMatch[1], docRoot);

const mockDoc = {
  body: docRoot,
  getElementById(id) {
    return docRoot.querySelector('#' + id);
  },
  querySelectorAll(sel) {
    return docRoot.querySelectorAll(sel);
  },
  querySelector(sel) {
    return docRoot.querySelector(sel);
  },
  createElement(tag) {
    return new MockElement(tag);
  },
  execCommand() { return true; },
};

const winObj = {
  setTimeout(fn) { return 1; },
  navigator: {},
};
winObj.window = winObj;
winObj.document = mockDoc;

const ctx = vm.createContext({
  window: winObj,
  document: mockDoc,
  navigator: winObj.navigator,
  console,
  Math,
  Number,
  String,
  Boolean,
  Array,
  Object,
  RegExp,
  Set,
  encodeURIComponent,
});

vm.runInContext(scriptBody, ctx);

// 1) Initial Main track state
assert.strictEqual(mockDoc.getElementById('no-data-banner').hidden, true, 'no-data-banner must be hidden');
assert.strictEqual(mockDoc.getElementById('stat-main-count').textContent, String(expectedMain));
assert.strictEqual(mockDoc.getElementById('stat-side-count').textContent, String(expectedSide));
let visibleCards = docRoot.querySelectorAll('article.kb-card');
assert.strictEqual(visibleCards.length, expectedMain, 'Initial render must show all main cards');

const initialHtml = mockDoc.getElementById('kb-results').innerHTML;
assert(!/\bundefined\b/.test(initialHtml), 'Initial rendered cards contain "undefined"');
assert(!/\bNaN\b/.test(initialHtml), 'Initial rendered cards contain "NaN"');

// 2) Dual-tab switch to Side Track
mockDoc.getElementById('tab-side').dispatchEvent('click');
let sideCards = docRoot.querySelectorAll('article.kb-card');
assert.strictEqual(sideCards.length, expectedSide, 'Side tab must show all side cards');
assert(mockDoc.getElementById('kb-results').innerHTML.includes('side-pitfall-box'), 'Side cards must render pitfall box');

// Category filter on Side track (S1)
const s1Pill = mockDoc.getElementById('category-bar').querySelector('[data-category-filter="S1"]');
assert(s1Pill, 'S1 category pill missing');
s1Pill.dispatchEvent('click');
let s1Cards = docRoot.querySelectorAll('article.kb-card');
assert(s1Cards.length >= 1 && s1Cards.length < expectedSide, 'S1 filter did not narrow side cards');
assert.strictEqual(mockDoc.getElementById('category-desc-banner').hidden, false, 'Category desc banner should appear');

// 3) Switch back to Main track & test 3-facet + database filtering
mockDoc.getElementById('tab-main').dispatchEvent('click');
assert.strictEqual(docRoot.querySelectorAll('article.kb-card').length, expectedMain);

const outcomeSel = mockDoc.getElementById('facet-outcome');
const firstOutcomeOpt = outcomeSel.querySelectorAll('option')[1];
assert(firstOutcomeOpt, 'Outcome facet options missing');
outcomeSel.value = firstOutcomeOpt.getAttribute('value');
outcomeSel.dispatchEvent('change');
const afterFacet = docRoot.querySelectorAll('article.kb-card').length;
assert(afterFacet >= 1 && afterFacet <= expectedMain, 'Facet filter failed');

// Reset filters
mockDoc.getElementById('reset-filters').dispatchEvent('click');
assert.strictEqual(docRoot.querySelectorAll('article.kb-card').length, expectedMain, 'Reset failed to restore main count');

// 4) Status filter ("populated" vs "待补范例")
const popBtn = mockDoc.querySelector('[data-status-filter="populated"]');
popBtn.dispatchEvent('click');
const popCards = docRoot.querySelectorAll('article.kb-card');
assert(popCards.length >= 1 && popCards.length <= expectedMain, 'Status filter populated failed');
for (const c of popCards) assert.strictEqual(c.getAttribute('data-status'), 'populated');
const pendBtn = mockDoc.querySelector('[data-status-filter="待补范例"]');
if (pendBtn) {
  pendBtn.dispatchEvent('click');
  const pendCards = docRoot.querySelectorAll('article.kb-card');
  assert.strictEqual(pendCards.length, expectedMain - popCards.length, 'Status filter pending count mismatch');
}
mockDoc.getElementById('reset-filters').dispatchEvent('click');

// 5) Instant search
const searchInput = mockDoc.getElementById('search-input');
searchInput.value = 'M3-04';
searchInput.dispatchEvent('input');
const searchHits = docRoot.querySelectorAll('article.kb-card');
assert.strictEqual(searchHits.length, 1, 'Search for M3-04 must match 1 card');
assert.strictEqual(searchHits[0].getAttribute('data-card-id'), 'M3-04');

searchInput.value = 'NONEXISTENT_QUERY_XYZ_999';
searchInput.dispatchEvent('input');
assert.strictEqual(docRoot.querySelectorAll('article.kb-card').length, 0);
assert.strictEqual(mockDoc.getElementById('empty-state').hidden, false, 'Empty state must be visible');
mockDoc.getElementById('empty-reset-btn').dispatchEvent('click');
assert.strictEqual(docRoot.querySelectorAll('article.kb-card').length, expectedMain);

// 6) Drawer expand/collapse & Stata/R toggle
const firstToggle = docRoot.querySelector('[data-drawer-toggle]');
assert(firstToggle, 'Drawer toggle missing');
const drawerId = firstToggle.getAttribute('aria-controls');
assert.strictEqual(firstToggle.getAttribute('aria-expanded'), 'false');
assert.strictEqual(mockDoc.getElementById(drawerId).hidden, true);
firstToggle.dispatchEvent('click');
assert.strictEqual(firstToggle.getAttribute('aria-expanded'), 'true');
assert.strictEqual(mockDoc.getElementById(drawerId).hidden, false);

const firstStataBtn = docRoot.querySelector('[data-code-lang="stata"]');
if (firstStataBtn) {
  firstStataBtn.dispatchEvent('click');
  assert(firstStataBtn.classList.contains('is-active'));
}

mockDoc.getElementById('expand-all-btn').dispatchEvent('click');
const allDrawers = docRoot.querySelectorAll('.drawer-body');
assert(allDrawers.every((d) => d.hidden === false), 'Expand all failed');
mockDoc.getElementById('collapse-all-btn').dispatchEvent('click');
assert(allDrawers.every((d) => d.hidden === true), 'Collapse all failed');

console.log(JSON.stringify({
  ok: true,
  initialMain: expectedMain,
  sideCount: sideCards.length,
  populatedFiltered: popCards.length,
}));
"""


def _extract_inline_script(html_text: str) -> str:
    open_match = re.search(r"<script\b[^>]*>", html_text, re.IGNORECASE)
    close_tags = list(re.finditer(r"</script>", html_text, re.IGNORECASE))
    if not open_match or len(close_tags) != 1:
        raise AssertionError(
            f"Expected <script> and exact 1 </script> closing tag, found open={bool(open_match)} / close={len(close_tags)}"
        )
    if close_tags[0].start() <= open_match.end():
        raise AssertionError("</script> appeared before <script>")
    return html_text[open_match.end() : close_tags[0].start()]


def _assert_zero_external_cdn(html_text: str) -> None:
    ext_scripts = re.findall(r"""<script\b[^>]*\bsrc\s*=\s*["']https?://""", html_text, re.IGNORECASE)
    ext_links = re.findall(r"""<link\b[^>]*\bhref\s*=\s*["']https?://""", html_text, re.IGNORECASE)
    if ext_scripts or ext_links:
        raise AssertionError(f"External CDN references forbidden: scripts={ext_scripts}, links={ext_links}")


def _find_browser_exe() -> Path | None:
    for cand in (CHROME_EXE, EDGE_EXE):
        if cand.exists():
            return cand
    return None


def _run_headless_browser_dom_dump(html_path: Path) -> str:
    browser = _find_browser_exe()
    if not browser:
        raise unittest.SkipTest("Neither Chrome nor Edge executable found")
    file_uri = html_path.resolve().as_uri()
    proc = subprocess.run(
        [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--virtual-time-budget=3000",
            "--dump-dom",
            file_uri,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=45,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise AssertionError(f"Headless browser dump-dom failed (rc={proc.returncode}): {proc.stderr[:500]}")
    return proc.stdout


def _run_node_syntax_check(script_body: str) -> None:
    if not NODE_EXE.exists():
        raise unittest.SkipTest(f"Node executable not found at {NODE_EXE}")
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(script_body)
        js_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [str(NODE_EXE), "--check", str(js_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if proc.returncode != 0:
            raise AssertionError(f"node --check failed:\n{proc.stderr}\n{proc.stdout}")
    finally:
        js_path.unlink(missing_ok=True)


def _run_node_interactions(html_path: Path, expected_main: int, expected_side: int) -> dict[str, Any]:
    if not NODE_EXE.exists():
        raise unittest.SkipTest(f"Node executable not found at {NODE_EXE}")
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
        tf.write(NODE_INTERACTION_HARNESS)
        harness_path = Path(tf.name)
    try:
        proc = subprocess.run(
            [str(NODE_EXE), str(harness_path), str(html_path), str(expected_main), str(expected_side)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        if proc.returncode != 0:
            raise AssertionError(f"Node interaction harness failed:\n{proc.stderr}\n{proc.stdout}")
        return json.loads(proc.stdout.strip().splitlines()[-1])
    finally:
        harness_path.unlink(missing_ok=True)


class TestBuildAndWebFixture(unittest.TestCase):
    def test_build_outputs_script_escaping_and_web_interactions(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_build_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = tmp / "data"
            docs_dir = tmp / "docs"
            out_html = tmp / "index.html"

            main_data, _side_data = build_fixture_kb(data_dir)
            # Inject a literal </script> inside an external paper title to verify escaping
            main_data["cards"][0]["exemplars"][0]["title"] = "Testing </script><script>alert(1)</script> escaping"
            save_json(data_dir / "main_track.json", main_data)

            res = build_all(
                data_dir=data_dir,
                docs_dir=docs_dir,
                template_path=TEMPLATE_PATH,
                out_html_path=out_html,
                skip_validate=False,
            )
            self.assertEqual(res["main_cards"], 54)
            self.assertEqual(res["side_cards"], 16)

            # Docs artifacts
            self.assertTrue((docs_dir / "README.md").exists())
            self.assertTrue((docs_dir / "AI_INDEX.md").exists())
            bundle_path = docs_dir / "kb_bundle.json"
            self.assertTrue(bundle_path.exists())
            bundle = load_json(bundle_path)
            self.assertEqual(len(bundle["main"]["cards"]), 54)
            self.assertEqual(len(bundle["side"]["cards"]), 16)
            self.assertIn("outcome_type", bundle["facets"])
            self.assertIn("exposure_form", bundle["facets"])
            self.assertIn("pain_point", bundle["facets"])

            main_mds = list((docs_dir / "main").glob("*.md"))
            side_mds = list((docs_dir / "side").glob("*.md"))
            self.assertEqual(len(main_mds), len(MAIN_CATEGORY_IDS))
            self.assertEqual(len(side_mds), len(SIDE_CATEGORY_IDS))

            # Standalone index.html checks
            html_text = out_html.read_text(encoding="utf-8")
            _assert_zero_external_cdn(html_text)
            self.assertIn("<\\/script>", html_text)
            script_body = _extract_inline_script(html_text)
            _run_node_syntax_check(script_body)

            # Real headless browser DOM verification
            dom_html = _run_headless_browser_dom_dump(out_html)
            self.assertIn('id="no-data-banner" class="notice-banner" hidden', dom_html)
            self.assertRegex(dom_html, r'id="stat-main-count">54<')
            self.assertRegex(dom_html, r'id="stat-side-count">16<')
            r_start = dom_html.find('id="kb-results"')
            r_end = dom_html.find('id="empty-state"')
            self.assertGreater(r_end, r_start)
            results_slice = dom_html[r_start:r_end]
            self.assertEqual(len(re.findall(r'<article class="kb-card', results_slice)), 54)
            self.assertNotIn(">undefined<", results_slice)
            self.assertNotIn(">NaN<", results_slice)

            # Interactive JS verification
            js_res = _run_node_interactions(out_html, 54, 16)
            self.assertTrue(js_res["ok"])

    def test_build_aborts_on_invalid_data_without_skip_validate(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_build_fail_") as tmpdir:
            tmp = Path(tmpdir)
            data_dir = tmp / "data"
            main_data, _ = build_fixture_kb(data_dir)
            main_data["cards"][0]["tag_name"] = "超长标签名一二三四五六七八九十"
            save_json(data_dir / "main_track.json", main_data)

            with self.assertRaises(ValueError):
                build_all(
                    data_dir=data_dir,
                    docs_dir=tmp / "docs",
                    template_path=TEMPLATE_PATH,
                    out_html_path=tmp / "index.html",
                    skip_validate=False,
                )

    def test_render_ai_index_escapes_pipes_in_main_track_cells(self) -> None:
        with tempfile.TemporaryDirectory(prefix="cmkb_aiidx_") as tmpdir:
            main_data, side_data = build_fixture_kb(Path(tmpdir))
            c0 = main_data["cards"][0]
            c0["tag_name"] = "OR|HR|RR"
            c0["name_zh"] = "效应尺度 | 比较"
            c0["name_en"] = "Effect Scale | OR/RR"
            c0["one_line_def"] = "比较 OR|HR|RR 与绝对风险差"
            c0["packages"]["r"] = ["survival|sandwich"]

            md_text = _render_ai_index(main_data, side_data)
            table_lines = [
                ln for ln in md_text.splitlines()
                if ln.startswith("|") and not ln.startswith("|---")
            ]
            # First row is Main Track header (9 columns -> 10 unescaped '|' segments)
            header_parts = re.split(r"(?<!\\)\|", table_lines[0])
            m1_01_row = next(ln for ln in table_lines if "`M1-01`" in ln)
            self.assertIn(r"OR\|HR\|RR", m1_01_row)
            self.assertIn(r"效应尺度 \| 比较", m1_01_row)
            self.assertIn(r"Effect Scale \| OR/RR", m1_01_row)
            self.assertIn(r"survival\|sandwich", m1_01_row)
            self.assertEqual(len(re.split(r"(?<!\\)\|", m1_01_row)), len(header_parts))


class TestBuildAndWebRealArtifacts(unittest.TestCase):
    def test_real_docs_and_index_html_when_built(self) -> None:
        require_real = os.environ.get("CMKB_REQUIRE_REAL_DATA") == "1"
        if not (DATA_DIR.exists() and INDEX_HTML_PATH.exists()):
            if require_real:
                self.fail("CMKB_REQUIRE_REAL_DATA=1 set, but data/ or index.html is missing")
            self.skipTest("Real data/ or index.html not built yet; skipping until Gate 1")

        main_data, side_data = load_kb_tracks(DATA_DIR)
        n_main = len(main_data["cards"])
        n_side = len(side_data["cards"])
        self.assertEqual(n_main, 61)
        self.assertEqual(n_side, 16)

        self.assertTrue((DOCS_DIR / "README.md").exists())
        self.assertTrue((DOCS_DIR / "AI_INDEX.md").exists())
        self.assertTrue((DOCS_DIR / "kb_bundle.json").exists())
        self.assertEqual(len(list((DOCS_DIR / "main").glob("M*.md"))), 9)
        self.assertEqual(len(list((DOCS_DIR / "side").glob("S*.md"))), 4)

        html_text = INDEX_HTML_PATH.read_text(encoding="utf-8")
        _assert_zero_external_cdn(html_text)
        script_body = _extract_inline_script(html_text)
        _run_node_syntax_check(script_body)

        dom_html = _run_headless_browser_dom_dump(INDEX_HTML_PATH)
        self.assertIn("hidden", dom_html[dom_html.find('id="no-data-banner"') : dom_html.find('id="no-data-banner"') + 120])
        self.assertRegex(dom_html, rf'id="stat-main-count">{n_main}<')
        self.assertRegex(dom_html, rf'id="stat-side-count">{n_side}<')
        r_start = dom_html.find('id="kb-results"')
        r_end = dom_html.find('id="empty-state"')
        self.assertGreater(r_end, r_start)
        results_slice = dom_html[r_start:r_end]
        self.assertEqual(len(re.findall(r'<article class="kb-card', results_slice)), n_main)
        self.assertNotIn(">undefined<", results_slice)
        self.assertNotIn(">NaN<", results_slice)

        js_res = _run_node_interactions(INDEX_HTML_PATH, n_main, n_side)
        self.assertTrue(js_res["ok"])


if __name__ == "__main__":
    unittest.main()
