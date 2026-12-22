#!/usr/bin/env python3
"""Naklada polska wersje na oryginalny plik HRM-10 V0.4.
Uzycie: python3 naloz.py HRM-10_V0.4_app_flashable.bin"""
import sys, os, json, base64, hashlib
if len(sys.argv) != 2:
    sys.exit(__doc__)
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "HRM-10_PL9.json")))
b = bytearray(open(sys.argv[1], "rb").read())
if hashlib.sha256(b).hexdigest() != d["sha_przed"]:
    sys.exit("To nie jest oryginalny plik V0.4. Nic nie zmieniono.")
for adres, dane in d["zmiany"]:
    dane = base64.b64decode(dane)
    b[adres:adres + len(dane)] = dane
if hashlib.sha256(b).hexdigest() != d["sha_po"]:
    sys.exit("Blad: wynik sie nie zgadza. Nic nie zapisano.")
open(d["plik"], "wb").write(b)
print("Gotowe:", d["plik"])
