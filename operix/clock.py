# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""The time the work records are written with: the computer's clock — except while the invented sample data is
loaded (services/demo.py), which lives every task's story on the day it happened (`with clock.at(day):`), so the
history, holds, requests and decisions carry believable dates instead of all one second. Nothing else sets it."""
from contextlib import contextmanager
from datetime import date, datetime

_AT: datetime | None = None


def now() -> datetime:
    return _AT if _AT is not None else datetime.now()


def today() -> date:
    return now().date()


@contextmanager
def at(when: datetime):
    """Write as if it were `when` (never later than now: the future cannot have happened)."""
    global _AT
    old, _AT = _AT, min(when, datetime.now())
    try:
        yield
    finally:
        _AT = old
