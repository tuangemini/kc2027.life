#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Uu tien doc tep tuy bien trong custom/ truoc khi doc core/ de khong bao gio xung dot."""
from pathlib import Path

def resolve_app_file(filename: str) -> Path:
    app_root = Path(__file__).resolve().parent.parent
    custom_candidate = app_root / "custom" / filename
    if custom_candidate.exists():
        return custom_candidate
    return app_root / "core" / filename
