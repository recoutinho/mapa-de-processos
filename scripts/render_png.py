#!/usr/bin/env python3
"""Renderiza o mapa em PNG para conferir o desenho. Precisa de Playwright (pip install playwright && playwright install chromium)."""
import sys
from playwright.sync_api import sync_playwright
src, out = sys.argv[1], sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1760, 'height': 1000})
    pg.goto('file://' + __import__('os').path.abspath(src)); pg.wait_for_timeout(2000)
    pg.screenshot(path=out, full_page=True); b.close()
print('ok', out)
