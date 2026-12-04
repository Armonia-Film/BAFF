#!/usr/bin/env python3
"""Versioni leggere (WebP) delle immagini usate dai blocchi generati.

Si lancia a mano quando si aggiunge un'immagine nuova (serve Pillow: pip install pillow);
i file prodotti si salvano nel repository e genera.py li usa. Su Vercel non gira:
la costruzione resta senza dipendenze.
"""
import os
from PIL import Image

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (originale, destinazione, larghezza massima)
LISTA = [
    ('images/abel-ferrara.jpg', 'images/ospiti/abel-ferrara-600.webp', 600),
    ('images/elisabetta-sgarbi.jpg', 'images/ospiti/elisabetta-sgarbi-600.webp', 600),
    ('images/kevin-lee.jpg', 'images/ospiti/kevin-lee-600.webp', 600),
    ('images/mauro-giovanardi.jpg', 'images/ospiti/mauro-giovanardi-600.webp', 600),
]

for src, dst, w in LISTA:
    im = Image.open(os.path.join(RADICE, src)).convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.join(RADICE, dst)), exist_ok=True)
    im.save(os.path.join(RADICE, dst), 'WEBP', quality=78, method=6)
    print(dst, im.size, os.path.getsize(os.path.join(RADICE, dst)) // 1024, 'KB')
