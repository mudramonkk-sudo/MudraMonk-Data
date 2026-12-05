import json
from playwright.sync_api import sync_playwright
U=["https://mudramonk.com/market-news-18-oct-2026/", "https://mudramonk.com/sip-calculator/", "https://mudramonk.com/what-is-market-capitalization/", "https://mudramonk.com/types-of-orders-market-limit-sl-slm/", "https://mudramonk.com/intraday-delivery-swing-positional-trading/", "https://mudramonk.com/diversification-and-asset-allocation/", "https://mudramonk.com/candlestick-charts-and-patterns/", "https://mudramonk.com/chart-patterns/", "https://mudramonk.com/types-of-trading-strategies/", "https://mudramonk.com/itm-atm-otm-option-premium/", "https://mudramonk.com/option-chain-and-open-interest/", "https://mudramonk.com/option-strategies-straddle-strangle-spreads-iron-condor/", "https://mudramonk.com/rbi-repo-rate-inflation-gdp/"]
out={}
JS="""()=>{const W=document.documentElement.clientWidth,r=[];document.querySelectorAll('body *').forEach(e=>{const b=e.getBoundingClientRect();if(b.right>W+2&&b.width>0){const p=e.parentElement;const pb=p?p.getBoundingClientRect():{right:0};if(pb.right<=W+2)r.push(e.tagName+'.'+String(e.className).slice(0,60)+' w='+Math.round(b.width)+' txt='+(e.textContent||'').slice(0,40))}});return r.slice(0,6)}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for u in U:
        pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        pg.goto(u,timeout=60000,wait_until='domcontentloaded'); pg.wait_for_timeout(3000)
        out[u]=pg.evaluate(JS); pg.close()
json.dump(out,open('audit.json','w'),indent=1)
