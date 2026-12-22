from django.apps import AppConfig


class StHrConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "St_Hr"
    verbose_name = "منابع انسانی"

    # def ready(self):
    #    # --------------------------------------------------------------
    #    # 1) Accept “/” when the user types the date manually
    #    # --------------------------------------------------------------
    #    from jalali_date.fields import JalaliDateField, JalaliDateTimeField


#
#    for field_cls in (JalaliDateField, JalaliDateTimeField):
#        formats = list(getattr(field_cls, "input_formats", []))
#        # add slash variants before the existing formats
#        for fmt in ("%Y/%m/%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M"):
#            if fmt not in formats:
#                formats.insert(0, fmt)
#        field_cls.input_formats = formats
#
#    # --------------------------------------------------------------
#    # 2) Force the widget to *write* “/” as well (keep your previous
#    #    format_value patch – it is still useful for read‑only display)
#    # --------------------------------------------------------------
#    from jalali_date import widgets as jw
#
#    def _wrap(orig):
#        def _fmt(self, value):
#            result = orig(self, value)
#            if isinstance(result, str):
#                return result.replace("-", "/")
#            return result
#
#        return _fmt
#
#    for cls_name in ("AdminJalaliDateWidget", "AdminJalaliDateTimeWidget"):
#        cls = getattr(jw, cls_name, None)
#        if cls is not None:
#            cls.format_value = _wrap(cls.format_value)
#
#            # ensure the widget’s *format* attribute is the slash format
#            _orig_init = cls.__init__
#
#            def _patched_init(self, attrs=None, format=None, _orig=_orig_init):
#                if format is None:
#                    format = "%Y/%m/%d"
#                _orig(self, attrs=attrs, format=format)
#
#            cls.__init__ = _patched_init
#
