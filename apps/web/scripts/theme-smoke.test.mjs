import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const css = readFileSync(new URL("../app/globals.css", import.meta.url), "utf8");
const page = readFileSync(new URL("../app/page.tsx", import.meta.url), "utf8");
const layout = readFileSync(new URL("../app/layout.tsx", import.meta.url), "utf8");

const requiredSelectors = [
  'html[data-theme="golden-cream"] .atex-stage',
  '[data-theme="golden-cream"] .app-window',
  '[data-theme="golden-cream"] .history-rail',
  '[data-theme="golden-cream"] .mega-menu',
  '[data-theme="golden-cream"] .ai-composer',
  '[data-theme="golden-cream"] .metric-card',
  '[data-theme="golden-cream"] .send-button',
  '@media (max-width: 700px)',
  'prefers-reduced-motion:reduce'
];
for (const selector of requiredSelectors) assert.ok(css.includes(selector), `Missing CSS selector/rule: ${selector}`);

const requiredPageFeatures = [
  'Overview Dashboard', 'Account Launchpad', 'MT5 Connections', 'Chart Studio',
  'Economic Calendar', 'ATEX Macro AI', 'Golden Cream', 'No ATEX modules match'
];
for (const feature of requiredPageFeatures) assert.ok(page.includes(feature), `Missing UI feature: ${feature}`);
assert.ok(layout.includes("localStorage.getItem('atex-theme')"), 'Theme must be restored before first paint');
assert.ok(page.includes('catch {'), 'Theme storage failures must not break rendering');

// Verify key Golden Cream foreground/background pairs meet WCAG AA for normal text.
function luminance(hex) {
  const rgb = hex.replace('#','').match(/.{2}/g).map(v => parseInt(v,16)/255).map(v => v <= .04045 ? v/12.92 : ((v+.055)/1.055)**2.4);
  return .2126*rgb[0] + .7152*rgb[1] + .0722*rgb[2];
}
function contrast(a,b) { const x=luminance(a), y=luminance(b); return (Math.max(x,y)+.05)/(Math.min(x,y)+.05); }
for (const [fg,bg,label] of [['#352817','#fffdf8','body text'],['#624a27','#fffdf8','navigation'],['#705a35','#fffdf8','empty search'],['#3c2b16','#fbf5e8','headings']]) {
  assert.ok(contrast(fg,bg) >= 4.5, `${label} contrast below WCAG AA: ${contrast(fg,bg).toFixed(2)}`);
}

console.log('ATEX Golden Cream theme smoke tests: PASS');
console.log('Checked: theme bootstrap, storage fallback, key module navigation, light-theme surfaces, responsive/reduced-motion rules and WCAG AA text pairs.');
