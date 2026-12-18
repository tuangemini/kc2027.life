#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, urllib.request
for port in range(9230, 9237):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=0.6) as r:
            info = json.loads(r.read().decode("utf-8"))
            print(f"[SAN SANG] Cong CDP {port}: {info.get('Browser', 'Chrome')}")
    except Exception:
        print(f"[CHUA MO] Cong CDP {port}")
