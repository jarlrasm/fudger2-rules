#!/usr/bin/env python3
"""Check that each system's colours are readable.

    tools/css_contrast.py [--app DIR] [--render] [system ...]

A system stylesheet sets the app's colour variables in its
    :root:is(*, [data-theme="light"], [data-theme="dark"]) { ... }
block, and they apply to the whole app while one of its campaigns is open,
not only to the sheet. Every pair of colours that the app or the sheet draws
text with must reach 4.5:1 (WCAG AA): text, muted and faint text, links and
error text on the page background and the block surfaces, button text on
accent, success and danger fills, and dice text on dice buttons. The accent
itself is left out: some systems use a light accent behind dark button text,
and a system that also writes titles in its accent is caught by --render.

A variable the system leaves out comes from the app's tokens.css, which has
one value for the app's light mode and another for its dark mode, so every
pair is checked in both. A system with dark text should set the ones whose
dark-mode value clashes with it (--danger-text, --highlight, --current,
--gm-bg, --roll-*), and the other way round.

Rules further down the stylesheet that set both `color` and a plain
background colour are checked too.

--render also draws each system's sample sheet with the app's
Web/sheet-image.py in headless chromium, in both modes, and measures the text
as drawn, which catches colours that come from anywhere. It takes a few
minutes for all systems.

The app is found at --app, $FUDGER_APP or ~/Development/fudger2. Exits 1 when
anything is below the limit.
"""
import argparse
import concurrent.futures
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'systems')
SELECTOR = ':root:is(*, [data-theme="light"], [data-theme="dark"])'
NAMED = {'white': '#ffffff', 'black': '#000000'}

SURFACES = ['--bg', '--surface', '--surface-alt', '--surface-sunken']
PAIRS = (
    [('--text', bg) for bg in SURFACES + ['--card-bg', '--paper', '--surface-muted', '--accent-soft',
                                          '--gm-bg', '--danger-soft', '--highlight', '--current']]
    + [(fg, bg) for fg in ['--text-muted', '--text-faint', '--link', '--danger-text'] for bg in SURFACES]
    + [(fg, bg) for fg in ['--roll-yellow', '--roll-purple', '--roll-orange', '--roll-black', '--roll-green']
       for bg in SURFACES[1:]]
    + [('--on-accent', '--accent'), ('--on-accent', '--accent-hover'),
       ('--on-accent', '--success'), ('--on-accent', '--danger'), ('--dice-text', '--dice-bg')]
)
LIMIT = 4.5


def parse(block):
    return dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', block))


def rgb(value):
    value = NAMED.get(value.strip(), value.strip()) if value else ''
    found = re.fullmatch(r'#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})', value)
    if not found:
        return None
    digits = found.group(1)
    if len(digits) == 3:
        digits = ''.join(c * 2 for c in digits)
    return tuple(int(digits[i:i + 2], 16) for i in (0, 2, 4))


def luminance(colour):
    def channel(x):
        x /= 255
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = map(channel, colour)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def resolve(variables, value, depth=0):
    """A value with var() references followed, as far as they go."""
    value = (value or '').replace('!important', '').strip()
    found = re.fullmatch(r'var\((--[\w-]+)(?:,\s*(.+))?\)', value)
    if not found or depth > 10:
        return value
    if found.group(1) in variables:
        return resolve(variables, variables[found.group(1)], depth + 1)
    return resolve(variables, found.group(2), depth + 1)


def app_modes(app):
    tokens = open(os.path.join(app, 'Web', 'Content', 'Elements', 'tokens.css'), encoding='utf-8').read()
    split = tokens.index('@media')
    light = parse(tokens[:split])
    return {'light': light, 'dark': {**light, **parse(tokens[split:])}}


def check_palette(css, modes):
    """Pairs of the palette below the limit, as (pair, ratio, modes)."""
    start = css.index(SELECTOR)
    own = parse(css[start:css.index('}', start)])
    found = {}
    for mode, defaults in modes.items():
        variables = {**defaults, **own}
        for fg, bg in PAIRS:
            a, b = rgb(resolve(variables, f'var({fg})')), rgb(resolve(variables, f'var({bg})'))
            if a and b and ratio(a, b) < LIMIT:
                note = ', '.join(v for v in (fg, bg) if v not in own)
                key = f'{fg} on {bg}' + (f' (app default {note})' if note else '')
                found.setdefault(key, [ratio(a, b), []])[1].append(mode)
    return [(key, r, ms) for key, (r, ms) in found.items()]


def check_rules(css, modes):
    """Rules that set both a text colour and a plain background colour below the limit."""
    start = css.index(SELECTOR)
    variables = {**modes['light'], **parse(css[start:css.index('}', start)])}
    body = re.sub(r'/\*.*?\*/', '', css[css.index('}', start) + 1:], flags=re.S)
    found = []
    for selector, declarations in re.findall(r'([^{}]+)\{([^{}]*)\}', body):
        props = {k.strip(): v.strip() for k, v in re.findall(r'(?:^|;)\s*([\w-]+)\s*:\s*([^;]+)', declarations)}
        background = props.get('background-color') or props.get('background')
        if 'color' not in props or not background:
            continue
        a, b = rgb(resolve(variables, props['color'])), rgb(resolve(variables, background))
        if a and b and ratio(a, b) < LIMIT:
            found.append((' '.join(selector.split()), props['color'], background, ratio(a, b)))
    return found


AUDIT = r'''<script>
function rgba(s){const m=s.match(/[\d.]+/g);if(!m)return null;return m.map(Number).concat(m.length<4?[1]:[]).slice(0,4)}
function lum(c){const f=x=>{x/=255;return x<=0.03928?x/12.92:Math.pow((x+0.055)/1.055,2.4)};return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2])}
function blend(t,b){const a=t[3];return [0,1,2].map(i=>t[i]*a+b[i]*(1-a)).concat([1])}
function behind(el){const layers=[];for(let e=el;e;e=e.parentElement){const cs=getComputedStyle(e);
 if(cs.backgroundImage.includes('gradient'))return null;const c=rgba(cs.backgroundColor);if(c&&c[3]>0){layers.push(c);if(c[3]>=1)break}}
 let b=[255,255,255,1];for(let i=layers.length-1;i>=0;i--)b=blend(layers[i],b);return b}
function audit(){const out=[],seen=new Set();
 document.querySelectorAll('body, main *').forEach(el=>{
  const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())||el.tagName==='BODY'||(['INPUT','SELECT','TEXTAREA'].includes(el.tagName)&&!['checkbox','radio','hidden'].includes(el.type));
  if(!own)return;const r=el.getBoundingClientRect();if(el.tagName!=='BODY'&&(r.width<1||r.height<1))return;
  const cs=getComputedStyle(el);if(cs.visibility==='hidden'||parseFloat(cs.opacity)<0.5)return;
  const bg=behind(el);if(!bg)return;const fg=blend(rgba(cs.color),bg);
  const ratio=(Math.max(lum(fg),lum(bg))+0.05)/(Math.min(lum(fg),lum(bg))+0.05);
  const size=parseFloat(cs.fontSize),need=(size>=24||(size>=18.66&&parseInt(cs.fontWeight)>=700))?3:4.5;
  if(ratio>=need)return;const path=[];for(let e=el;e&&e.tagName!=='MAIN'&&path.length<4;e=e.parentElement)
   path.unshift(e.tagName.toLowerCase()+(typeof e.className==='string'&&e.className.trim()?'.'+e.className.trim().split(/\s+/).join('.'):''));
  const key=path.join('>')+cs.color+bg;if(seen.has(key))return;seen.add(key);
  out.push({ratio:+ratio.toFixed(2),color:cs.color,background:'rgb('+bg.slice(0,3).map(Math.round).join(',')+')',
   text:el.tagName==='BODY'?'(page text)':(el.value||el.textContent||'').trim().slice(0,30),where:path.join(' > ')})});
 const p=document.createElement('pre');p.id='contrast';p.textContent=JSON.stringify(out);document.body.appendChild(p)}
setTimeout(audit,2500);
</script>'''


def render(app, rules, folders):
    """Text drawn below the limit on each system's sample sheet, by folder and mode."""
    spec = importlib.util.spec_from_file_location('sheet_image', os.path.join(app, 'Web', 'sheet-image.py'))
    si = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(si)
    catalogue = json.load(open(os.path.join(rules, 'rules.json'), encoding='utf-8'))
    folder = lambda e: os.path.dirname(e['location'][len('/systems/'):])
    entries = [e for e in catalogue['rules'] if folder(e) in folders]
    browser, files = si.chromium(), si.read_files(rules)
    # A snap chromium can neither read nor write the real /tmp, nor hidden folders.
    with tempfile.TemporaryDirectory(prefix='css-contrast-', dir=os.path.expanduser('~')) as root:
        si.compile_elm(os.path.join(root, 'sheet-image.js'))
        os.symlink(rules, os.path.join(root, 'systems'))
        content = os.path.join(si.WEB, 'Content')
        for name in os.listdir(content):
            if not os.path.exists(os.path.join(root, name)):
                os.symlink(os.path.join(content, name), os.path.join(root, name))
        server = si.serve(root)
        base = f'http://127.0.0.1:{server.server_address[1]}/'

        def one(job):
            entry, mode = job
            name = folder(entry)
            sample_path = os.path.join(rules, name, 'sheet-sample.json')
            sample = json.load(open(sample_path, encoding='utf-8')) if os.path.exists(sample_path) else {}
            html = si.page(files, entry['location'], sample, False, si.library(rules, files, entry['location']))
            page = name.replace('/', '_') + '.html'
            open(os.path.join(root, page), 'w', encoding='utf-8').write(html.replace('</body>', AUDIT + '</body>'))
            args = [browser, '--headless=new', '--disable-gpu', '--window-size=1200,3000', '--virtual-time-budget=6000']
            if mode == 'dark':
                args.append('--blink-settings=preferredColorScheme=0')
            for _ in range(2):  # a busy machine sometimes runs out of virtual time
                out = subprocess.run(args + ['--dump-dom', base + page], capture_output=True, text=True, timeout=180).stdout
                found = re.search(r'<pre id="contrast">(.*?)</pre>', out, re.S)
                if found:
                    return name, mode, json.loads(si.unescape(found.group(1)))
            return name, mode, None

        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(one, [(e, m) for e in entries for m in ('light', 'dark')]))
        server.shutdown()
    return results


def main():
    parser = argparse.ArgumentParser(description='Check that each system\'s colours are readable.')
    parser.add_argument('--app', default=os.environ.get('FUDGER_APP', os.path.expanduser('~/Development/fudger2')))
    parser.add_argument('--render', action='store_true', help='also measure the drawn sample sheets')
    parser.add_argument('systems', nargs='*', help='system folders; all when none')
    args = parser.parse_args()

    rules = os.path.realpath(RULES)
    modes = app_modes(args.app)
    sheets = {}
    for path in sorted(glob.glob(os.path.join(rules, '**', '*.css'), recursive=True)):
        name = os.path.relpath(os.path.dirname(path), rules)
        css = open(path, encoding='utf-8').read()
        if SELECTOR in css and (not args.systems or name in args.systems):
            sheets[os.path.relpath(path, rules)] = (name, css)
    missing = set(args.systems) - {name for name, _ in sheets.values()}
    if missing:
        sys.exit('No stylesheet with a palette for: ' + ', '.join(sorted(missing)))

    failed = False
    for path, (name, css) in sheets.items():
        problems = [f'  {key}: {r:.2f} ({"/".join(ms)} mode)' for key, r, ms in check_palette(css, modes)]
        problems += [f'  {selector}: {colour} on {background}: {r:.2f}' for selector, colour, background, r in check_rules(css, modes)]
        if problems:
            failed = True
            print(path)
            print('\n'.join(problems))

    if args.render:
        for name, mode, items in render(args.app, rules, {name for name, _ in sheets.values()}):
            if items is None:
                print(f'{name} ({mode} mode): the sheet did not draw')
                failed = True
            elif items:
                failed = True
                print(f'{name} ({mode} mode, drawn)')
                for i in items:
                    print(f'  {i["ratio"]:.2f} {i["color"]} on {i["background"]} {i["text"]!r} at {i["where"]}')

    if not failed:
        print(f'All {len(sheets)} stylesheets readable' + (' as drawn' if args.render else ''))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
