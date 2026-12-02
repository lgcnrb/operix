"""The log file is in English whatever the UI language; data (task titles, names) stays as entered."""
import logging

from operix import i18n, log


def test_turkish_texts_reach_the_log_in_english(tmp_path, monkeypatch):
    assert i18n.LANG == "tr"                                   # UI stays Turkish
    log.setup()
    rec = logging.LogRecord("operix.t", logging.INFO, __file__, 1, "AUDIT %s | %s | %s", (
        "DEPARTMENT_SAVE", "admin", "Bakım: kullanımdan kaldırıldı"), None)
    log._English().filter(rec)
    assert rec.getMessage() == "AUDIT DEPARTMENT_SAVE | admin | Bakım: taken out of use"
    assert i18n.en("Gerçekleşen bitiş tarihi girilmeden iş tamamlandı sayılamaz") == \
        "A task cannot count as completed without its actual end date"
    line = "TASK CREATE | #7 | Pres 2 kamera montajı | by mudur"
    assert i18n.en(line) == line                               # an English line with data stays as it is
    assert i18n.t("İş tamamlandı") == "İş tamamlandı"          # the UI translation is not switched on by the log
