"""The look: mandi colours, flat fills, no gradients."""
from photos import PHOTOS

CREAM, JUTE, TOMATO, LEAF, MARIGOLD, PAPER = "#f5ebdc", "#4a3426", "#d64933", "#3e8e41", "#f28c28", "#fffaf0"


def css(vegetables):
    pictures = "".join(f'.st-key-veg button:nth-of-type({i})::before {{ background-image: url("{PHOTOS[v][0]}"); }}\n'
                       for i, v in enumerate(vegetables, 1))
    return f"""<style>
.block-container {{ padding: .75rem .9rem 2rem; max-width: 1060px; }}
header[data-testid="stHeader"] {{ display: none; }}

.hero {{ position: relative; margin-bottom: 42px; }}
.photo {{ height: clamp(220px, 40vw, 440px); border-radius: 18px; overflow: hidden; background: {JUTE}; }}
.photo img {{ width: 100%; height: 100%; object-fit: cover; object-position: 50% 55%; animation: drift 24s ease-in-out infinite alternate; }}
@keyframes drift {{ to {{ transform: scale(1.12) translateX(-2%); }} }}
.plate {{ position: absolute; left: clamp(10px, 3vw, 28px); bottom: -28px; background: {CREAM}; border: 3px solid {JUTE};
  border-radius: 14px; padding: 6px 20px 8px; line-height: 1.15; box-shadow: 0 6px 0 {JUTE}; }}
.plate h1 {{ font-family: 'Baloo 2', sans-serif; font-size: clamp(2rem, 8vw, 3.6rem); margin: 0; padding: 0; color: {JUTE}; }}
.plate h1 b {{ color: {TOMATO}; font-weight: 800; }}
.plate p {{ margin: 0; font-weight: 600; }}

.ticker {{ display: flex; overflow: hidden; background: {JUTE}; color: {CREAM}; border-radius: 10px; white-space: nowrap; }}
.ticker div {{ display: flex; flex: none; min-width: 100%; justify-content: space-around; padding: 9px 0; animation: run 22s linear infinite; }}
.ticker span {{ padding: 0 18px; font-size: 1.05rem; }}
.ticker .up {{ color: #ff9d8a; font-weight: 700; }} .ticker .down {{ color: #9fdc8f; font-weight: 700; }}
@keyframes run {{ to {{ transform: translateX(-100%); }} }}

/* vegetables as photo tiles */
.st-key-veg [role="radiogroup"] {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; width: 100%; }}
.st-key-veg button {{ flex-direction: column; gap: 6px; height: auto; margin: 0 !important; padding: 12px 4px 8px; width: 100%;
  background: {PAPER}; border: 2px solid #4a342633 !important; border-radius: 16px !important; transition: transform .15s; }}
.st-key-veg button::before {{ content: ""; width: clamp(48px, 9vw, 92px); aspect-ratio: 1; border-radius: 50%; background-size: cover; background-position: center; }}
.st-key-veg button p {{ font-size: clamp(.95rem, 2.6vw, 1.25rem); font-weight: 700; color: {JUTE}; }}
.st-key-veg button:hover {{ transform: translateY(-4px); }}
.st-key-veg button[aria-checked="true"] {{ background: {MARIGOLD} !important; border: 3px solid {JUTE} !important; box-shadow: 0 5px 0 {JUTE}; }}

.st-key-mandi [role="radiogroup"] {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; width: 100%; }}
.st-key-mandi button, .st-key-lang button {{ margin: 0 !important; border-radius: 30px !important; background: {PAPER}; border: 2px solid #4a342633 !important; width: 100%; }}
.st-key-lang [role="radiogroup"] {{ display: grid; grid-template-columns: 96px 96px; gap: 8px; }}
.st-key-mandi button[aria-checked="true"], .st-key-lang button[aria-checked="true"] {{ background: {MARIGOLD} !important; border-color: {JUTE} !important; }}
.st-key-mandi button p, .st-key-lang button p {{ color: {JUTE}; font-weight: 700; }}

.answer {{ border-radius: 18px; overflow: hidden; border: 3px solid {JUTE}; background: {PAPER}; animation: rise .5s ease-out; }}
.answer .tip {{ padding: 20px 18px; color: #fff; font: 700 clamp(1.5rem, 3.4vw, 2rem)/1.35 'Baloo 2', sans-serif; text-align: center; }}
.answer .tip.wait {{ background: {TOMATO}; }} .answer .tip.sell {{ background: {LEAF}; }} .answer .tip.same {{ background: {JUTE}; }}
.rates {{ display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; text-align: center; padding: 14px 8px 6px; }}
.rates b {{ display: block; font: 800 clamp(2rem, 4.6vw, 3rem)/1.15 'Baloo 2', sans-serif; white-space: nowrap; }}
.arrow {{ font-size: 2rem; animation: nudge 1.2s ease-in-out infinite; }}
.up {{ color: {TOMATO}; }} .down {{ color: {LEAF}; }}
.answer .note {{ margin: 0; padding: 6px 16px 14px; font-size: .9rem; text-align: center; }}
@keyframes nudge {{ 50% {{ transform: translateY(-7px); }} }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} }}

.slip {{ background: {PAPER}; border: 3px solid {JUTE}; border-radius: 16px; overflow: hidden; }}
.slip header {{ background: {JUTE}; color: {CREAM}; padding: 8px 14px; font: 700 1.15rem 'Baloo 2', sans-serif; display: flex; justify-content: space-between; gap: 8px; }}
.slip .row {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; padding: 6px 14px; }}
.slip .row b {{ font: 700 1.7rem 'Baloo 2', sans-serif; white-space: nowrap; }}
.slip .diff {{ border-top: 2px dashed #4a342688; margin-top: 4px; padding-top: 10px; font-weight: 700; }}
.slip small {{ display: block; padding: 0 14px 10px; }}

details.mandis {{ border: 3px solid {JUTE}; border-radius: 16px; background: {PAPER}; box-shadow: 0 6px 0 {JUTE}; margin-bottom: 8px; }}
details.mandis summary {{ list-style: none; cursor: pointer; position: relative; overflow: hidden; padding: 12px 52px 12px 16px; border-radius: 12px;
  background: {MARIGOLD}; font: 700 1.2rem/1.35 'Baloo 2', sans-serif; }}
details.mandis summary span {{ display: block; font: 600 .95rem 'Mukta', sans-serif; }}
details.mandis summary::after {{ content: "▾"; position: absolute; right: 16px; top: 50%; translate: 0 -50%; font-size: 1.8rem; }}
details[open].mandis summary::after {{ content: "▴"; }}
details.mandis summary::before {{ content: ""; position: absolute; top: 0; bottom: 0; left: -30%; width: 14%; background: #ffffff59; transform: skewX(-20deg); animation: shine 2.6s ease-in-out infinite; }}
@keyframes shine {{ 55%, 100% {{ left: 130%; }} }}
.mandis .m {{ padding: 8px 16px; }}
.mandis .m div {{ display: flex; justify-content: space-between; gap: 10px; font-weight: 600; }}
.mandis .m i {{ display: block; height: 9px; border-radius: 6px; background: #4a342655; animation: grow .7s ease-out; transform-origin: left; }}
.mandis .m.top i {{ background: {MARIGOLD}; }}
@keyframes grow {{ from {{ transform: scaleX(0); }} }}
.mandis small {{ display: block; padding: 6px 16px 12px; }}

[data-testid="stLinkButton"] a {{ background: {MARIGOLD}; border: 2px solid {JUTE}; border-radius: 30px; color: {JUTE}; font-weight: 700; }}
.credits {{ font-size: .8rem; text-align: center; margin: 0; }} .credits a {{ color: {JUTE}; }}

@media (max-width: 640px) {{
  .st-key-veg [role="radiogroup"] {{ grid-template-columns: repeat(6, 1fr); gap: 8px; }}
  .st-key-veg button {{ grid-column: span 2; }} .st-key-veg button:nth-of-type(4) {{ grid-column: 2 / span 2; }}
  .st-key-mandi [role="radiogroup"] {{ grid-template-columns: repeat(2, 1fr); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .photo img, .ticker div, .arrow, .answer, .mandis .m i {{ animation: none; }}
  .ticker {{ overflow-x: auto; }} .ticker div:last-child, details.mandis summary::before {{ display: none; }}
}}
{pictures}</style>"""
