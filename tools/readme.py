# Writes README.md. SITE is the one place the portfolio's address lives.
from pathlib import Path
SITE = 'https://kav-portfolio-chi.vercel.app'
def pic(name, alt, w):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg"><img src="assets/{name}-light.svg" width="{w}" alt="{alt}"></picture>'
def width(name):
    import re; return re.search(r'width="(\d+)"', (Path(__file__).parent.parent / f'assets/{name}-light.svg').read_text())[1]
def link(url, name, alt): return f'<a href="{url}">{pic(name, alt, width(name))}</a>'
rows = [link(SITE, 'hero', 'Kav. Kavindu Walisinghe, software engineer based in the UK and co-founder of Huber. Drawn beside him, a little traveller with a very big backpack.'),
        pic('heading', 'Selected projects', width('heading')),
        link('https://heyhuber.com', 'huber', 'Huber: a team of AI agents on your Mac'),
        link('https://tipsytrail.co.uk', 'tipsy-trail', 'Tipsy Trail: plan a walking pub crawl anywhere in the UK'),
        link(SITE + '/arcadia/', 'arcadia', 'Arcadia: a media server I built for family film nights')]
links = [link(SITE, 'portfolio', 'Portfolio'), link(SITE + '/#plain', 'cv', 'CV'),
         link('https://linkedin.com/in/kavindu-sw', 'linkedin', 'LinkedIn'), link('mailto:kav.sw19@gmail.com', 'email', 'Email')]
(Path(__file__).parent.parent / 'README.md').write_text('<p align="center">\n' + '<br>\n'.join(rows) + '\n</p>\n\n<p align="center">\n' + '&nbsp;\n'.join(links) + '\n</p>\n')
