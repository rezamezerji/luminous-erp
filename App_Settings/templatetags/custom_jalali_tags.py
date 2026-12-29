import re
from datetime import datetime

from django import template
from django.utils import timezone
from jalali_date import datetime2jalali

register = template.Library()


@register.filter(name="custom_jalali_date")
def custom_jalali_date(value):

    if value is None:
        return ""

    if isinstance(value, str):
        formats = ["%Y/%m/%d %H:%M:%S", "%Y/%m/%d"]
        for fmt in formats:
            try:
                dt = datetime.strptime(value, fmt)
                break
            except ValueError:
                continue
        else:

            persian_pattern = r"(\d{1,2})\s+(.+?)\s+(\d{4})،\s+ساعت\s+(\d{1,2}):(\d{2})"
            match = re.match(persian_pattern, value)

            if match:
                day, month_name, year, hour, minute = match.groups()

                persian_months = {
                    "ژانویه": 1,
                    "فوریه": 2,
                    "مارس": 3,
                    "آوریل": 4,
                    "مه": 5,
                    "ژوئن": 6,
                    "ژوئیه": 7,
                    "اوت": 8,
                    "سپتامبر": 9,
                    "اکتبر": 10,
                    "نوامبر": 11,
                    "دسامبر": 12,
                }

                month_num = persian_months.get(month_name, 1)

                try:
                    dt = datetime(
                        int(year), month_num, int(day), int(hour), int(minute)
                    )
                except ValueError:
                    return value
            else:
                return value

    elif isinstance(value, datetime):
        dt = value
    else:
        return value

    try:
        jalali_dt = datetime2jalali(dt)
        if jalali_dt is None:
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        return jalali_dt.strftime("%Y/%m/%d %H:%M:%S")
    except Exception as e:
        print(f"Error in conversion: {e}")
        return dt.strftime("%Y-%m-%d %H:%M:%S")
