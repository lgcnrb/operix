# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Installation-specific delay reason labels and availability, keyed by stable codes."""
import json

from ..db import get_setting, set_setting
from ..errors import DomainError
from . import auth, picklists

KEY = "delay_reason_catalog"
FALLBACK = "G16"


def catalog(s):
    from .tasks import DELAY_REASONS
    rows = {code: {"label": label, "active": True} for code, label in DELAY_REASONS.items()}
    rows.update(json.loads(get_setting(s, KEY, "{}")))
    return rows


def labels(s, *, active_only=False):
    return {code: row["label"] for code, row in catalog(s).items() if row["active"] or not active_only}


def change(s, who, *, code=None, label=None, active=None):
    from .tasks import actor
    user = actor(s, who)
    if user.role != "ADMIN":
        raise DomainError("Gecikme nedenlerini yalnız Yönetici (Admin) düzenleyebilir")
    rows = catalog(s)
    if code is None:
        code = next((f"G{n:02d}" for n in range(17, 1000) if f"G{n:02d}" not in rows), None)
        if code is None:
            raise DomainError("Yeni gecikme nedeni kodu kalmadı")
    elif code not in rows:
        raise DomainError("Gecikme nedeni bulunamadı")
    row = rows.get(code, {"label": "", "active": True}).copy()
    if label is not None:
        name = picklists.tidy(label)
        if not 3 <= len(name) <= 100 or not picklists.key(name):
            raise DomainError("Gecikme nedeni 3 ile 100 karakter arasında olmalı")
        if any(k != code and picklists.key(v["label"]) == picklists.key(name) for k, v in rows.items()):
            raise DomainError("Bu gecikme nedeni zaten listede")
        row["label"] = name
    if not row["label"]:
        raise DomainError("Gecikme nedenini yazın")
    if active is not None:
        if not active and code == FALLBACK:
            raise DomainError("G16, Excel aktarımında kullanıldığı için etkin kalır")
        row["active"] = active
    rows[code] = row
    set_setting(s, KEY, json.dumps(rows, ensure_ascii=False))
    auth.audit(s, user.username, "PICKLIST", f"{code} · {row['label']} · " + ("etkin" if row["active"] else "pasif"))
    return code
