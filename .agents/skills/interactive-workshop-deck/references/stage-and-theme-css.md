# Stage, Theme Zones & Component CSS Reference

Use this CSS foundation inside `<style>` of the standalone HTML presentation. Extend it with widget-specific classes (`wg-*`) as needed.

```css
:root {
  --page:#E9EDF6; --paper:#FBFCFF; --card:#FFFFFF; --ink:#131A2E; --muted:#56617A;
  --line:#DCE2EE; --soft:#EEF2F9; --soft2:#E2E8F3; --dot:rgba(19,26,46,.075); --on-z:#FFFFFF;
  --ok:#15803D; --ok-t:#E4F6EA; --no:#C0262D; --no-t:#FDE8E8; --wn:#B45309; --wn-t:#FDF0DC;
  --shadow:0 1px 2px rgba(19,26,46,.06),0 8px 24px rgba(19,26,46,.08);
  --shadow2:0 2px 6px rgba(19,26,46,.08),0 18px 44px rgba(19,26,46,.14);
  --fh:"Bahnschrift","Plus Jakarta Sans","Segoe UI Variable Display","Segoe UI",system-ui,sans-serif;
  --fb:"Segoe UI Variable Text","Inter","Segoe UI",system-ui,sans-serif;
  --fm:"Cascadia Code","JetBrains Mono","Consolas",monospace;
  --zd:#2457E6; --z:#2457E6; --z2:#38A3FF; --zt:#E9EFFF; --zc:#2457E6; --zc2:#38A3FF;
  color-scheme:light;
}

/* 14 Semantic Color Zones: --zd (deep), --z2 (bright), --z (accent text/border), --zt (tint) */
.z-blue{--zd:#2457E6;--z2:#38A3FF;--z:#2457E6;--zt:#E9EFFF}
.z-purple,.z-violet{--zd:#6D3FE0;--z2:#B07CFF;--z:#6D3FE0;--zt:#F0EAFF}
.z-green{--zd:#15803D;--z2:#4ADE80;--z:#15803D;--zt:#E4F6EA}
.z-emerald{--zd:#047857;--z2:#2DD4A7;--z:#047857;--zt:#E1F5EE}
.z-amber{--zd:#B45309;--z2:#FBBF24;--z:#B45309;--zt:#FDF0DC}
.z-gold{--zd:#A16207;--z2:#FACC15;--z:#A16207;--zt:#FDF4D6}
.z-orange{--zd:#C2410C;--z2:#FB923C;--z:#C2410C;--zt:#FFEEE3}
.z-red{--zd:#C0262D;--z2:#FF6B6B;--z:#C0262D;--zt:#FDE8E8}
.z-rose{--zd:#BE185D;--z2:#FB7185;--z:#BE185D;--zt:#FCE7F0}
.z-fuchsia{--zd:#A21CAF;--z2:#E879F9;--z:#A21CAF;--zt:#FAE8FC}
.z-teal{--zd:#0F766E;--z2:#2DD4BF;--z:#0F766E;--zt:#DDF4F1}
.z-cyan{--zd:#0E7490;--z2:#22D3EE;--z:#0E7490;--zt:#DFF4FA}
.z-indigo{--zd:#4338CA;--z2:#818CF8;--z:#4338CA;--zt:#E9E9FD}
.z-slate{--zd:#475569;--z2:#94A3B8;--z:#475569;--zt:#E9EDF2}

/* Multi-hotspot distinct hues */
.hu0{--h:#2457E6}.hu1{--h:#BE185D}.hu2{--h:#047857}.hu3{--h:#C2410C}
.hu4{--h:#6D3FE0}.hu5{--h:#0E7490}.hu6{--h:#A16207}.hu7{--h:#A21CAF}
.hue{--z:var(--h);--zt:color-mix(in srgb,var(--h) 11%,var(--card))}

html[data-theme="dark"]{
  --page:#070B14; --paper:#0F1524; --card:#161E31; --ink:#E8EDF7; --muted:#A3AEC6;
  --line:#28334C; --soft:#1B2438; --soft2:#232E46; --dot:rgba(232,237,247,.07); --on-z:#0A1020;
  --ok:#5FD48A; --ok-t:#0F2E1C; --no:#FF8080; --no-t:#3A1517; --wn:#F5B451; --wn-t:#33240E;
  --shadow:0 1px 2px rgba(0,0,0,.35),0 10px 26px rgba(0,0,0,.35);
  --shadow2:0 2px 8px rgba(0,0,0,.4),0 20px 50px rgba(0,0,0,.5);
  color-scheme:dark;
}
html[data-theme="dark"] .z-blue{--z:#7EA6FF;--zt:#17264D}
html[data-theme="dark"] .z-purple,html[data-theme="dark"] .z-violet{--z:#B39BFF;--zt:#271C4D}
html[data-theme="dark"] .z-green{--z:#5FD48A;--zt:#0F2E1C}
html[data-theme="dark"] .z-emerald{--z:#4FD1A8;--zt:#0B2B23}
html[data-theme="dark"] .z-amber{--z:#F5B451;--zt:#33240E}
html[data-theme="dark"] .z-gold{--z:#EBC14A;--zt:#2F270C}
html[data-theme="dark"] .z-orange{--z:#FF9A62;--zt:#36200F}
html[data-theme="dark"] .z-red{--z:#FF8080;--zt:#3A1517}
html[data-theme="dark"] .z-rose{--z:#F77FAE;--zt:#3A1426}
html[data-theme="dark"] .z-fuchsia{--z:#E58CF5;--zt:#33143A}
html[data-theme="dark"] .z-teal{--z:#4FD6C5;--zt:#0C2B29}
html[data-theme="dark"] .z-cyan{--z:#4FD3EE;--zt:#0B2732}
html[data-theme="dark"] .z-indigo{--z:#9AA2FF;--zt:#1E1D4A}
html[data-theme="dark"] .z-slate{--z:#A9B6CB;--zt:#1E2635}
html[data-theme="dark"] .hu0{--h:#7EA6FF}html[data-theme="dark"] .hu1{--h:#F77FAE}
html[data-theme="dark"] .hu2{--h:#4FD1A8}html[data-theme="dark"] .hu3{--h:#FF9A62}
html[data-theme="dark"] .hu4{--h:#B39BFF}html[data-theme="dark"] .hu5{--h:#4FD3EE}
html[data-theme="dark"] .hu6{--h:#EBC14A}html[data-theme="dark"] .hu7{--h:#E58CF5}

*{box-sizing:border-box}
html,body{margin:0;height:100%;overflow:hidden}
body{
  color:var(--ink);font-family:var(--fb);
  background:
    radial-gradient(900px 600px at 8% -10%,color-mix(in srgb,var(--zc) 26%,transparent),transparent 70%),
    radial-gradient(900px 700px at 105% 110%,color-mix(in srgb,var(--zc2) 22%,transparent),transparent 70%),
    var(--page);
  transition:background .6s ease;
}
button{font:inherit;color:inherit;cursor:pointer}
:focus-visible{outline:3px solid var(--z);outline-offset:2px;border-radius:8px}

/* Fixed 1440x810 16:9 Stage */
#viewport{position:fixed;left:0;right:0;top:0;bottom:62px;overflow:hidden}
#stage{position:absolute;left:0;top:0;width:1440px;height:810px;transform-origin:0 0}
.slide{
  position:absolute;inset:0;display:none;flex-direction:column;padding:26px 46px 22px;
  overflow:hidden;border-radius:22px;
  background:
    radial-gradient(var(--dot) 1.2px,transparent 1.3px) 0 0/22px 22px,
    radial-gradient(620px 420px at 100% 0%,color-mix(in srgb,var(--z2) 16%,transparent),transparent 72%),
    radial-gradient(560px 420px at 0% 100%,color-mix(in srgb,var(--z) 10%,transparent),transparent 72%),
    var(--paper);
  box-shadow:0 30px 80px rgba(19,26,46,.18);
}
.slide.active{display:flex}
.slide>.wm{position:absolute;right:-40px;bottom:-60px;width:330px;height:330px;color:var(--z);opacity:.055;pointer-events:none}
.runhead{position:absolute;right:46px;top:24px;display:flex;align-items:center;gap:10px;font-family:var(--fh);font-size:13px;color:var(--muted);z-index:2}
.runhead b{color:var(--z);font-weight:600}

/* Slide Header + Body (624px working height) */
.sh{display:flex;align-items:center;gap:18px;margin:0 0 6px;flex:none;min-height:70px;padding-right:250px}
.stile{position:relative;width:60px;height:60px;border-radius:18px;flex:none;display:grid;place-items:center;color:#fff;
  background:linear-gradient(140deg,var(--zd),var(--z2));box-shadow:0 8px 20px color-mix(in srgb,var(--zd) 35%,transparent)}
.stile svg{width:28px;height:28px}
.stile .sn{position:absolute;right:-7px;top:-7px;min-width:24px;height:24px;padding:0 6px;border-radius:12px;background:var(--card);color:var(--zd);font-family:var(--fh);font-weight:700;font-size:13px;display:grid;place-items:center}
.sh h2{font-family:var(--fh);font-weight:650;font-size:34px;line-height:1.1;margin:0;letter-spacing:-.3px}
.sh h2 b{color:var(--z)}
.sh p.sub{margin:5px 0 0;font-size:17px;color:var(--muted);line-height:1.4}
.body{flex:none;margin:auto 0;position:relative;min-height:0;width:100%}

/* Cards, Hotspots, Diagrams, Bottom Bar, Drawers, and Popup Dialog */
.cards{display:grid;gap:16px}
.cards.c2{grid-template-columns:repeat(2,1fr)}.cards.c3{grid-template-columns:repeat(3,1fr)}.cards.c4{grid-template-columns:repeat(4,1fr)}
.card{position:relative;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;box-shadow:var(--shadow);display:flex;flex-direction:column;gap:9px;overflow:hidden;transition:transform .2s,box-shadow .2s,border-color .2s}
button.card:hover{transform:translateY(-4px);box-shadow:var(--shadow2);border-color:color-mix(in srgb,var(--z) 45%,var(--line))}

/* Screenshot Hotspot Tour */
.shotlay{display:grid;grid-template-columns:832px 1fr;gap:24px;height:624px}
.shotbox{position:relative;margin:0;width:832px;height:624px;border-radius:16px;overflow:hidden;background:var(--card);box-shadow:var(--shadow2);border:1px solid var(--line)}
.shotbox img{width:100%;height:100%;display:block;object-fit:fill}
.hs{position:absolute;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;border:2.5px solid #fff;background:var(--z);color:var(--on-z);font-family:var(--fh);font-size:14px;font-weight:700;display:grid;place-items:center;box-shadow:0 3px 10px rgba(0,0,0,.3);z-index:4;padding:0;transition:transform .18s}
.hs:hover,.hs.on{transform:scale(1.2)}
.hl{position:absolute;border:3px solid var(--z);border-radius:8px;opacity:0;transition:opacity .2s,box-shadow .25s;pointer-events:none;z-index:3}
.hl.on{opacity:1;box-shadow:0 0 0 9999px rgba(8,12,24,.5),0 0 0 6px color-mix(in srgb,var(--z) 35%,transparent)}

/* Animated HTML+SVG Wire Diagrams */
.dg{position:relative;width:100%;height:624px}
.node{position:absolute;background:var(--card);border:1px solid var(--line);border-top:4px solid var(--z);border-radius:16px;box-shadow:var(--shadow);padding:10px 13px;text-align:left;display:flex;flex-direction:column;gap:3px}
.dg svg.wires{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.wires path{fill:none;stroke:color-mix(in srgb,var(--ink) 28%,transparent);stroke-width:2.4}
.wires path.z{stroke:var(--z)}
.motion .slide.active .wires path[pathLength]{stroke-dasharray:1;animation:draw 1s ease both .2s}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}

/* Entrance & Reduced Motion */
.motion .slide.active .sh{animation:rise .45s cubic-bezier(.2,.8,.2,1) both}
.motion .slide.active>.body{animation:rise .5s cubic-bezier(.2,.8,.2,1) both .06s}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
html:not(.motion) *{animation:none!important}

/* Bottom Bar + Proportional Section Rail */
#bar{position:fixed;left:0;right:0;bottom:0;height:62px;background:color-mix(in srgb,var(--card) 92%,transparent);backdrop-filter:blur(8px);border-top:1px solid var(--line);display:flex;align-items:center;gap:10px;padding:0 14px;z-index:20}
#rail{flex:1;display:flex;gap:4px;align-items:center;min-width:120px;height:40px;position:relative}
#rail button{all:unset;cursor:pointer;height:40px;display:flex;align-items:center;position:relative;flex-grow:var(--n);flex-basis:0;min-width:8px}
#rail button::before{content:"";display:block;width:100%;height:8px;border-radius:4px;background:var(--z);opacity:.32;transition:opacity .2s,height .2s}
#rail button.cur::before{opacity:1;height:12px}
#rail button.past::before{opacity:.7}
#rail .me{position:absolute;top:50%;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:#fff;border:4px solid var(--zc);box-shadow:0 2px 8px rgba(0,0,0,.3);transition:left .35s cubic-bezier(.2,.8,.2,1);pointer-events:none}
```
