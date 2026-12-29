"""Compact, individually linked credential badges from the portfolio."""
import base64
import textwrap
from pathlib import Path
from . import portfolio_panels as p


def render(cert):
    image = base64.b64encode((Path(__file__).with_name("cert-images")/cert["image"]).read_bytes()).decode()
    color = {"Anthropic": "#e7a17f", "Amazon Web Services": "#ffad42", "Google Cloud": "#65b6ff"}[cert["issuer"]]
    body = f'<image x="70" y="12" width="90" height="90" href="data:image/png;base64,{image}"/>'
    for i, line in enumerate(textwrap.wrap(cert["name"], 24)[:2]):
        body += f'<text x="115" y="{125+i*18}" text-anchor="middle" class="sg" font-size="15" fill="#fff">{p.esc(line)}</text>'
    body += f'<text x="115" y="172" text-anchor="middle" class="in" font-size="12" fill="{color}">{p.esc(cert["issuer"])}</text>'
    return p.panel(230, 190, "", body, cert["name"]+" · "+cert["issuer"], color)
