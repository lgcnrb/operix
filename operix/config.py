# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Application constants, roles and permissions."""
import os

APP_NAME = "OPERIX"
APP_TAGLINE = "Dijital Operasyon Yönetim Platformu"
APP_ORG = os.environ.get("OPERIX_SETTINGS_ORG", "OPERIX")   # tests use a separate settings key
VERSION = "0.1.0"
AUTHOR = "Selim Birincioğlu"                  # copyright holder (LICENSE)
AUTHOR_URL = "https://github.com/lgcnrb"

from . import paths, setup_config  # noqa: E402

DATA_DIR = paths.data_home()          # %USERPROFILE%\.operix
# database: OPERIX_DB (e.g. a network database) > the name chosen in the installer (setup.ini) > operix.db
_db_file = setup_config.database_file(DATA_DIR) or paths.default_db(DATA_DIR)
DEFAULT_DB_URL = os.environ.get("OPERIX_DB") or f"sqlite:///{_db_file.as_posix()}"
BACKUP_DIR = DATA_DIR / paths.BACKUPS
FILES_DIR = DATA_DIR / paths.FILES

ROLES = {
    "ADMIN": "Sistem yöneticisi",
    "MANAGEMENT": "Üst yönetim",
    "DEPT_MANAGER": "Birim yöneticisi",
    "STAFF": "Personel",
}
LEGACY_ROLES: dict[str, str] = {}

# permission -> allowed roles
PERMISSIONS = {
    "task_create": {"ADMIN", "DEPT_MANAGER"},                 # create, plan and assign tasks (own department)
    "task_propose": {"STAFF"},                                # open one's own task; the plan is approved first
    "task_approve": {"ADMIN", "DEPT_MANAGER"},                # approve / return a completed task, cancel a task
    "task_all": {"ADMIN", "MANAGEMENT"},                      # see the tasks of every department
    "reports": {"ADMIN", "MANAGEMENT", "DEPT_MANAGER"},
    "lists": {"ADMIN", "DEPT_MANAGER"},                       # task categories, places
    "departments": {"ADMIN"},
    "audit": {"ADMIN", "MANAGEMENT"},                         # audit log screen
    "users": {"ADMIN"},
    "settings": {"ADMIN"},
}

ROLE_INFO = {
    "ADMIN": "Her şey: kullanıcılar, birimler, ayarlar, yedekleme ve tüm işler.",
    "MANAGEMENT": "Tüm birimlerin işlerini, raporları ve denetim kaydını görüntüler. İş oluşturmaz.",
    "DEPT_MANAGER": "Kendi biriminde iş oluşturur, sorumlu atar, takip eder; tamamlanan işi onaylar veya geri "
                    "gönderir.",
    "STAFF": "Kendisine atanan işleri görür; başlatır, bekletir, gecikme bildirir, tamamlandı bildirir. Kendi işini "
             "önerir; plan ve kapanış birim yöneticisinin onayına gider.",
}

PERMISSION_LABELS = {
    "task_create": "İş oluşturma ve atama",
    "task_propose": "Kendi işini önerme (yönetici onayıyla)",
    "task_approve": "İş onaylama ve iptal",
    "task_all": "Tüm birimlerin işlerini görme",
    "reports": "Raporlar",
    "lists": "Listeler (iş kategorileri, yerler)",
    "departments": "Birim yönetimi",
    "audit": "Denetim kaydı",
    "users": "Kullanıcı yönetimi",
    "settings": "Ayarlar ve yedekleme",
}


def can(role: str, perm: str) -> bool:
    role = LEGACY_ROLES.get(role, role)
    return role in PERMISSIONS.get(perm, set())


MIN_PASSWORD = 8
MAX_FAILED_LOGINS = 5
LOCK_MINUTES = 5
IDLE_DEFAULT_MIN = 30            # session timeout (minutes) until Settings changes it
