"""Portfolio panels adapted from github-profile-alive by Yadavbalbir."""
import base64
import textwrap
from pathlib import Path

from . import portfolio_panels as p

ACCENTS = ["#c4f75b", "#3de0ff", "#a68aff", "#ff9467", "#72d9ec"]


def card(project, accent, wide=False):
    w, h = (1200, 194) if wide else (580, 224)
    lines = textwrap.wrap(project["description"], 98 if wide else 53)
    title_size = p.fit(project["name"], 30, w-60, .56)
    body = (f'<circle cx="{w-46}" cy="12" r="105" fill="{accent}" opacity=".10"/>'
            f'<rect y="0" width="200" height="3" fill="{accent}">'
            f'<animate attributeName="x" values="-200;{w}" dur="4s" repeatCount="indefinite"/></rect>'
            f'<text x="30" y="35" {p.MONO} font-size="13" fill="{accent}">{p.esc(project["category"])}</text>'
            f'<text x="30" y="72" class="sg" font-size="{title_size}" fill="#fff">{p.esc(project["name"])}</text>')
    for i, line in enumerate(lines[:3 if not wide else 2]):
        body += f'<text x="30" y="{108+i*25}" class="in" font-size="17" fill="#c9cde6">{p.esc(line)}</text>'
    body += (f'<circle cx="38" cy="{h-28}" r="6" fill="{accent}"/>'
             f'<text x="53" y="{h-22}" class="in" font-size="15" fill="#c9cde6">{p.esc(project["stack"])}</text>'
             f'<text x="{w-27}" y="{h-22}" text-anchor="end" {p.MONO} font-size="14" fill="{accent}">open repo -&gt;</text>')
    return p.panel(w, h, "", body, project["name"]+": "+project["description"], accent)


def tools(groups):
    # Keep embedded icon bytes identical across Windows and Linux checkouts.
    icons = base64.b64encode(Path(__file__).with_name("tech-icons.svg").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).decode()
    body = (f'<text x="1166" y="44" text-anchor="end" class="in" font-size="16" fill="#aab2d3">what I build with</text>'
            f'<image x="135" y="58" width="930" height="78" href="data:image/svg+xml;base64,{icons}"/>')
    for i, (name, detail) in enumerate(groups):
        x, y = 32+(i%4)*292, 150+(i//4)*68
        c = ACCENTS[i%len(ACCENTS)]
        body += (f'<rect x="{x}" y="{y}" width="278" height="57" rx="10" fill="#ffffff" fill-opacity=".045" stroke="#ffffff" stroke-opacity=".10"/>'
                 f'<circle cx="{x+14}" cy="{y+18}" r="4" fill="{c}"/>'
                 f'<text x="{x+26}" y="{y+23}" class="sg" font-size="16" fill="#fff">{p.esc(name)}</text>'
                 f'<text x="{x+12}" y="{y+43}" class="in" font-size="{p.fit(detail, 13, 252)}" fill="#c9cde6">{p.esc(detail)}</text>')
    return p.panel(1200, 300, "~/tools", body, "Technology stack and engineering focus", ACCENTS[0])


def render(profile, assets):
    a = ACCENTS[0]
    hero = {"name": profile["name"], "roles": ["AI Engineering & Research", "Agentic AI · LLMs · ML"],
            "chips": ["@"+profile["username"], "Curious by nature, always building"]}
    about = {"about": profile["about"],
             "headlines": ["I build practical intelligent systems.", "From research to working AI applications.",
                           "Exploring agents, retrieval and machine learning."],
             "roles": ["AI Engineering"], "now": "Exploring multi-agent workflows, context engineering, observability, and evaluation frameworks."}
    about_svg, about_alt = p.about(about, a)
    panels = {"hero.svg": p.hero(hero, a), "about-current.svg": about_svg,
              "header-work.svg": p.header(" ~/featured-work", "AI engineering & research", a),
              "technologies.svg": tools(profile["focus"])}
    for i, project in enumerate(profile["projects"]):
        panels[f"project-{i+1}.svg"] = card(project, ACCENTS[i], wide=i==4)
    for i, link in enumerate(profile["links"]):
        panels[f"link-{i+1}.svg"] = p.link_button(link, a)
    from . import certifications
    panels["certifications.svg"] = p.header("~/certifications", "Selected credentials", a)
    for i, cert in enumerate(profile["certifications"]):
        panels[f"cert-{i+1}.svg"] = certifications.render(cert)
    for name, svg in panels.items():
        (assets/name).write_text(svg, encoding="utf-8")
    return about_alt


def readme(profile, preview=False):
    from html import escape as e
    def img(name, alt, width="100%", url=None, dynamic=False):
        src = "assets/"+name
        if dynamic and not preview:
            from .build import LIVE
            src = LIVE+name
        tag = f'<img src="{src}" width="{width}" alt="{e(alt, quote=True)}">'
        return f'<a href="{e(url, quote=True)}">{tag}</a>' if url else tag
    def center(items):
        return '<p align="center">\n'+"\n".join(items)+"\n</p>"
    out = [center([img("hero.svg", profile["name"]+" · AI Engineering & Research")]),
           center([img("about-current.svg", profile["about"] + " Right now: Exploring multi-agent workflows, context engineering, observability, and evaluation frameworks.")]),
           center([img(f"link-{i+1}.svg", link["label"]+" profile", "24%", link["url"]) for i,link in enumerate(profile["links"])]),
           center([img("header-work.svg", "Featured work")])]
    out.insert(2, center([img("certifications.svg", "Selected certifications")]))
    out.insert(3, center([img(f"cert-{i+1}.svg", cert["name"], "19%", cert["url"]) for i,cert in enumerate(profile["certifications"])]))
    projects = profile["projects"]
    out.append(center([img(f"project-{i+1}.svg", projects[i]["name"]+": "+projects[i]["description"],
                           "49%", projects[i]["repository"]) for i in range(4)]))
    out.append(center([img("project-5.svg", projects[4]["name"]+": "+projects[4]["description"], "100%", projects[4]["repository"])]))
    out.append(center([img("technologies.svg", "Engineering toolkit and technology stack")]))
    out.append(center([img("leetcode.svg", "LeetCode activity", url="https://leetcode.com/u/"+profile["leetcode"]+"/", dynamic=True)]))
    for name, alt in [("calendar.svg", "GitHub contribution calendar"), ("contribution-city.svg", "Isometric contribution city"),
                      ("fish-tank.svg", "Fish tank on empty contribution days"), ("statistics.svg", "GitHub statistics"),
                      ("activity.svg", "Public commit activity")]:
        out.append(center([img(name, alt, dynamic=True)]))
    return "\n\n".join(out)+"\n"
