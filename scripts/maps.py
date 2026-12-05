#!/usr/bin/env python3
"""Regenerate the ReadingHisWord.com outline maps (newly drawn, CC0).

Usage:  python3 maps.py            # write every SVG + figs/maps.json
        python3 maps.py tribes ark # only the named maps (slugs without "map-")
        python3 maps.py --png      # also render PNG previews (Playwright) to /tmp/mapshots

Base data (coastlines, seas, lakes, rivers) comes from Natural Earth 10m
(public domain) in /home/claude/ne. Everything else (cities, routes, regions)
is hand-placed from general knowledge and is approximate.
"""
import json, math, os, re, sys, html
from shapely.geometry import shape, box, Polygon, LineString, Point, MultiPolygon, mapping
from shapely.ops import unary_union, linemerge

NE = '/home/claude/ne'
OUT = '/home/claude/rhw/demo/figures'
MANIFEST = '/home/claude/rhw/figs/maps.json'
LESSONS = '/home/claude/lessons'

SEA, LAND, WATER, NAVY, GOLD, RED, PAPER = '#cfe0ea', '#efe6d2', '#6a9bc0', '#1f3a5f', '#b07d1e', '#a33', '#f6f1e7'
GREEN = '#3d7a4a'
FONT = 'Inter, system-ui, sans-serif'
TINTS = ['#e9c99b', '#cfe2bd', '#f1dc8e', '#d8c5e4', '#f0bba9', '#bcdcd2', '#f6e3ae', '#c9d7ef',
         '#e2cbb0', '#d3e7b2', '#f3c6cf', '#c4e0e9', '#e6d3f0']

# ---------------------------------------------------------------- base data
_cache = {}
def _load(name):
    if name not in _cache:
        _cache[name] = json.load(open(f'{NE}/{name}.geojson'))['features']
    return _cache[name]

SKIP_LAKES = {'Lake Razazah', 'Buhayrat ath Tharthar', 'Lake Habbaniyah'}
def lakes_in(bb):
    out = []
    for f in _load('ne_10m_lakes'):
        p = f['properties']
        if p.get('featurecla') == 'Reservoir' or p.get('name') in SKIP_LAKES:
            continue
        g = shape(f['geometry'])
        if g.intersects(bb):
            out.append(g.intersection(bb))
    return unary_union(out) if out else Polygon()

def land_in(bb):
    gs = [shape(f['geometry']) for f in _load('ne_10m_land')]
    gs = [g.intersection(bb) for g in gs if g.intersects(bb)]
    return unary_union(gs)

SKIP_RIVERS = {'Suez Canal', 'Ismailiya Canal', 'Gharraf Canal', 'Hindiyah Channel', 'Shatt al Hillah', 'Atshan'}
def rivers_in(bb, maxrank=10):
    out = []
    for f in _load('ne_10m_rivers_lake_centerlines'):
        p = f['properties']
        if (p.get('scalerank') or 99) > maxrank or p.get('name') in SKIP_RIVERS:
            continue
        g = shape(f['geometry'])
        if g.intersects(bb):
            out.append(g.intersection(bb))
    return out

def jordan_line():
    gs = [shape(f['geometry']) for f in _load('ne_10m_rivers_lake_centerlines') if f['properties'].get('name') == 'Jordan']
    m = linemerge(unary_union(gs))
    return max(m.geoms, key=lambda x: x.length) if m.geom_type != 'LineString' else m

_west = None
def WEST():
    """Everything west of the Jordan / Dead Sea / Arabah line."""
    global _west
    if _west is None:
        c = list(jordan_line().coords)
        if c[0][1] < c[-1][1]:
            c = c[::-1]
        pts = [(c[0][0], 40)] + c + [(35.42, 31.0), (35.25, 30.6), (35.0, 29.55), (34.95, 20), (20, 20), (20, 40)]
        _west = Polygon(pts).buffer(0)
    return _west

# hand-drawn wadis/rivers NE lacks (approximate)
HAND_RIVERS = {
    'Jabbok':   [(35.55, 32.10), (35.62, 32.17), (35.72, 32.20), (35.84, 32.22), (35.97, 32.18), (36.08, 32.08), (36.05, 31.98), (35.95, 31.94)],
    'Yarmuk':   [(35.57, 32.64), (35.66, 32.68), (35.78, 32.71), (35.90, 32.70), (36.00, 32.67), (36.10, 32.72)],
    'Arnon':    [(35.57, 31.46), (35.66, 31.47), (35.76, 31.44), (35.88, 31.40), (36.02, 31.35), (36.15, 31.32)],
    'Zered':    [(35.47, 31.04), (35.58, 31.00), (35.70, 30.98), (35.84, 30.94), (35.98, 30.90)],
    'Kishon':   [(35.06, 32.82), (35.12, 32.74), (35.20, 32.66), (35.30, 32.58)],
    'Orontes':  [(36.35, 34.25), (36.55, 34.55), (36.70, 34.75), (36.75, 35.13), (36.45, 35.55), (36.35, 35.95), (36.16, 36.20), (35.95, 36.05)],
    'BrookEgypt': [(33.80, 31.13), (33.82, 30.85), (33.95, 30.55), (34.15, 30.25), (34.30, 30.05)],
}

# ---------------------------------------------------------------- map class
def chaikin(pts, n=2):
    pts = list(pts)
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        pts = out
    return pts

def esc(s):
    return html.escape(s, quote=True)

class Map:
    def __init__(self, slug, W, S, E, N, title, subtitle='', width=800, title_corner='tl',
                 maxrank=10, hand_rivers=(), title_xy=None, scale_left=False, footnote='Locations and boundaries approximate; ? = uncertain site.'):
        self.slug, self.W, self.S, self.E, self.N = slug, W, S, E, N
        self.width = width
        self.cos = math.cos(math.radians((S + N) / 2))
        self.k = width / ((E - W) * self.cos)
        self.h = (N - S) * self.k
        self.title, self.subtitle, self.corner = title, subtitle, title_corner
        self.footnote = footnote
        self.title_xy = title_xy
        self.scale_left = scale_left
        self.bb = box(W - .5, S - .5, E + .5, N + .5)
        self.tol = 0.5 / self.k  # half a pixel in degrees
        self.layers = {'base': [], 'regions': [], 'rlabels': [], 'routes': [], 'pts': [], 'labels': [], 'top': []}
        self.land = land_in(self.bb).simplify(self.tol)
        self.lakes = lakes_in(self.bb).simplify(self.tol)
        self.landonly = self.land.difference(self.lakes)
        self.taken = Polygon()
        self.markers = set()
        self._base(maxrank, hand_rivers)

    # projection
    def p(self, lon, lat):
        return ((lon - self.W) * self.k * self.cos, (self.N - lat) * self.k)

    def _path(self, geom):
        d = []
        def ring(cs):
            pts = [self.p(x, y) for x, y in cs]
            return 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
        def line(cs):
            pts = [self.p(x, y) for x, y in cs]
            return 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        def walk(g):
            if g.is_empty:
                return
            t = g.geom_type
            if t == 'Polygon':
                d.append(ring(g.exterior.coords))
                for i in g.interiors:
                    d.append(ring(i.coords))
            elif t == 'LineString':
                d.append(line(g.coords))
            elif hasattr(g, 'geoms'):
                for x in g.geoms:
                    walk(x)
        walk(geom)
        return ''.join(d)

    def _base(self, maxrank, hand_rivers):
        L = self.layers['base']
        L.append(f'<rect width="{self.width}" height="{self.h:.0f}" fill="{SEA}"/>')
        L.append(f'<path d="{self._path(self.land)}" fill="{LAND}" stroke="{WATER}" stroke-width="0.8" fill-rule="evenodd"/>')
        if not self.lakes.is_empty:
            L.append(f'<path d="{self._path(self.lakes)}" fill="{SEA}" stroke="{WATER}" stroke-width="0.8"/>')
        rs = rivers_in(self.bb, maxrank)
        if rs:
            g = unary_union(rs).difference(self.lakes.buffer(0.002)).simplify(self.tol)
            L.append(f'<path d="{self._path(g)}" fill="none" stroke="{WATER}" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/>')
        for name in hand_rivers:
            g = LineString(HAND_RIVERS[name]).intersection(self.bb)
            L.append(f'<path d="{self._path(g)}" fill="none" stroke="{WATER}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"/>')

    # regions -----------------------------------------------------------
    def region(self, pts, fill, label=None, at=None, side=None, size=16, spacing=2, rotate=0,
               stroke=True, priority=True, opacity=0.9, color=NAVY, italic=False, clip_land=True, smooth=2):
        g = Polygon(chaikin(pts, smooth)).buffer(0) if not isinstance(pts, (Polygon, MultiPolygon)) else pts
        if side == 'W':
            g = g.intersection(WEST())
        elif side == 'E':
            g = g.difference(WEST())
        if clip_land:
            g = g.intersection(self.landonly)
        if priority:
            g = g.difference(self.taken)
            self.taken = unary_union([self.taken, g])
        g = g.simplify(self.tol)
        sk = f' stroke="{NAVY}" stroke-width="0.8" stroke-opacity="0.55"' if stroke else ''
        self.layers['regions'].append(f'<path d="{self._path(g)}" fill="{fill}" fill-opacity="{opacity}"{sk} fill-rule="evenodd"/>')
        if label:
            if at is None:
                c = g.representative_point()
                at = (c.x, c.y)
            self.rlabel(label, *at, size=size, spacing=spacing, rotate=rotate, color=color, italic=italic)
        return g

    def rlabel(self, text, lon, lat, size=16, spacing=2, rotate=0, color=NAVY, italic=False, weight=700, anchor='middle'):
        x, y = self.p(lon, lat)
        lines = text.split('\n')
        tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ''
        st = ' font-style="italic"' if italic else ''
        out = []
        for i, ln in enumerate(lines):
            dy = (i - (len(lines) - 1) / 2) * size * 1.1 + size * 0.35
            out.append(f'<text x="{x:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" fill="{color}"{st} class="h">{esc(ln)}</text>')
        self.layers['rlabels'].append(f'<g{tr}>' + ''.join(out) + '</g>')

    def water_label(self, text, lon, lat, size=15, rotate=0, spacing=1):
        self.rlabel(text, lon, lat, size=size, spacing=spacing, rotate=rotate, color='#3b6a8f', italic=True, weight=500)

    # points ------------------------------------------------------------
    OFF = {'r': (7, 5, 'start'), 'l': (-7, 5, 'end'), 't': (0, -8, 'middle'), 'b': (0, 18, 'middle'),
           'tr': (5, -6, 'start'), 'tl': (-5, -6, 'end'), 'br': (5, 16, 'start'), 'bl': (-5, 16, 'end')}

    def city(self, name, lon, lat, pos='r', size=14, kind='dot', bold=False, color=NAVY, note=None, dx=0, dy=0):
        x, y = self.p(lon, lat)
        if kind == 'dot':
            self.layers['pts'].append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{NAVY}" stroke="{PAPER}" stroke-width="1.2"/>')
        elif kind == 'big':
            self.layers['pts'].append(f'<rect x="{x-4.5:.1f}" y="{y-4.5:.1f}" width="9" height="9" fill="{NAVY}" stroke="{PAPER}" stroke-width="1.2"/>')
        elif kind == 'mtn':
            self.layers['pts'].append(f'<path d="M{x-7:.1f},{y+5:.1f}L{x:.1f},{y-7:.1f}L{x+7:.1f},{y+5:.1f}Z" fill="#8a6d3b" stroke="{PAPER}" stroke-width="1"/>')
        elif kind == 'battle':
            s = 6
            self.layers['pts'].append(f'<path d="M{x-s:.1f},{y-s:.1f}L{x+s:.1f},{y+s:.1f}M{x+s:.1f},{y-s:.1f}L{x-s:.1f},{y+s:.1f}" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>')
        if name:
            ox, oy, anc = self.OFF[pos] if isinstance(pos, str) else pos
            ox += dx; oy += dy
            w = ' font-weight="700"' if bold else ' font-weight="500"'
            t = f'<text x="{x+ox:.1f}" y="{y+oy:.1f}" text-anchor="{anc}" font-size="{size}"{w} fill="{color}" class="h">{esc(name)}</text>'
            if note:
                t += f'<text x="{x+ox:.1f}" y="{y+oy+size*0.95:.1f}" text-anchor="{anc}" font-size="{size-2}" font-style="italic" fill="{color}" class="h">{esc(note)}</text>'
            self.layers['labels'].append(t)

    def text(self, s, lon, lat, size=13, anchor='start', color=NAVY, italic=True, weight=500, rotate=0, layer='labels'):
        x, y = self.p(lon, lat)
        st = ' font-style="italic"' if italic else ''
        tr = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ''
        out = ''
        for i, ln in enumerate(s.split('\n')):
            out += f'<text x="{x:.1f}" y="{y + i*size*1.15:.1f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}"{st}{tr} class="h">{esc(ln)}</text>'
        self.layers[layer].append(out)

    # routes ------------------------------------------------------------
    def _marker(self, color):
        mid = 'a' + color.strip('#')
        self.markers.add((mid, color))
        return mid

    def route(self, pts, color=RED, width=3, arrow=True, dash=None, smooth=True, trim=7, trim_start=5, num=None, num_t=0.5, label=None, label_at=None, label_rot=0):
        xy = [self.p(*q) for q in pts]
        # trim ends so arrowheads don't hide the city dots
        def cut(a, b, d):
            L = math.hypot(b[0]-a[0], b[1]-a[1]) or 1
            return (b[0] - (b[0]-a[0]) * d / L, b[1] - (b[1]-a[1]) * d / L)
        if trim and len(xy) > 1:
            xy[-1] = cut(xy[-2], xy[-1], trim)
        if trim_start and len(xy) > 1:
            xy[0] = cut(xy[1], xy[0], trim_start)
        if smooth and len(xy) > 2:
            d = f'M{xy[0][0]:.1f},{xy[0][1]:.1f}'
            for i in range(len(xy) - 1):
                p0 = xy[i-1] if i > 0 else xy[i]
                p1, p2 = xy[i], xy[i+1]
                p3 = xy[i+2] if i + 2 < len(xy) else p2
                c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
                c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
                d += f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
        else:
            d = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in xy)
        da = f' stroke-dasharray="{dash}"' if dash else ''
        me = f' marker-end="url(#{self._marker(color)})"' if arrow else ''
        self.layers['routes'].append(f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="{width+3}" stroke-linecap="round" stroke-linejoin="round" opacity="0.7"/>')
        self.layers['routes'].append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{da}{me}/>')
        if num is not None:
            ls = LineString(xy)
            q = ls.interpolate(num_t, normalized=True)
            self.badge(str(num), q.x, q.y, color)
        if label:
            x, y = self.p(*label_at)
            tr = f' transform="rotate({label_rot} {x:.1f} {y:.1f})"' if label_rot else ''
            self.layers['labels'].append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-size="13" font-weight="600" font-style="italic" fill="{color}" class="h"{tr}>{esc(label)}</text>')

    def badge(self, s, x, y, color=RED, r=10, pix=True):
        if not pix:
            x, y = self.p(x, y)
        self.layers['top'].append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}" stroke="{PAPER}" stroke-width="1.5"/>'
                                  f'<text x="{x:.1f}" y="{y+4.6:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{esc(s)}</text>')

    # legend box (pixel coords) ----------------------------------------
    def legend(self, rows, x, y, size=13, w=None):
        """rows: list of (kind, color, text); kind in line|dash|swatch|badge|none"""
        lh = size + 7
        if w is None:
            w = 30 + max(len(t) for _, _, t in rows) * size * 0.54
        h = len(rows) * lh + 10
        out = [f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="4" fill="{PAPER}" fill-opacity="0.94" stroke="{NAVY}" stroke-width="0.8"/>']
        for i, (kind, col, t) in enumerate(rows):
            cy = y + 6 + lh * i + lh / 2
            if kind in ('line', 'dash'):
                da = ' stroke-dasharray="6 4"' if kind == 'dash' else ''
                out.append(f'<path d="M{x+8},{cy}h20" stroke="{col}" stroke-width="3"{da}/>')
            elif kind == 'swatch':
                out.append(f'<rect x="{x+9}" y="{cy-6}" width="18" height="12" fill="{col}" stroke="{NAVY}" stroke-width="0.6"/>')
            elif kind == 'badge':
                n, c = col
                out.append(f'<circle cx="{x+18}" cy="{cy}" r="8.5" fill="{c}"/><text x="{x+18}" y="{cy+4.3}" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">{esc(n)}</text>')
            tx = x + 34 if kind != 'none' else x + 10
            out.append(f'<text x="{tx}" y="{cy+4.5}" font-size="{size}" fill="{NAVY}">{esc(t)}</text>')
        self.layers['top'].append(''.join(out))
        return h

    # furniture ----------------------------------------------------------
    def _furniture(self):
        out = []
        W, H = self.width, self.h
        # title box
        tsize, ssize = 21, 13.5
        tl = self.title.split('\n')
        sl = self.subtitle.split('\n') if self.subtitle else []
        tw = max([len(t) * tsize * 0.56 for t in tl] + [len(s) * ssize * 0.5 for s in sl]) + 24
        th = 14 + len(tl) * tsize * 1.15 + len(sl) * ssize * 1.3 + 7
        bx = 10 if self.corner == 'tl' else W - tw - 10
        by = 10
        if self.title_xy:
            bx, by = self.title_xy
        out.append(f'<rect x="{bx:.0f}" y="{by}" width="{tw:.0f}" height="{th:.0f}" rx="5" fill="{PAPER}" fill-opacity="0.95" stroke="{NAVY}" stroke-width="1.2"/>')
        yy = by + 10 + tsize
        for t in tl:
            out.append(f'<text x="{bx+12:.0f}" y="{yy:.0f}" font-size="{tsize}" font-weight="700" fill="{NAVY}">{esc(t)}</text>')
            yy += tsize * 1.15
        yy += 1
        for s in sl:
            out.append(f'<text x="{bx+12:.0f}" y="{yy:.0f}" font-size="{ssize}" fill="{NAVY}">{esc(s)}</text>')
            yy += ssize * 1.3
        # north arrow + scale bar (bottom corner opposite to title side? keep bottom-right)
        km_per_px = 111.32 / self.k
        target = 150 * km_per_px
        nice = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000]
        mi = min(nice, key=lambda n: abs(n * 1.609 - target))
        km = min(nice, key=lambda n: abs(n - target))
        pmi = mi * 1.609344 / km_per_px
        pkm = km / km_per_px
        L = max(pmi, pkm)
        sx = W - L - 22 if not self.scale_left else 22
        sy = H - 30
        out.append(f'<rect x="{sx-10:.0f}" y="{sy-34:.0f}" width="{L+22:.0f}" height="50" rx="4" fill="{PAPER}" fill-opacity="0.9"/>')
        out.append(f'<path d="M{sx:.1f},{sy:.1f}h{pmi:.1f}M{sx:.1f},{sy-5:.1f}v5M{sx+pmi:.1f},{sy-5:.1f}v5" stroke="{NAVY}" stroke-width="2" fill="none"/>')
        out.append(f'<text x="{sx:.1f}" y="{sy-9:.1f}" font-size="12" fill="{NAVY}">0</text><text x="{sx+pmi:.1f}" y="{sy-9:.1f}" font-size="12" text-anchor="end" fill="{NAVY}">{mi} mi</text>')
        out.append(f'<path d="M{sx:.1f},{sy+3:.1f}h{pkm:.1f}M{sx:.1f},{sy+3:.1f}v5M{sx+pkm:.1f},{sy+3:.1f}v5" stroke="{NAVY}" stroke-width="2" fill="none"/>')
        out.append(f'<text x="{sx+pkm:.1f}" y="{sy+15:.1f}" font-size="12" text-anchor="end" fill="{NAVY}">{km} km</text>')
        nx, ny = W - 28, (th + 30 if self.corner == 'tr' else 22)
        out.append(f'<g transform="translate({nx},{ny})"><circle r="15" fill="{PAPER}" fill-opacity="0.9" stroke="{NAVY}" stroke-width="0.8"/>'
                   f'<path d="M0,-11L5.5,6L0,2.5L-5.5,6Z" fill="{NAVY}"/><text y="-0.5" x="0" dy="0" font-size="0">N</text></g>'
                   f'<text x="{nx}" y="{ny+29}" text-anchor="middle" font-size="12" font-weight="700" fill="{NAVY}" class="h">N</text>')
        return out

    def svg(self):
        W, H = self.width, self.h
        foot = 40
        defs = ''.join(f'<marker id="{mid}" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0L10,5L0,10L2.5,5Z" fill="{c}"/></marker>' for mid, c in sorted(self.markers))
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H+foot:.0f}" width="{W}" height="{H+foot:.0f}" font-family="{FONT}" role="img" aria-label="{esc(self.title.replace(chr(10), " "))}">',
                 f'<title>{esc(self.title.replace(chr(10), " "))}</title>',
                 f'<style>.h{{paint-order:stroke;stroke:{PAPER};stroke-width:3.5px;stroke-linejoin:round}}</style>',
                 f'<defs>{defs}<clipPath id="c"><rect width="{W}" height="{H:.0f}"/></clipPath></defs>',
                 '<g clip-path="url(#c)">']
        for k in ['base', 'regions', 'rlabels', 'routes', 'pts', 'labels', 'top']:
            parts += self.layers[k]
        parts += self._furniture()
        parts.append('</g>')
        parts.append(f'<rect y="{H:.0f}" width="{W}" height="{foot}" fill="{PAPER}"/><path d="M0,{H:.1f}h{W}" stroke="{NAVY}" stroke-width="1"/>')
        parts.append(f'<text x="10" y="{H+16:.0f}" font-size="12" font-style="italic" fill="{NAVY}">{esc(self.footnote)}</text>')
        parts.append(f'<text x="10" y="{H+32:.0f}" font-size="11.5" fill="{NAVY}">Map: ReadingHisWord.com · public domain (CC0) · base data: Natural Earth</text>')
        parts.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H+foot-1:.0f}" fill="none" stroke="{NAVY}" stroke-width="1"/>')
        parts.append('</svg>')
        return '\n'.join(parts)

    def save(self):
        os.makedirs(OUT, exist_ok=True)
        path = f'{OUT}/map-{self.slug}.svg'
        s = self.svg()
        open(path, 'w').write(s)
        print(f'{path}  {len(s)//1024} KB  {self.width}x{self.h:.0f}')
        return path


# ======================================================================
# Gazetteer (lon, lat) -- approximate, from general knowledge
G = {
    'Dan': (35.652, 33.249), 'Abel-beth-maacah': (35.58, 33.258), 'Hazor': (35.568, 33.017), 'Kedesh': (35.53, 33.11),
    'Tyre': (35.196, 33.271), 'Sidon': (35.37, 33.56), 'Acco': (35.07, 32.92), 'Megiddo': (35.184, 32.585),
    'Jezreel': (35.33, 32.557), 'Beth-shan': (35.50, 32.50), 'Samaria': (35.19, 32.276), 'Shechem': (35.28, 32.213),
    'Tirzah': (35.37, 32.29), 'Shiloh': (35.29, 32.055), 'Bethel': (35.23, 31.93), 'Gibeon': (35.18, 31.85),
    'Jerusalem': (35.23, 31.778), 'Bethlehem': (35.20, 31.70), 'Hebron': (35.10, 31.53), 'Beersheba': (34.84, 31.245),
    'Arad': (35.13, 31.28), 'Jericho': (35.444, 31.871), 'Gilgal': (35.48, 31.85), 'Gaza': (34.46, 31.50),
    'Ashkelon': (34.55, 31.66), 'Ashdod': (34.70, 31.75), 'Ekron': (34.85, 31.78), 'Gath': (34.85, 31.70),
    'Timnah': (34.91, 31.78), 'Beth-shemesh': (34.975, 31.75), 'Kiriath-jearim': (35.10, 31.81), 'Aphek': (34.93, 32.105),
    'Ebenezer': (34.97, 32.09), 'Joppa': (34.75, 32.05), 'Dor': (34.92, 32.62), 'Mahanaim': (35.67, 32.19),
    'Succoth': (35.62, 32.20), 'Zarethan': (35.58, 32.27), 'Adam': (35.55, 32.11), 'Ramoth-gilead': (35.98, 32.50),
    'Rabbah': (35.93, 31.95), 'Dibon': (35.77, 31.50), 'Kir-hareseth': (35.70, 31.18), 'Bozrah': (35.61, 30.73),
    'Sela': (35.44, 30.33), 'Damascus': (36.29, 33.51), 'Hamath': (36.75, 35.13), 'Lebo-hamath': (36.37, 34.32),
    'Kadesh-barnea': (34.42, 30.63), 'Gerar': (34.58, 31.38), 'Ezion-geber': (34.98, 29.53), 'Tiphsah': (38.25, 35.95),
    'Carchemish': (38.01, 36.83), 'Haran': (39.03, 36.86), 'Ur': (46.10, 30.96), 'Babylon': (44.42, 32.54),
    'Nineveh': (43.15, 36.36), 'Riblah': (36.55, 34.45), 'Carmel': (35.05, 32.73), 'Horeb': (33.975, 28.54),
    'Memphis': (31.25, 29.85), 'Gibeah': (35.23, 31.82), 'Bahurim': (35.26, 31.79), 'Taanach': (35.22, 32.52),
    'Socoh': (35.03, 32.34), 'Shaalbim': (34.98, 31.87), 'Mizpah': (35.21, 31.88), 'Hamath-zobah': (36.75, 35.13),
    'Nazareth': (35.30, 32.70), 'Cana': (35.30, 32.79), 'Capernaum': (35.575, 32.88), 'Tiberias': (35.53, 32.79),
    'Sychar': (35.29, 32.21), 'Aenon': (35.55, 32.37), 'Salim': (35.52, 32.33), 'BethanyJordan': (35.55, 31.84),
    'Caesarea': (34.89, 32.50), 'Caesarea Philippi': (35.69, 33.25), 'Scythopolis': (35.50, 32.50), 'Hippos': (35.66, 32.78),
    'Gadara': (35.68, 32.65), 'Pella': (35.61, 32.45), 'Gerasa': (35.89, 32.28), 'Philadelphia': (35.93, 31.95),
    'Machaerus': (35.63, 31.56), 'Pelusium': (32.55, 31.04), 'Tanis': (31.88, 30.98), 'Kadesh-on-Orontes': (36.52, 34.56),
    'Antioch': (36.16, 36.20), 'Tarsus': (34.90, 36.92), 'Ephesus': (27.34, 37.94), 'Corinth': (22.88, 37.91),
    'Athens': (23.73, 37.98), 'Thessalonica': (22.94, 40.64), 'Philippi': (24.29, 41.01), 'Rome': (12.48, 41.90),
    'Caesarea Mazaca': (35.48, 38.72), 'Ancyra': (32.86, 39.93), 'Pessinus': (31.58, 39.33), 'Sinope': (35.15, 42.03),
    'Amisus': (36.33, 41.29), 'Nicomedia': (29.92, 40.77), 'Nicaea': (29.72, 40.43), 'Smyrna': (27.14, 38.42),
    'Pergamum': (27.18, 39.12), 'Sardis': (28.04, 38.49), 'Laodicea': (29.11, 37.83), 'Tavium': (34.37, 39.86),
    'Pisidian Antioch': (31.19, 38.31), 'Iconium': (32.49, 37.87), 'Byzantium': (28.98, 41.01), 'Troas': (26.16, 39.75),
    'Amaseia': (35.83, 40.65), 'Trapezus': (39.72, 41.0), 'Melitene': (38.33, 38.35), 'Lystra': (32.36, 37.58),
    'Mamre': (35.11, 31.56), 'Ai': (35.26, 31.92), 'Penuel': (35.71, 32.19), 'Lo-debar': (35.62, 32.47),
}
def g(n):
    return G[n]


# ======================================================================
# A. Twelve tribes
def m_tribes():
    m = Map('twelve-tribes', 33.45, 30.55, 36.6, 33.45, 'The Twelve Tribes of Israel',
            'Approximate tribal territories\n(Joshua 13–19)', hand_rivers=['Jabbok', 'Yarmuk', 'Arnon', 'Zered'],
            title_xy=(10, 150),
            footnote='Territories approximate. Dan is shown in both its first allotment and its later home in the north.')
    T = TINTS
    R = m.region
    R([(35.56, 33.36), (35.8, 33.36), (35.85, 33.2), (35.7, 33.12), (35.58, 33.15)], T[4])  # Dan (north)
    R([(33.9, 31.15), (34.3, 31.2), (34.5, 31.4), (34.68, 31.62), (34.8, 31.76), (34.72, 31.88), (34.6, 31.95), (34.2, 31.6)], '#dcd6c8')  # Philistines
    R([(34.55, 32.15), (34.85, 32.14), (34.97, 32.07), (35.05, 31.97), (35.08, 31.85), (35.0, 31.74), (34.8, 31.72), (34.6, 31.95)], T[4])  # Dan (south)
    R([(34.58, 31.36), (34.8, 31.42), (35.0, 31.36), (35.1, 31.22), (34.98, 31.07), (34.75, 31.04), (34.58, 31.17)], T[2])  # Simeon
    R([(34.5, 33.7), (35.5, 33.7), (35.42, 33.25), (35.3, 33.0), (35.22, 32.87), (35.12, 32.76), (35.0, 32.7), (34.5, 32.7)], T[1], side='W', smooth=1)  # Asher
    R([(35.42, 33.7), (36.2, 33.7), (36.2, 32.7), (35.5, 32.7), (35.42, 32.79), (35.3, 33.0), (35.42, 33.25)], T[6], side='W', smooth=1)  # Naphtali
    R([(35.08, 32.74), (35.2, 32.9), (35.35, 32.92), (35.47, 32.78), (35.4, 32.68), (35.28, 32.65), (35.15, 32.66)], T[3], side='W')  # Zebulun
    R([(35.15, 32.66), (35.28, 32.62), (35.45, 32.75), (36.2, 32.75), (36.2, 32.45), (35.42, 32.46), (35.3, 32.5), (35.2, 32.58)], T[10], side='W', smooth=1)  # Issachar
    R([(35.0, 32.0), (35.1, 31.97), (35.25, 31.96), (35.4, 31.93), (36.2, 31.92), (36.2, 31.76), (35.4, 31.75), (35.25, 31.76), (35.12, 31.77), (35.05, 31.82)], T[8], side='W', smooth=1)  # Benjamin
    R([(34.5, 32.2), (35.0, 32.21), (35.2, 32.17), (35.4, 32.13), (36.2, 32.12), (36.2, 31.85), (34.5, 31.85)], T[7], side='W', smooth=1)  # Ephraim
    R([(34.5, 32.8), (35.1, 32.8), (35.2, 32.6), (35.3, 32.5), (35.42, 32.46), (36.2, 32.45), (36.2, 32.0), (34.5, 32.0)], T[0], side='W', smooth=1)  # Manasseh W
    R([(33.8, 32.0), (36.2, 32.0), (36.2, 30.9), (35.3, 30.7), (35.0, 30.6), (34.6, 30.6), (34.35, 30.8), (34.1, 31.0), (33.8, 31.1)], T[5], side='W')  # Judah
    R([(35.0, 31.78), (35.85, 31.8), (35.95, 31.7), (35.93, 31.55), (35.8, 31.44), (35.0, 31.44)], T[9], side='E')  # Reuben
    R([(35.0, 32.45), (35.75, 32.4), (35.95, 32.32), (36.03, 32.15), (35.98, 31.95), (35.88, 31.8), (35.0, 31.75)], T[11], side='E')  # Gad
    R([(35.0, 33.3), (35.95, 33.3), (36.3, 33.05), (36.4, 32.7), (36.2, 32.45), (35.95, 32.32), (35.0, 32.45)], T[0], side='E')  # Manasseh E
    L = m.rlabel
    L('ASHER', 35.22, 33.06, size=15, rotate=-62)
    L('NAPHTALI', 35.47, 33.0, size=15, rotate=-75)
    L('ZEBULUN', 35.27, 32.77, size=11.5, spacing=1)
    L('ISSACHAR', 35.4, 32.6, size=12, spacing=1)
    L('MANASSEH', 35.12, 32.4, size=16)
    L('EPHRAIM', 35.08, 32.1, size=14)
    L('BENJAMIN', 35.3, 31.86, size=11.5, spacing=1)
    L('DAN', 34.82, 31.92, size=14)
    L('DAN', 35.9, 33.36, size=14, anchor='start')
    L('JUDAH', 35.05, 31.62, size=18)
    L('SIMEON', 34.84, 31.3, size=13)
    L('PHILISTINES', 34.33, 31.32, size=12, spacing=1, rotate=-52)
    L('REUBEN', 35.8, 31.62, size=14)
    L('GAD', 35.8, 32.05, size=16)
    L('MANASSEH', 36.0, 32.85, size=16)
    for t, lon, lat in [('AMMON', 36.32, 31.95), ('MOAB', 35.95, 31.15), ('EDOM', 35.7, 30.75)]:
        m.rlabel(t, lon, lat, size=13, spacing=2, color='#6b5a3c', weight=600)
    m.water_label('Mediterranean\nSea', 34.0, 32.4, size=17)
    m.water_label('Dead\nSea', 35.3, 31.42, size=12)
    m.text('Jordan', 35.53, 32.3, size=12, rotate=-80, color='#3b6a8f')
    C = m.city
    C(None, *g('Dan'))
    C('Tyre', *g('Tyre'), pos='l')
    C('Hazor', *g('Hazor'), pos='r', size=13)
    C('Megiddo', *g('Megiddo'), pos='l', size=13)
    C('Shechem', *g('Shechem'), pos='r', size=13)
    C('Shiloh', *g('Shiloh'), pos='r', size=13)
    C('Jerusalem', *g('Jerusalem'), pos='bl', size=13, kind='big')
    C('Hebron', *g('Hebron'), pos='r', size=13)
    C('Beersheba', *g('Beersheba'), pos='b', size=13)
    C('Joppa', *g('Joppa'), pos='l', size=13)
    C('Gaza', *g('Gaza'), pos='l', size=13)
    C('Rabbah', *g('Rabbah'), pos='r', size=13)
    C('Ramoth-gilead', *g('Ramoth-gilead'), pos='r', size=13)
    C('Damascus', *g('Damascus'), pos='l', size=13)
    return m


# C. Israel, Judah and neighbors c. 850 BC
def m_kingdoms():
    m = Map('israel-judah-850bc', 33.6, 29.9, 37.6, 33.95, 'Israel, Judah and\ntheir neighbors',
            'About 850 BC (approximate)', hand_rivers=['Jabbok', 'Yarmuk', 'Arnon', 'Zered'],
            footnote='Kingdom boundaries approximate and shifting; Edom was under Judah in Jehoshaphat’s day (1 Kings 22:47).')
    T = TINTS
    R = m.region
    R([(34.0, 31.15), (34.35, 31.2), (34.6, 31.4), (34.85, 31.6), (34.93, 31.72), (34.9, 31.85), (34.8, 31.98), (34.62, 32.02), (34.2, 31.6)], T[4], 'PHILISTIA', at=(34.42, 31.38), size=12, rotate=-50, spacing=1)
    R([(34.6, 32.9), (35.12, 32.93), (35.3, 33.15), (35.48, 33.45), (35.7, 33.75), (35.9, 34.1), (34.6, 34.1)], T[2], smooth=1)
    R([(34.0, 31.1), (34.4, 30.85), (34.7, 30.55), (35.15, 30.45), (35.35, 30.75), (35.5, 31.2), (35.58, 31.6), (35.62, 31.86), (35.4, 31.9), (35.2, 31.93), (35.0, 31.98), (34.8, 31.98), (34.0, 31.98)], T[5], 'JUDAH', at=(34.98, 31.45), size=19, side='W')
    R([(34.4, 32.0), (34.6, 33.0), (35.3, 33.2), (35.55, 33.5), (35.75, 33.35), (35.85, 32.95), (36.1, 32.75), (36.2, 32.4), (36.0, 32.15), (35.8, 32.0), (35.7, 31.85), (35.62, 31.8), (34.4, 31.85)], T[7], 'ISRAEL', at=(35.17, 32.42), size=19)
    R([(35.75, 31.88), (35.82, 32.05), (36.05, 32.22), (36.3, 32.35), (36.6, 32.2), (36.62, 31.78), (36.25, 31.65), (35.95, 31.75)], T[0], 'AMMON', at=(36.3, 32.05), size=15)
    R([(35.3, 31.9), (36.0, 31.75), (36.25, 31.65), (36.32, 31.3), (36.15, 30.95), (35.3, 30.95)], T[3], 'MOAB', at=(35.98, 31.3), size=16, side='E')
    R([(35.2, 30.98), (36.15, 30.98), (36.12, 30.4), (35.78, 29.85), (35.0, 29.75), (34.95, 30.2), (35.3, 30.6)], T[9], 'EDOM', at=(35.7, 30.45), size=16)
    R([(35.55, 33.5), (35.7, 33.75), (35.9, 34.1), (37.7, 34.1), (37.7, 32.75), (36.6, 32.6), (36.1, 32.75), (35.85, 32.95), (35.75, 33.35)], T[1], 'ARAM\n(DAMASCUS)', at=(36.8, 33.25), size=17, smooth=1)
    m.rlabel('PHOENICIA', 34.98, 33.55, size=13, rotate=-60, spacing=1)
    m.rlabel('ARABIAN DESERT', 36.9, 30.6, size=13, color='#6b5a3c', weight=600)
    m.rlabel('SINAI', 33.9, 30.35, size=13, color='#6b5a3c', weight=600)
    m.water_label('Mediterranean\nSea', 34.1, 32.7, size=18)
    m.water_label('Dead\nSea', 35.25, 31.2, size=11)
    C = m.city
    C('Sidon', *g('Sidon'), pos='r'); C('Tyre', *g('Tyre'), pos='r'); C('Acco', *g('Acco'), pos='l')
    C('Damascus', *g('Damascus'), pos='r', kind='big', bold=True)
    C('Dan', *g('Dan'), pos='r', size=13)
    C('Samaria', *g('Samaria'), pos='l', kind='big', bold=True)
    C('Jezreel', *g('Jezreel'), pos='r', size=13)
    C('Ramoth-gilead', *g('Ramoth-gilead'), pos='r', size=13)
    C('Jerusalem', *g('Jerusalem'), pos='r', kind='big', bold=True)
    C('Hebron', *g('Hebron'), pos='l', size=13)
    C('Beersheba', *g('Beersheba'), pos='l', size=13)
    C('Gaza', *g('Gaza'), pos='l', size=13)
    C('Ashdod', *g('Ashdod'), pos='l', size=13)
    C('Gath', *g('Gath'), pos='r', size=13)
    C('Rabbah', *g('Rabbah'), pos='b', kind='big', size=13)
    C('Dibon', *g('Dibon'), pos='r', size=13)
    C('Kir-hareseth', *g('Kir-hareseth'), pos='r', size=13)
    C('Bozrah', *g('Bozrah'), pos='r', size=13)
    C('Ezion-geber?', *g('Ezion-geber'), pos='l', size=13)
    C('Bethel', *g('Bethel'), pos='tl', size=12)
    return m


# D. Palestine in the time of Jesus
def m_jesus():
    m = Map('palestine-time-of-jesus', 34.3, 31.35, 36.4, 33.35, 'Palestine in the\ntime of Jesus',
            'Regions and places in John', hand_rivers=['Jabbok', 'Yarmuk', 'Arnon'], title_corner='tl',
            footnote='Boundaries approximate; ? = uncertain site. Decapolis = league of ten Greek cities.')
    T = TINTS
    R = m.region
    R([(34.95, 33.15), (35.7, 33.15), (35.7, 32.55), (35.5, 32.55), (35.3, 32.53), (35.1, 32.6), (35.0, 32.72)], T[1], 'GALILEE', at=(35.25, 32.97), size=17, side='W', smooth=1)
    R([(34.85, 32.65), (35.1, 32.6), (35.3, 32.53), (35.7, 32.53), (35.7, 32.05), (35.3, 32.06), (35.0, 32.1), (34.85, 32.25)], T[2], 'SAMARIA', at=(35.2, 32.4), size=16, side='W', smooth=1)
    R([(35.4, 32.45), (35.68, 32.42), (35.8, 32.15), (35.82, 31.9), (35.75, 31.45), (35.4, 31.45)], T[3], 'PEREA', at=(35.72, 32.0), size=14, side='E', spacing=1)
    R([(34.3, 32.3), (34.85, 32.25), (35.0, 32.1), (35.3, 32.06), (35.7, 32.05), (35.7, 31.2), (34.2, 31.2)], T[5], 'JUDEA', at=(35.05, 31.58), size=17, side='W', smooth=1)
    m.rlabel('DECAPOLIS', 36.0, 32.6, size=15, italic=True, color='#7a4e7a', spacing=2)
    m.rlabel('IDUMEA', 34.85, 31.4, size=12, color='#6b5a3c', weight=600)
    m.water_label('Mediterranean\nSea', 34.55, 32.75, size=17)
    m.water_label('Sea of\nGalilee', 35.92, 32.93, size=11)
    m.text('Jordan R.', 35.58, 32.08, size=12, rotate=-82, color='#3b6a8f')
    m.water_label('Dead\nSea', 35.32, 31.48, size=12)
    C = m.city
    C('Cana?', *g('Cana'), pos='l', bold=True)
    C('Nazareth', *g('Nazareth'), pos='l')
    C('Capernaum', *g('Capernaum'), pos='tl', bold=True)
    C('Tiberias', *g('Tiberias'), pos='l', size=13)
    C('Caesarea Philippi', *g('Caesarea Philippi'), pos='r', size=13)
    C('Caesarea', *g('Caesarea'), pos='l', size=13)
    C('Sychar', *g('Sychar'), pos='r', bold=True, note='(near Shechem)')
    C('Samaria (Sebaste)', *g('Samaria'), pos='l', size=13)
    C('Aenon?', *g('Aenon'), pos='r', bold=True)
    C('Salim?', *g('Salim'), pos='l', size=13)
    C('Bethany beyond', *g('BethanyJordan'), pos='r', bold=True, note='the Jordan?')
    C('Jerusalem', *g('Jerusalem'), pos='l', kind='big', bold=True)
    C('Bethlehem', *g('Bethlehem'), pos='l', size=13)
    C('Jericho', *g('Jericho'), pos='bl', size=13)
    C('Joppa', *g('Joppa'), pos='l', size=13)
    for n, pos in [('Scythopolis', 'l'), ('Hippos', 'r'), ('Gadara', 'r'), ('Pella', 'r'), ('Gerasa', 'r'), ('Philadelphia', 'r')]:
        C(n, *g(n), pos=pos, size=13, color='#7a4e7a')
    C('Damascus ↗', 36.25, 33.32, pos='l', size=12, kind=None)
    return m


# B. 1 Peter 1:1 provinces
def m_peter():
    m = Map('1-peter-provinces', 25.6, 36.2, 42.0, 43.3, 'Provinces of 1 Peter 1:1',
            'Roman Asia Minor, 1st century AD', maxrank=7, title_corner='tl',
            footnote='Province boundaries approximate (they changed over the 1st century).')
    T = TINTS
    m.region([(25.5, 41.0), (27.5, 40.6), (28.5, 40.35), (29.6, 40.1), (30.6, 39.7), (31.2, 39.1), (31.3, 38.4), (30.6, 37.4), (29.8, 36.6), (28.5, 36.2), (25.5, 36.2)], T[0], 'ASIA', at=(28.3, 38.15), size=20, spacing=4)
    m.region([(28.6, 41.4), (31.8, 41.8), (32.6, 42.0), (33.4, 41.5), (33.0, 40.8), (32.2, 40.55), (31.2, 40.2), (30.6, 39.7), (29.6, 40.1), (28.5, 40.35), (28.3, 41.0)], T[2], 'BITHYNIA', at=(32.3, 41.25), size=16, spacing=3)
    m.region([(33.4, 41.5), (33.6, 42.3), (42.5, 42.3), (42.5, 40.5), (39.5, 40.3), (37.5, 40.25), (36.3, 40.2), (35.2, 40.6), (34.0, 40.8), (33.0, 40.8)], T[6], 'PONTUS', at=(38.0, 40.6), size=17, spacing=4)
    m.region([(30.6, 39.7), (31.2, 40.2), (32.2, 40.55), (33.0, 40.8), (34.0, 40.8), (35.2, 40.6), (34.9, 39.6), (34.2, 38.8), (33.6, 37.9), (33.4, 37.2), (32.0, 37.1), (30.6, 37.4), (31.3, 38.4), (31.2, 39.1)], T[1], 'GALATIA', at=(32.6, 39.45), size=18, spacing=4)
    m.region([(35.2, 40.6), (36.3, 40.2), (37.5, 40.25), (39.5, 40.3), (39.0, 38.3), (37.8, 37.6), (36.0, 37.4), (34.6, 37.5), (33.6, 37.9), (34.2, 38.8), (34.9, 39.6)], T[3], 'CAPPADOCIA', at=(36.7, 38.85), size=17, spacing=3)
    m.water_label('BLACK SEA', 35.5, 42.75, size=18, spacing=4)
    m.water_label('Mediterranean Sea', 32.2, 36.4, size=15)
    m.water_label('Aegean\nSea', 26.45, 37.25, size=13)
    m.rlabel('CILICIA', 34.3, 37.05, size=12, color='#6b5a3c', weight=600, spacing=2)
    C = m.city
    for n, pos in [('Ephesus', 'l'), ('Smyrna', 'l'), ('Pergamum', 'r'), ('Sardis', 'r'), ('Laodicea', 'b'), ('Troas', 'r'),
                   ('Nicomedia', 'tr'), ('Nicaea', 'b'), ('Ancyra', 'r'), ('Pessinus', 'b'), ('Tavium', 'b'), ('Pisidian Antioch', 'b'),
                   ('Iconium', 'b'), ('Sinope', 'b'), ('Amisus', 'b'), ('Amaseia', 'b'), ('Trapezus', 'b'), ('Caesarea Mazaca', 'b'),
                   ('Melitene', 'b'), ('Tarsus', 'r'), ('Byzantium', 'tl')]:
        C(n, *g(n), pos=pos, size=13)
    return m


# E. Josiah and Neco
def m_neco():
    m = Map('josiah-neco-609bc', 30.4, 29.4, 40.6, 37.6, 'Josiah and Pharaoh Neco',
            '609 BC · 2 Kings 23:29–30; 2 Chronicles 35:20–24', maxrank=6, hand_rivers=['Orontes'], title_corner='tl',
            footnote='Route approximate. Neco marched north to help Assyria against Babylon at Carchemish and Haran.')
    m.route([g('Memphis'), g('Tanis'), g('Pelusium'), (33.6, 31.15), g('Gaza'), (34.75, 31.95), (34.95, 32.4), g('Megiddo')], RED, arrow=False)
    m.route([g('Megiddo'), (35.45, 32.9), (35.85, 33.45), (36.25, 33.95), g('Riblah'), g('Kadesh-on-Orontes'), (36.75, 34.9), g('Hamath'), (37.2, 35.7), (37.6, 36.3), g('Carchemish')], RED)
    m.route([g('Jerusalem'), (35.2, 32.2), (35.2, 32.5)], GOLD, width=2.5, trim=10)
    m.city('Megiddo', *g('Megiddo'), pos='l', kind='battle', bold=True, note='Josiah killed')
    C = m.city
    C('Memphis', *g('Memphis'), pos='r', kind='big')
    C('Jerusalem', *g('Jerusalem'), pos='r', kind='big', bold=True)
    C('Gaza', *g('Gaza'), pos='l')
    C('Riblah', *g('Riblah'), pos='r')
    C('Hamath', *g('Hamath'), pos='r')
    C('Damascus', *g('Damascus'), pos='r')
    C('Carchemish', *g('Carchemish'), pos='tl', kind='big', bold=True)
    C('Haran', *g('Haran'), pos='r', kind='big', bold=True)
    C('Tyre', *g('Tyre'), pos='l', size=13)
    m.rlabel('EGYPT', 31.6, 30.35, size=17, spacing=4)
    m.rlabel('JUDAH', 35.85, 31.45, size=13, spacing=2)
    m.rlabel('ASSYRIA (remnant)\nand Babylon beyond →', 39.3, 35.7, size=13, spacing=0.5, weight=600, color='#6b5a3c')
    m.water_label('Mediterranean Sea', 32.6, 33.3, size=18)
    m.text('Euphrates', 39.2, 36.35, size=12, rotate=58, color='#3b6a8f')
    m.text('Nile', 31.05, 29.75, size=12, rotate=-70, color='#3b6a8f')
    m.legend([('line', RED, 'Pharaoh Neco’s march north'), ('line', GOLD, 'Josiah goes out to meet him')], 330, int(m.h) - 70)
    return m


# F. Elijah's flight
def m_elijah():
    m = Map('elijah-flight', 31.6, 27.75, 36.4, 33.0, 'Elijah flees to Horeb', '1 Kings 19:1–8', maxrank=6,
            hand_rivers=[], title_corner='tl',
            footnote='Route approximate. Horeb is usually identified with Mount Sinai; its location is uncertain.')
    m.route([g('Jezreel'), (35.15, 32.1), (35.1, 31.6), g('Beersheba')], RED)
    m.route([g('Beersheba'), (34.6, 30.6), (34.2, 29.6), (34.0, 28.9), g('Horeb')], RED, dash='8 6')
    C = m.city
    C('Jezreel', *g('Jezreel'), pos='r', bold=True)
    C('Mount Carmel', *g('Carmel'), pos='l', kind='mtn', size=13)
    C('Samaria', *g('Samaria'), pos='l', size=13)
    C('Jerusalem', *g('Jerusalem'), pos='r', kind='big')
    C('Beersheba', *g('Beersheba'), pos='l', bold=True)
    C('Mount Horeb (Sinai)?', *g('Horeb'), pos='r', kind='mtn', bold=True)
    m.text('a day’s journey into the wilderness (v. 4)', 34.55, 30.85, size=12.5, anchor='end')
    m.text('40 days and 40 nights (v. 8)', 34.25, 29.5, size=12.5, anchor='start', color=RED)
    m.rlabel('ISRAEL', 35.55, 32.75, size=14, spacing=2)
    m.rlabel('JUDAH', 35.6, 31.6, size=14, spacing=2)
    m.rlabel('EGYPT', 32.3, 29.2, size=16, spacing=4)
    m.rlabel('SINAI', 33.6, 29.85, size=14, spacing=3, color='#6b5a3c')
    m.water_label('Mediterranean Sea', 33.1, 32.25, size=17)
    m.water_label('Red Sea', 33.15, 28.3, size=14, rotate=-55)
    m.water_label('Gulf of\nAqaba', 34.95, 28.75, size=11, rotate=0)
    m.water_label('Dead Sea', 35.9, 31.4, size=11)
    return m


# G. Hagar
def m_hagar():
    m = Map('hagar-shur', 32.6, 30.25, 35.75, 31.85, 'Hagar flees toward Shur', 'Genesis 16', hand_rivers=['BrookEgypt'],
            title_corner='tr', footnote='Route and sites approximate; ? = uncertain. Abram was living by the oaks of Mamre at Hebron (13:18).')
    m.route([g('Mamre'), (34.95, 31.38), g('Beersheba'), (34.55, 31.0), (34.47, 30.82)], RED)
    m.route([(34.47, 30.82), (34.0, 30.78), (33.5, 30.75), (33.0, 30.7)], RED, dash='7 6')
    C = m.city
    C('Mamre / Hebron', *g('Hebron'), pos='r', bold=True, size=14)
    C('Beersheba', *g('Beersheba'), pos='r', bold=True)
    C('Beer-lahai-roi?', 34.47, 30.82, pos='r', bold=True)
    C('Kadesh', *g('Kadesh-barnea'), pos='br', size=13)
    C('Gerar', *g('Gerar'), pos='l', size=13)
    C('Gaza', *g('Gaza'), pos='l', size=13)
    C('Arad', *g('Arad'), pos='r', size=13)
    m.text('“the way to Shur” (v. 7)', 33.75, 30.65, size=13, anchor='middle', color=RED)
    m.rlabel('WILDERNESS\nOF SHUR', 33.05, 30.48, size=14, spacing=2, color='#6b5a3c')
    m.rlabel('NEGEB', 35.1, 30.95, size=15, spacing=4, color='#6b5a3c')
    m.rlabel('toward EGYPT ←', 32.95, 30.92, size=12, spacing=1, color='#6b5a3c', weight=600)
    m.water_label('Mediterranean Sea', 33.6, 31.45, size=17)
    m.water_label('Dead\nSea', 35.55, 31.25, size=12)
    m.text('Brook of Egypt', 33.9, 31.0, size=11.5, rotate=-80, color='#3b6a8f')
    return m


# H. Ark among the Philistines
def m_ark():
    m = Map('ark-philistines', 34.0, 31.5, 35.65, 32.3, 'The ark among the Philistines', '1 Samuel 4–7', title_corner='tr',
            footnote='Route approximate; Ebenezer’s exact site is uncertain (near Aphek, 4:1).')
    seq = [('Shiloh', g('Shiloh')), ('Ebenezer', g('Ebenezer')), ('Ashdod', g('Ashdod')), ('Gath', g('Gath')),
           ('Ekron', g('Ekron')), ('Beth-shemesh', g('Beth-shemesh')), ('Kiriath-jearim', g('Kiriath-jearim'))]
    bends = {1: [(35.12, 32.12)], 2: [(34.8, 31.95)], 3: [(34.73, 31.68)], 4: [(34.9, 31.74)], 5: [(34.92, 31.79)], 6: [(35.04, 31.79)]}
    for i in range(1, len(seq)):
        pts = [seq[i-1][1]] + bends.get(i, []) + [seq[i][1]]
        m.route(pts, RED, num=i, num_t=0.5, trim=8, width=2.6)
    C = m.city
    C('Shiloh', *g('Shiloh'), pos='r', bold=True)
    C('Aphek', *g('Aphek'), pos='tl', size=13)
    C('Ebenezer?', *g('Ebenezer'), pos='r', bold=True, dy=2)
    C('Ashdod', *g('Ashdod'), pos='l', bold=True)
    C('Gath', *g('Gath'), pos='bl', bold=True)
    C('Ekron', *g('Ekron'), pos='t', bold=True, dy=-2)
    C('Beth-shemesh', *g('Beth-shemesh'), pos='br', bold=True)
    C('Kiriath-jearim', *g('Kiriath-jearim'), pos='tr', bold=True, dx=-2, dy=-8)
    C('Jerusalem', *g('Jerusalem'), pos='br', kind='big', size=13)
    C('Ashkelon', *g('Ashkelon'), pos='r', size=13)
    C('Joppa', *g('Joppa'), pos='r', size=13)
    m.rlabel('PHILISTIA', 34.62, 31.62, size=15, spacing=3)
    m.rlabel('ISRAEL', 35.35, 32.0, size=15, spacing=3)
    m.water_label('Mediterranean\nSea', 34.25, 31.62, size=16)
    m.text('Jordan', 35.56, 31.98, size=12, rotate=-85, color='#3b6a8f')
    m.water_label('Dead\nSea', 35.52, 31.68, size=12)
    m.legend([('badge', ('1', RED), 'Shiloh to the battle at Ebenezer (4:3–4)'),
              ('badge', ('2', RED), 'Captured; taken to Ashdod (5:1)'),
              ('badge', ('3', RED), 'Sent on to Gath (5:8)'),
              ('badge', ('4', RED), 'Sent on to Ekron (5:10)'),
              ('badge', ('5', RED), 'Returned by cart to Beth-shemesh (6:12)'),
              ('badge', ('6', RED), 'Taken up to Kiriath-jearim (6:21–7:1)')], 12, 12, size=12.5)
    return m


# I. Solomon's kingdom
def m_solomon():
    m = Map('solomon-kingdom', 32.4, 29.3, 40.2, 36.6, 'The extent of Solomon’s kingdom',
            '1 Kings 4:21–24; 8:65', maxrank=6, hand_rivers=['Orontes', 'BrookEgypt', 'Jabbok', 'Yarmuk', 'Arnon'], title_corner='tl',
            footnote='Extent approximate: Israel and Judah plus subject and tributary lands. ? = uncertain site.')
    core = [(34.2, 31.3), (34.6, 32.0), (34.9, 32.95), (35.3, 33.25), (35.65, 33.35), (36.1, 32.8), (36.2, 32.3), (36.0, 31.75), (35.6, 31.45), (35.5, 31.1), (35.1, 30.9), (34.6, 30.9), (34.3, 31.1)]
    m.region(core, '#e9c99b', opacity=0.9)
    m.region([(33.7, 31.15), (34.2, 31.3), (34.6, 32.0), (34.9, 32.95), (35.3, 33.25), (35.9, 34.0), (36.2, 34.6), (36.9, 35.2), (37.9, 36.05), (38.6, 35.85), (37.6, 34.5), (37.0, 33.0), (36.6, 31.5), (36.2, 30.2), (35.0, 29.4), (34.4, 30.0)],
             '#f1dc8e', opacity=0.6, smooth=1)
    m.rlabel('ISRAEL\n& JUDAH', 34.95, 31.22, size=12, spacing=1)
    m.rlabel('SUBJECT\nLANDS', 36.95, 33.8, size=14, color='#6b5a3c', spacing=2)
    m.rlabel('PHOENICIA\n(allied)', 35.2, 33.85, size=11, spacing=0.5, color='#6b5a3c', weight=600, rotate=-62)
    m.rlabel('EGYPT', 32.9, 30.0, size=15, spacing=4, color='#6b5a3c')
    m.rlabel('ARABIAN DESERT', 38.4, 31.4, size=14, spacing=2, color='#6b5a3c')
    m.water_label('Mediterranean Sea', 33.6, 33.2, size=18)
    m.text('Euphrates', 38.9, 36.25, size=12, rotate=25, color='#3b6a8f')
    C = m.city
    C('Lebo-hamath?', *g('Lebo-hamath'), pos='l', bold=True)
    C('Hamath', *g('Hamath'), pos='l', size=13)
    C('Tiphsah?', *g('Tiphsah'), pos='b', bold=True)
    C('Damascus', *g('Damascus'), pos='r', size=13)
    C('Tyre', *g('Tyre'), pos='l', size=13)
    C('Jerusalem', *g('Jerusalem'), pos='l', kind='big', bold=True, dy=3)
    C('Gaza', *g('Gaza'), pos='l', bold=True)
    C('Brook of Egypt', 33.80, 31.13, pos='bl', size=13, bold=True)
    C('Kadesh-barnea', *g('Kadesh-barnea'), pos='l', size=13)
    C('Ezion-geber', *g('Ezion-geber'), pos='l', size=13)
    m.text('“from Tiphsah to Gaza” (4:24)', 38.2, 34.4, size=12.5, anchor='middle', rotate=0)
    m.text('“from Lebo-hamath to the', 32.6, 34.95, size=12.5, anchor='start')
    m.text('Brook of Egypt” (8:65)', 32.6, 34.75, size=12.5, anchor='start')
    return m


# J. Bronze casting
def m_bronze():
    m = Map('bronze-casting', 34.95, 31.6, 35.95, 32.45, 'Bronze for the temple', '2 Chronicles 4:17; 1 Kings 7:46',
            hand_rivers=['Jabbok'], title_corner='tl',
            footnote='Sites approximate; ? = uncertain. Haul route is a guess (about 45–50 mi / 75 km and a steep climb).')
    m.region([(35.53, 32.12), (35.68, 32.22), (35.66, 32.32), (35.55, 32.33), (35.5, 32.2)], '#e9a46a', clip_land=True, opacity=0.6, priority=False)
    m.route([(35.6, 32.22), g('Adam'), (35.5, 31.98), g('Jericho'), (35.35, 31.8), g('Jerusalem')], GOLD, dash='8 6', width=3)
    C = m.city
    C('Succoth', *g('Succoth'), pos='r', bold=True)
    C('Zarethan?', 35.59, 32.27, pos='r', bold=True)
    C('Adam', *g('Adam'), pos='l', size=13)
    C('Jericho', *g('Jericho'), pos='r', size=13)
    C('Jerusalem', *g('Jerusalem'), pos='l', kind='big', bold=True)
    C('Shechem', *g('Shechem'), pos='l', size=13)
    C('Bethel', *g('Bethel'), pos='l', size=13)
    C('Penuel', *g('Penuel'), pos='r', size=13)
    m.text('cast in clay ground', 35.48, 32.245, size=13, anchor='end', color='#8a4a12', italic=True, weight=700)
    m.text('in the plain of the Jordan', 35.48, 32.225, size=13, anchor='end', color='#8a4a12', italic=True, weight=700)
    m.text('Jordan', 35.585, 31.93, size=12, rotate=-80, color='#3b6a8f')
    m.text('Jabbok', 35.8, 32.25, size=12, color='#3b6a8f')
    m.water_label('Dead Sea', 35.6, 31.68, size=13)
    m.rlabel('GILEAD', 35.83, 32.06, size=14, spacing=3, color='#6b5a3c')
    m.rlabel('HILL COUNTRY\nOF EPHRAIM', 35.15, 32.12, size=13, spacing=1, color='#6b5a3c')
    m.rlabel('JUDAH', 35.1, 31.68, size=14, spacing=3, color='#6b5a3c')
    return m


# K. Paul, Romans 15
def m_paul():
    m = Map('paul-romans-15', -9.8, 28.8, 37.6, 46.6, 'Paul’s mission, Romans 15', '“From Jerusalem … to Illyricum” (v. 19)',
            maxrank=5, title_corner='tl', scale_left=True,
            footnote='Routes schematic. Paul wrote Romans from Corinth, about AD 57.')
    m.route([g('Jerusalem'), g('Antioch'), g('Tarsus'), (32.0, 38.0), g('Ephesus'), g('Troas'), g('Philippi'), g('Thessalonica'), (20.5, 41.6), (19.5, 42.4)], RED, width=3)
    m.route([g('Corinth'), (26.5, 37.0), (30.5, 36.0), (34.2, 33.2), g('Jerusalem')], GOLD, dash='7 6', width=2.5)
    m.route([g('Jerusalem'), (32.0, 32.8), (24.0, 34.3), (18.5, 36.4), (15.6, 38.4), g('Rome')], GOLD, dash='7 6', width=2.5)
    m.route([g('Rome'), (8.0, 41.5), (3.0, 40.5), (-1.0, 39.5), (-4.0, 39.8)], GOLD, dash='7 6', width=2.5)
    C = m.city
    C('Jerusalem', *g('Jerusalem'), pos='l', kind='big', bold=True)
    C('Antioch', *g('Antioch'), pos='l', size=13)
    C('Ephesus', *g('Ephesus'), pos='b', size=13)
    C('Corinth', *g('Corinth'), pos='b', bold=True, note='(Romans written)')
    C('Philippi', *g('Philippi'), pos='t', size=13)
    C('Thessalonica', *g('Thessalonica'), pos='b', size=13, dx=-6)
    C('Rome', *g('Rome'), pos='t', kind='big', bold=True)
    m.rlabel('ILLYRICUM', 17.6, 43.9, size=15, spacing=2, rotate=-35)
    m.rlabel('SPAIN', -4.5, 40.4, size=18, spacing=4)
    m.rlabel('ITALY', 13.3, 43.6, size=13, spacing=3, color='#6b5a3c', rotate=-40)
    m.rlabel('ASIA', 30.0, 39.4, size=13, spacing=3, color='#6b5a3c')
    m.water_label('Mediterranean Sea', 14.0, 34.6, size=18)
    m.water_label('Black Sea', 34.0, 43.2, size=15)
    m.legend([('line', RED, 'Gospel preached “all the way around”'), ('dash', GOLD, 'Planned: Jerusalem, Rome, then Spain (vv. 24–28)')],
             250, int(m.h) - 62, size=12.5)
    return m


# L. Solomon's twelve districts
def m_districts():
    m = Map('solomon-districts', 33.6, 30.95, 36.75, 33.4, 'Solomon’s twelve districts', '1 Kings 4:7–19',
            hand_rivers=['Jabbok', 'Yarmuk', 'Arnon', 'Kishon'], title_corner='tr',
            footnote='District areas approximate; several towns are uncertain. Judah (v. 19b?) is not numbered.')
    D = [
        (8, 'Naphtali', [(35.42, 33.4), (36.2, 33.4), (36.2, 32.83), (35.45, 32.83), (35.33, 33.0), (35.4, 33.2)], 'W', (35.45, 33.13)),
        (9, 'Asher and Bealoth', [(34.5, 33.4), (35.45, 33.4), (35.4, 33.2), (35.32, 33.0), (35.22, 32.86), (35.1, 32.76), (35.0, 32.72), (34.5, 32.72)], 'W', (35.2, 33.15)),
        (10, 'Issachar', [(35.0, 32.72), (35.1, 32.76), (35.22, 32.86), (35.32, 33.0), (35.45, 32.83), (36.2, 32.83), (36.2, 32.6), (35.45, 32.6), (35.2, 32.64), (35.05, 32.62)], 'W', (35.33, 32.75)),
        (5, 'Taanach, Megiddo, Beth-shean', [(34.95, 32.42), (35.05, 32.62), (35.2, 32.64), (35.45, 32.6), (36.2, 32.6), (36.2, 32.28), (35.4, 32.3), (35.2, 32.27), (35.1, 32.4)], 'W', (35.38, 32.46)),
        (4, 'Naphath-dor', [(34.5, 32.42), (34.5, 32.8), (35.05, 32.8), (35.08, 32.62), (34.97, 32.42)], 'W', (34.98, 32.7)),
        (3, 'Arubboth, Socoh, Hepher', [(34.5, 32.45), (34.97, 32.45), (35.12, 32.4), (35.22, 32.27), (35.0, 32.18), (34.85, 32.08), (34.5, 32.08)], 'W', (34.92, 32.28)),
        (1, 'Hill country of Ephraim', [(34.85, 32.08), (35.0, 32.18), (35.22, 32.27), (35.4, 32.3), (36.2, 32.3), (36.2, 31.94), (35.45, 31.95), (35.25, 31.97), (35.05, 31.99)], 'W', (35.38, 32.12)),
        (11, 'Benjamin', [(35.03, 32.0), (35.25, 31.97), (35.45, 31.95), (36.2, 31.94), (36.2, 31.76), (35.4, 31.75), (35.25, 31.76), (35.08, 31.78)], 'W', (35.38, 31.86)),
        (2, 'Makaz, Shaalbim, Beth-shemesh', [(34.5, 32.15), (34.9, 32.15), (35.1, 32.05), (35.09, 31.76), (34.9, 31.67), (34.5, 31.8)], 'W', (34.88, 31.98)),
        (6, 'Ramoth-gilead; Argob in Bashan', [(35.0, 32.45), (35.7, 32.45), (36.25, 32.35), (36.6, 32.6), (36.5, 33.2), (35.0, 33.2)], 'E', (36.1, 32.8)),
        (7, 'Mahanaim', [(35.0, 32.05), (35.85, 32.05), (36.05, 32.12), (36.25, 32.35), (35.7, 32.47), (35.0, 32.47)], 'E', (35.9, 32.3)),
        (12, 'Gilead (Sihon & Og)', [(35.0, 32.07), (35.85, 32.07), (36.05, 32.12), (36.15, 31.8), (36.0, 31.45), (35.0, 31.45)], 'E', (35.83, 31.75)),
    ]
    for n, name, pts, side, at in D:
        m.region(pts, TINTS[(n - 1) % len(TINTS)], side=side, smooth=1)
    m.region([(34.0, 31.0), (34.6, 31.8), (34.88, 31.68), (35.08, 31.75), (35.25, 31.76), (35.4, 31.75), (36.0, 31.76), (36.0, 30.8), (34.0, 30.8)], '#e6e0d2', side='W', opacity=0.7)
    D.sort()
    for n, name, pts, side, at in D:
        m.badge(str(n), *at, color=NAVY, r=11, pix=False)
    m.rlabel('JUDAH', 35.05, 31.45, size=15, spacing=3, color='#6b5a3c')
    m.rlabel('AMMON', 36.35, 31.85, size=12, spacing=2, color='#6b5a3c')
    m.rlabel('MOAB', 35.95, 31.2, size=12, spacing=2, color='#6b5a3c')
    m.rlabel('ARAM', 36.45, 33.3, size=12, spacing=2, color='#6b5a3c')
    m.water_label('Dead\nSea', 35.3, 31.35, size=11)
    C = m.city
    for n, pos, s in [('Dor', 'l', 13), ('Megiddo', 'l', 13), ('Taanach', 'bl', 12), ('Beth-shan', 'r', 12), ('Socoh', 'r', 12),
                      ('Shechem', 'l', 12), ('Beth-shemesh', 'bl', 12), ('Shaalbim', 'bl', 12), ('Ramoth-gilead', 'b', 12), ('Mahanaim', 'b', 12),
                      ('Hazor', 'l', 12), ('Gibeon', 'tl', 12), ('Acco', 'l', 12)]:
        C(n, *g(n), pos=pos, size=s)
    C('Jerusalem', *g('Jerusalem'), pos='b', kind='big', bold=True, size=13)
    rows = [('badge', (str(n), NAVY), f'{name}') for n, name, *_ in D]
    m.legend(rows, 10, int(m.h) - 12 * 19 - 25, size=12)
    return m


# M. Abram
def m_abram():
    m = Map('abram-journey', 31.0, 28.6, 49.0, 38.6, 'Abram’s journey', 'Ur → Haran (Genesis 11:31) → Canaan (12:1–9)',
            maxrank=5, title_corner='tl', footnote='Route approximate, following the Fertile Crescent. Ur lay near the ancient course of the Euphrates.')
    m.route([g('Ur'), (45.0, 31.9), g('Babylon'), (43.0, 33.6), (41.0, 34.5), (40.2, 35.2), (39.6, 36.0), g('Haran')], RED, num=1, num_t=0.45)
    m.route([g('Haran'), (37.6, 36.2), (36.8, 35.0), (36.5, 34.0), g('Damascus'), (35.65, 32.9), g('Shechem')], RED, num=2, num_t=0.4)
    m.route([g('Shechem'), g('Bethel')], RED, width=2.2, trim=6, trim_start=6)
    m.route([g('Bethel'), (34.95, 31.3), (34.6, 30.8)], RED, width=2.2, dash='5 4', trim_start=6)
    C = m.city
    C('Ur', *g('Ur'), pos='r', kind='big', bold=True)
    C('Babylon', *g('Babylon'), pos='l', size=13)
    C('Haran', *g('Haran'), pos='t', kind='big', bold=True)
    C('Damascus', *g('Damascus'), pos='r', bold=True)
    C('Shechem', *g('Shechem'), pos='l', bold=True, size=13, dy=-2)
    C('Bethel', *g('Bethel'), pos='l', bold=True, size=13, dy=4)
    C('Nineveh', *g('Nineveh'), pos='r', size=13)
    C('Carchemish', *g('Carchemish'), pos='l', size=13)
    C('Hebron', *g('Hebron'), pos='l', size=13, dy=8)
    m.text('toward the Negeb (12:9)', 34.5, 30.55, size=12, anchor='end')
    m.rlabel('MESOPOTAMIA', 42.0, 35.2, size=14, spacing=3, rotate=38, color='#6b5a3c')
    m.rlabel('ARABIAN DESERT', 40.5, 31.0, size=15, spacing=3, color='#6b5a3c')
    m.rlabel('EGYPT', 32.0, 29.5, size=14, spacing=3, color='#6b5a3c')
    m.water_label('Mediterranean\nSea', 32.5, 33.3, size=15)
    m.water_label('Persian\nGulf', 48.3, 30.45, size=12)
    m.text('Euphrates', 40.6, 34.4, size=12, rotate=-30, color='#3b6a8f')
    m.text('Tigris', 44.8, 34.6, size=12, rotate=55, color='#3b6a8f')
    m.legend([('badge', ('1', RED), 'Terah, Abram and family: Ur to Haran (11:31)'), ('badge', ('2', RED), 'Abram: Haran to Shechem, Bethel and on (12:4–9)')],
             170, int(m.h) - 56, size=12)
    return m


# N. Sheba
def m_sheba():
    m = Map('sheba-rebellion', 34.2, 31.6, 36.4, 33.35, 'Sheba’s rebellion', '2 Samuel 20', hand_rivers=['Yarmuk', 'Jabbok'],
            title_corner='tl', footnote='Route approximate: the text names only Gibeon and Abel-beth-maacah.')
    m.route([g('Jerusalem'), (35.19, 31.82), g('Gibeon')], RED, width=3, trim=6)
    m.route([g('Gibeon'), (35.25, 32.05), (35.3, 32.4), (35.42, 32.65), (35.5, 32.9), (35.56, 33.1), g('Abel-beth-maacah')], RED, dash='8 6', width=3)
    C = m.city
    C('Jerusalem', *g('Jerusalem'), pos='r', kind='big', bold=True)
    C('Gibeon', *g('Gibeon'), pos='l', bold=True, note='Joab kills Amasa (vv. 8–10)')
    C('Abel-beth-maacah', *g('Abel-beth-maacah'), pos='l', bold=True, note='siege; Sheba killed (vv. 14–22)')
    C('Dan', *g('Dan'), pos='r', size=13)
    C('Hazor', *g('Hazor'), pos='r', size=13)
    C('Shechem', *g('Shechem'), pos='l', size=13)
    C('Beth-shan', *g('Beth-shan'), pos='r', size=13)
    C('Jezreel', *g('Jezreel'), pos='l', size=13)
    m.text('Joab and Abishai pursue Sheba', 35.33, 32.93, size=13, anchor='middle', rotate=-72, color=RED, weight=600)
    m.rlabel('GALILEE', 35.05, 32.9, size=14, spacing=3, color='#6b5a3c')
    m.rlabel('EPHRAIM', 35.0, 32.15, size=14, spacing=3, color='#6b5a3c')
    m.rlabel('BENJAMIN', 35.38, 31.95, size=12, spacing=2, color='#6b5a3c')
    m.rlabel('JUDAH', 35.05, 31.68, size=13, spacing=3, color='#6b5a3c')
    m.rlabel('GILEAD', 35.8, 32.25, size=14, spacing=3, color='#6b5a3c')
    m.water_label('Mediterranean\nSea', 34.45, 32.3, size=16)
    m.water_label('Sea of\nGalilee', 35.77, 32.95, size=11)
    m.text('Jordan', 35.6, 32.2, size=12, rotate=-84, color='#3b6a8f')
    return m


# O. Absalom
def m_absalom():
    m = Map('absalom-rebellion', 34.85, 31.45, 36.1, 32.55, 'Absalom’s rebellion', '2 Samuel 15–19', hand_rivers=['Jabbok'],
            title_corner='tl', footnote='Routes and sites approximate; ? = uncertain. The forest of Ephraim lay in Gilead (18:6).')
    m.route([g('Hebron'), (35.18, 31.65), g('Jerusalem')], GREEN, width=3)
    m.route([g('Jerusalem'), g('Bahurim'), (35.38, 31.82), (35.5, 31.88), (35.6, 32.0), (35.66, 32.12), g('Mahanaim')], RED, width=3)
    m.route([g('Jerusalem'), (35.3, 31.9), (35.45, 32.0), (35.56, 32.1), (35.7, 32.3)], GREEN, width=3, dash='8 6')
    C = m.city
    C('Hebron', *g('Hebron'), pos='r', bold=True, note='Absalom made king (15:10)')
    C('Jerusalem', *g('Jerusalem'), pos='l', kind='big', bold=True)
    C('Bahurim', *g('Bahurim'), pos='br', size=13, dy=2)
    C('Mahanaim?', *g('Mahanaim'), pos='r', bold=True, note='David’s base (17:24)')
    C('Rabbah', *g('Rabbah'), pos='r', size=13)
    C('Lo-debar?', *g('Lo-debar'), pos='r', size=13)
    C('Jericho', *g('Jericho'), pos='l', size=13)
    C('forest of Ephraim?', 35.72, 32.33, pos='r', kind='battle', bold=True, note='Absalom defeated (18:6–15)', color=RED)
    C('Shechem', *g('Shechem'), pos='l', size=13)
    m.text('David flees', 35.47, 31.78, size=13, anchor='start', color=RED, weight=700)
    m.text('Absalom', 35.31, 32.02, size=13, anchor='middle', color=GREEN, weight=700, rotate=-38)
    m.rlabel('GILEAD', 35.88, 32.05, size=15, spacing=3, color='#6b5a3c')
    m.rlabel('EPHRAIM', 35.05, 32.1, size=14, spacing=3, color='#6b5a3c')
    m.rlabel('JUDAH', 35.0, 31.62, size=14, spacing=3, color='#6b5a3c')
    m.water_label('Dead Sea', 35.48, 31.55, size=13)
    m.text('Jordan', 35.565, 32.32, size=12, rotate=-84, color='#3b6a8f')
    m.text('Jabbok', 35.85, 32.25, size=12, color='#3b6a8f')
    m.legend([('line', GREEN, 'Absalom'), ('line', RED, 'David')], int(m.width) - 140, int(m.h) - 130, size=13, w=118)
    return m


MAPS = {f.__name__[2:]: f for f in [m_tribes, m_peter, m_kingdoms, m_jesus, m_neco, m_elijah, m_hagar, m_ark,
                                     m_solomon, m_bronze, m_paul, m_districts, m_abram, m_sheba, m_absalom]}

# ---------------------------------------------------------------- manifest
# image number -> (map function key, alt text, caption, optional near override)
PLACEMENTS = {
    1: ('tribes', None), 2: ('tribes', None), 12: ('tribes', None), 28: ('tribes', None), 41: ('tribes', None),
    3: ('peter', None),
    16: ('kingdoms', None), 36: ('kingdoms', None), 37: ('kingdoms', None),
    44: ('kingdoms', 'Last week, we completed our multi-week study in Amos.'),
    22: ('jesus', None), 29: ('jesus', None), 46: ('jesus', None),
    25: ('neco', None), 26: ('elijah', None), 55: ('elijah', None), 27: ('hagar', None), 30: ('ark', None),
    45: ('solomon', None), 47: ('bronze', None), 48: ('paul', None), 51: ('districts', None), 57: ('abram', None),
    58: ('sheba', None), 60: ('absalom', None),
}
INFO = {
    'tribes': ('map-twelve-tribes.svg', 'Map of the approximate territories of the twelve tribes of Israel, with Dan in both its southern and northern locations',
               'The twelve tribes of Israel. Approximate territories.'),
    'peter': ('map-1-peter-provinces.svg', 'Map of Asia Minor showing the Roman provinces of Pontus, Galatia, Cappadocia, Asia and Bithynia with key cities',
              'The provinces named in 1 Peter 1:1. Approximate boundaries.'),
    'kingdoms': ('map-israel-judah-850bc.svg', 'Map of Israel, Judah and their neighbors about 850 BC: Phoenicia, Aram-Damascus, Philistia, Ammon, Moab and Edom',
                 'Israel, Judah and their neighbors, about 850 BC. Approximate boundaries.'),
    'jesus': ('map-palestine-time-of-jesus.svg', 'Map of Palestine in the time of Jesus showing Galilee, Samaria, Judea, Perea and the Decapolis cities, with Cana, Sychar, Aenon and Bethany beyond the Jordan',
              'Palestine in the time of Jesus. Approximate locations.'),
    'neco': ('map-josiah-neco-609bc.svg', 'Map of Pharaoh Neco’s march from Egypt along the coast past Megiddo to Carchemish in 609 BC, where Josiah was killed at Megiddo',
             'Pharaoh Neco’s march and Josiah’s death at Megiddo, 609 BC. Approximate locations.'),
    'elijah': ('map-elijah-flight.svg', 'Map of Elijah’s flight from Jezreel to Beersheba and on to Mount Horeb (Sinai)',
               'Elijah’s flight from Jezreel to Horeb. Approximate locations.'),
    'hagar': ('map-hagar-shur.svg', 'Map of Hagar’s flight from Mamre near Hebron past Beersheba toward Shur, with Beer-lahai-roi',
              'Hagar flees toward Shur (Genesis 16). Approximate locations.'),
    'ark': ('map-ark-philistines.svg', 'Numbered map of the ark’s journey from Shiloh to Ebenezer, Ashdod, Gath, Ekron, Beth-shemesh and Kiriath-jearim',
            'The ark among the Philistines (1 Samuel 4–7). Approximate locations.'),
    'solomon': ('map-solomon-kingdom.svg', 'Map of the extent of Solomon’s kingdom from Lebo-hamath to the Brook of Egypt and from Tiphsah on the Euphrates to Gaza',
                'The extent of Solomon’s kingdom. Approximate locations.'),
    'bronze': ('map-bronze-casting.svg', 'Map of the Jordan plain between Succoth and Zarethan, where Solomon’s bronze was cast, and the route up to Jerusalem',
               'Where the temple bronze was cast, between Succoth and Zarethan. Approximate locations.'),
    'paul': ('map-paul-romans-15.svg', 'Map of the Mediterranean showing Paul’s preaching from Jerusalem around to Illyricum and his planned trip to Jerusalem, Rome and Spain',
             'Paul’s reach in Romans 15, from Jerusalem to Illyricum, with his hoped-for trip to Rome and Spain. Approximate locations.'),
    'districts': ('map-solomon-districts.svg', 'Numbered map of Solomon’s twelve administrative districts from 1 Kings 4 with key towns',
                  'Solomon’s twelve districts (1 Kings 4:7–19). Approximate locations.'),
    'abram': ('map-abram-journey.svg', 'Map of Abram’s journey from Ur to Haran and on to Shechem, with Damascus, Bethel and Hebron',
              'Abram’s journey from Ur to Canaan. Approximate locations.'),
    'sheba': ('map-sheba-rebellion.svg', 'Map of Joab’s pursuit of Sheba from Jerusalem and Gibeon north to Abel-beth-maacah',
              'Joab’s pursuit of Sheba (2 Samuel 20). Approximate locations.'),
    'absalom': ('map-absalom-rebellion.svg', 'Map of Absalom’s rebellion: Absalom from Hebron to Jerusalem, David’s flight across the Jordan to Mahanaim, and the battle in the forest of Ephraim',
                'Absalom’s rebellion and David’s flight to Mahanaim. Approximate locations.'),
}

def _own_items(path):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(open(path).read(), 'html.parser').select_one('article.card.outline')
    out = []
    for el in s.find_all(['li', 'p']):
        parts = []
        for t in el.find_all(string=True):
            if any(p.name in ('ul', 'ol') and el in p.parents for p in t.parents):
                continue
            parts.append(t)
        out.append(re.sub(r'\s+', ' ', ''.join(parts)).strip())
    return out

def _short_near(full, items, maxlen=80):
    """Shortest word-boundary prefix (>=50 chars, <=maxlen) whose first match is the same item as the full text."""
    target = next(i for i, t in enumerate(items) if full in t)
    words = full.split(' ')
    cand = ''
    for w in words:
        cand = (cand + ' ' + w).strip()
        if len(cand) < 50:
            continue
        first = next(i for i, t in enumerate(items) if cand in t)
        if first == target:
            return cand if len(cand) <= maxlen or cand == full else cand
    return full

def manifest():
    rows = json.load(open(f'{LESSONS}/imgrows.json'))
    out = {}
    for n, (key, override) in sorted(PLACEMENTS.items()):
        r = rows[n]
        u = r['u']
        items = _own_items(f"{LESSONS}/{u.replace('/', '_')}.html")
        full = override or re.sub(r'\s+', ' ', r['near']).strip()
        if not any(full in t for t in items):
            raise SystemExit(f'#{n}: near text not found on {u}')
        near = _short_near(full, items)
        f, alt, cap = INFO[key]
        h = f'<figure><img src="figures/{f}" alt="{esc(alt)}" loading="lazy"><figcaption>{esc(cap)}</figcaption></figure>'
        out.setdefault(u, []).append({'near': near, 'html': h})
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    json.dump(out, open(MANIFEST, 'w'), ensure_ascii=False, indent=1)
    print(MANIFEST, sum(len(v) for v in out.values()), 'placements on', len(out), 'lessons')

def render_png(paths, outdir='/tmp/mapshots'):
    from playwright.sync_api import sync_playwright
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for path in paths:
            pg = b.new_page(viewport={'width': 800, 'height': 600})
            pg.set_content(open(path).read())
            pg.locator('svg').screenshot(path=f"{outdir}/{os.path.basename(path)[:-4]}.png")
            pg.close()
        b.close()

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    keys = args or list(MAPS)
    paths = [MAPS[k]().save() for k in keys]
    if not args:
        manifest()
    if '--png' in sys.argv:
        render_png(paths)
