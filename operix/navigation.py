# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Page definitions shared by the desktop and web clients."""
# (key, title, icon, required permission | None = everyone, module, class)
NAV = [
    ("home", "Panelim", "home", None, "home", "HomePage"),
    ("dashboard", "Yönetim paneli", "activity", "reports", "dashboard", "DashboardPage"),
    ("tasks", "İşler", "check-square", None, "tasks", "TasksPage"),
    ("calendar", "Takvim", "calendar", None, "calendar", "CalendarPage"),
    ("risks", "Risk ve aksiyon", "alert", None, "risks", "RisksPage"),
    ("reports", "Raporlar", "trend", "reports", "reports", "ReportsPage"),
    ("audit_log", "Denetim kaydı", "shield", "audit", "audit_log", "AuditLogPage"),
    ("departments", "Birimler", "layers", "departments", "departments", "DepartmentsPage"),
    ("picklists", "Listeler", "list", "lists", "picklists", "PickListsPage"),
    ("users", "Kullanıcılar", "users", "users", "users", "UsersPage"),
    ("settings", "Ayarlar", "sliders", "settings", "settings", "SettingsPage"),
    ("web_admin", "Web sunucusu", "database", "settings", "web_admin", "WebAdminPage"),
]
# Sidebar sections (same order as NAV); the title also appears in the top bar as "Section › Page"
SECTIONS = [
    ("Genel", ["home", "dashboard", "tasks", "calendar", "risks"]),
    ("Kayıtlar", ["reports", "audit_log"]),
    ("Tanımlar", ["departments", "picklists"]),
    ("Sistem", ["users", "settings"]),
]
# Pages shown inside another page instead of the sidebar when the user can open both (otherwise they stay in the
# menu): page → (host page, the host's parameters, web address). Links to them open the host.
HOSTED = {"audit_log": ("users", {"tab": "audit"}, "#/users/audit"),
          "web_admin": ("settings", {"section": "web"}, "#/settings/web")}
NOT_CHOSEN = ("web_admin",)          # part of Settings: not offered on its own in a user's page choice
SECTION_OF = {k: title for title, keys in SECTIONS for k in keys} | {"web_admin": "Sistem"}

# Pages a role sees when the administrator has not chosen a user's pages (None = every page the role may open).
DEFAULT_PAGES: dict[str, tuple] = {}
ALWAYS = ("home",)                                        # the user's own panel: always open


def permitted(role: str) -> list[str]:
    """Pages the role is allowed to open at all (permission)."""
    from .authz import can
    return [k for k, _t, _i, perm, _m, _c in NAV if perm is None or can(role, perm)]


def hosted_for(user: dict) -> dict[str, tuple]:
    """The pages this user finds inside another page (both open for the user): page → (host, parameters, web address)."""
    mine = set(pages_for(user))
    return {k: v for k, v in HOSTED.items() if k in mine and v[0] in mine}


def pages_for(user: dict) -> list[str]:
    """The pages this user sees, in menu order: administrators everything; otherwise the administrator's choice for
    the user, or the role default — always limited to what the role may open."""
    role = user.get("role", "")
    allowed = permitted(role)
    if role == "ADMIN":
        return allowed
    chosen = user.get("pages")
    if chosen is None:
        chosen = DEFAULT_PAGES.get(role)
    if chosen is None:
        return allowed
    return [k for k in allowed if k in set(chosen) | set(ALWAYS)]


def start_page(user: dict) -> str:
    """Where the app opens: the user's own panel; top management, who is given no tasks, the management dashboard."""
    mine = pages_for(user)
    return "dashboard" if user.get("role") == "MANAGEMENT" and "dashboard" in mine else "home"
