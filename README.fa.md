[![CI](https://github.com/rezamezerji/luminous-erp/actions/workflows/ci.yml/badge.svg)](https://github.com/rezamezerji/luminous-erp/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.15-blue)
![Django](https://img.shields.io/badge/django-6.1-darkgreen)
[![License: Proprietary](https://img.shields.io/badge/license-Proprietary-red)](LICENSE)

[English](README.md) · **فارسی**

---

# Luminous ERP
## سامانه یکپارچه مدیریت منابع، اطلاعات و فرایندهای سازمانی
<div dir="rtl" align="right">

Luminous ERP یک سامانه یکپارچه مدیریت منابع سازمانی (ERP) و مدیریت اطلاعات است که با هدف ایجاد بستری متمرکز برای مدیریت اطلاعات، ساختار سازمانی، منابع انسانی و فعالیت‌های اداری و عملیاتی شرکت‌ها و سازمان‌ها توسعه داده شده است.
</div>

این سامانه با در نظر گرفتن نیازهای سازمان‌های ایرانی طراحی شده و از زبان فارسی، رابط کاربری راست‌چین و تقویم شمسی پشتیبانی می‌کند.

مستندات پروژه در دو بخش مستقل ارائه شده‌اند:

1. امکانات نرم‌افزار و راهنمای شناخت قابلیت‌ها برای کاربران و مدیران سازمانی.
2. مشخصات فنی، معماری و امکانات توسعه برای برنامه‌نویسان و مدیران فنی.

---

## تصاویر

### شروع کار

| صفحه ورود | داشبورد |
| :---: | :---: |
| <img src="assets/screenshots/01-login-page.jpg" alt="صفحه ورود" width="400" /> | <img src="assets/screenshots/02-homepage.png" alt="داشبورد اصلی" width="400" /> |
| صفحه ورود راست‌چین فارسی | داشبورد اصلی با لینک سریع به اپ‌ها |

### مدیریت منابع انسانی

| ماژول‌های منابع انسانی | فهرست پرسنل |
| :---: | :---: |
| <img src="assets/screenshots/03-hr-modules.png" alt="ماژول‌های منابع انسانی" width="400" /> | <img src="assets/screenshots/04-personnel-list.png" alt="فهرست پرسنل" width="400" /> |
| نمای کلی ماژول‌های منابع انسانی | فهرست پرسنل با تاریخ شمسی و برچسب وضعیت |

### فرم پرسنل

| اطلاعات شناسنامه‌ای | بانکی و بیمه |
| :---: | :---: |
| <img src="assets/screenshots/05-personnel-form.png" alt="فرم پرسنل — اطلاعات شناسنامه‌ای" width="400" /> | <img src="assets/screenshots/06-personnel-form.png" alt="فرم پرسنل — بانکی و بیمه" width="400" /> |
| اطلاعات شناسنامه‌ای و تماس | فیلدهای بانکی و بیمه |

| تصاویر و فیلدهای خودکار | اعضای خانواده |
| :---: | :---: |
| <img src="assets/screenshots/07-personnel-form.png" alt="فرم پرسنل — تصاویر و فیلدهای خودکار" width="400" /> | <img src="assets/screenshots/08-family-members.png" alt="اعضای خانواده" width="400" /> |
| تصاویر پرسنل و امضا همراه با فیلدهای خودکار | بخش اینلاین اعضای خانواده |

| سوابق تحصیلی | سوابق شغلی |
| :---: | :---: |
| <img src="assets/screenshots/09-education-history.png" alt="سوابق تحصیلی" width="400" /> | <img src="assets/screenshots/10-employment-history.png" alt="سوابق شغلی" width="400" /> |
| بخش اینلاین سوابق تحصیلی | بخش اینلاین سوابق شغلی |

### پیکربندی

| اطلاعات پایه | تنظیمات |
| :---: | :---: |
| <img src="assets/screenshots/11-basic-informations.png" alt="اطلاعات پایه" width="400" /> | <img src="assets/screenshots/12-settings.png" alt="تنظیمات" width="400" /> |
| جداول مرجع — شغل، سمت، تحصیلات، بیمه | عناوین ثابت و پیکربندی سامانه |

---

## نسخه آزمایشی آنلاین

برای مشاهده و بررسی عملی امکانات سامانه Luminous ERP می‌توانید از نسخه آنلاین آزمایشی استفاده کنید:

**آدرس سامانه:** https://luminouserp.up.railway.app

**اطلاعات ورود:**

- **نام کاربری:** `user`
- **رمز عبور:** `User@123`

> توجه: این نسخه صرفاً با هدف نمایش و آزمایش امکانات سامانه ارائه شده است. امکانات و اطلاعات موجود در آن ممکن است با نسخه عملیاتی متفاوت باشد.

> این نسخه یک دموی آنلاین با داده های آزمایشی است و حساب کاربری آن محدود است.
> به جهت حفظ محرمانگی، لطفا داده های واقعی ثبت نکنید.

---

## نصب و راه‌اندازی

### پیش‌نیازها

- Python 3.15 یا بالاتر
- pip (همراه با Python نصب می‌شود)
- Git

### شروع سریع — ویندوز (cmd.exe)

```bat
REM ۱. ساخت پوشه پروژه و ورود به آن
mkdir C:\TechExpert
cd C:\TechExpert

REM ۲. کلون مخزن
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

REM ۳. ساخت و فعال‌سازی محیط مجازی
python -m venv venv
venv\Scripts\activate.bat

REM ۴. نصب وابستگی‌ها
REM    از `python -m pip` استفاده کنید — requirements شامل خود pip هست و
REM    pip نمی‌تواند روی ویندوز خودش را جایگزین کند.
python -m pip install -r requirements-dev.txt

REM ۵. ساخت .env و تنظیم SECRET_KEY
copy .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
REM    → خروجی را در .env به عنوان مقدار SECRET_KEY قرار دهید

REM ۶. اجرای مایگریت
python manage.py migrate

REM ۷. ساخت کاربر ادمین
python manage.py createsuperuser

REM ۸. (اختیاری) بارگذاری داده‌های نمونه
python -X utf8 manage.py loaddata data/sample_data.json --ignorenonexistent

REM ۹. اجرای سرور توسعه
python manage.py runserver localhost:81
```

### شروع سریع — macOS / Linux

```bash
# ۱. ساخت پوشه پروژه و ورود به آن
mkdir -p ~/TechExpert
cd ~/TechExpert

# ۲. کلون مخزن
git clone https://github.com/rezamezerji/luminous-erp.git
cd luminous-erp

# ۳. ساخت و فعال‌سازی محیط مجازی
python3 -m venv venv
source venv/bin/activate

# ۴. نصب وابستگی‌ها
#    از `python -m pip` استفاده کنید — requirements شامل خود pip هست.
python -m pip install -r requirements-dev.txt

# ۵. ساخت .env و تنظیم SECRET_KEY
cp .env.example .env
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
#    → خروجی را در .env به عنوان مقدار SECRET_KEY قرار دهید

# ۶. اجرای مایگریت
python manage.py migrate

# ۷. ساخت کاربر ادمین
python manage.py createsuperuser

# ۸. (اختیاری) بارگذاری داده‌های نمونه
python manage.py loaddata data/sample_data.json --ignorenonexistent

# ۹. اجرای سرور توسعه
python manage.py runserver localhost:81
```

مرورگر خود را باز کنید و به <http://localhost:81/> بروید.

> **توجه:** `MEDIA_ROOT` (`/media/`) تنها زمانی توسط Django سرو می‌شود که `DEBUG=True` باشد. در محیط تولید (`DEBUG=False`)، باید web server (nginx / caddy / Apache) مسئول سرو `/media/` باشد — این رفتار استاندارد Django است.

**ببینید:** [CONTRIBUTING.md](CONTRIBUTING.md) برای جزئیات کامل راه‌اندازی، روند به‌روزرسانی وابستگی‌ها و قراردادهای کدنویسی.

---

# بخش اول: معرفی نرم‌افزار و امکانات کاربردی

این بخش برای مدیران، کارشناسان، کارکنان و افرادی نوشته شده است که می‌خواهند بدانند Luminous ERP چه امکاناتی در اختیار سازمان قرار می‌دهد.

## ۱. معرفی و اهداف نرم‌افزار
<div dir="rtl" align="right">

Luminous ERP با هدف یکپارچه‌سازی اطلاعات سازمانی و کاهش پراکندگی اطلاعات در بخش‌های مختلف یک شرکت طراحی شده است.

در بسیاری از سازمان‌ها، اطلاعات پرسنلی، مشخصات شرکت‌ها، اطلاعات پایه، سوابق شغلی و سایر داده‌های اداری در فایل‌ها و سامانه‌های مختلف نگهداری می‌شوند. این پراکندگی مدیریت اطلاعات، دسترسی به سوابق و تهیه گزارش‌های مدیریتی را دشوار می‌کند.

Luminous تلاش می‌کند این اطلاعات را در یک محیط یکپارچه و ساختاریافته در اختیار کاربران مجاز قرار دهد.
</div>

### اهداف اصلی

- یکپارچه‌سازی اطلاعات سازمانی.
- ایجاد بانک اطلاعاتی متمرکز.
- کاهش ورود اطلاعات تکراری.
- افزایش نظم و دقت در نگهداری سوابق.
- تسهیل دسترسی کاربران مجاز به اطلاعات.
- بهبود مدیریت اطلاعات پرسنلی.
- فراهم‌کردن بستر توسعه فرایندهای سازمانی.
- افزایش شفافیت در سوابق ثبت و تغییر اطلاعات.

## ۲. امکانات عمومی سیستم

### ۲.۱. مدیریت اطلاعات سازمان

- ثبت و نگهداری مشخصات عمومی شرکت.
- مدیریت اطلاعات هویتی و سازمانی.
- مدیریت لوگو و مشخصات ظاهری سازمان.
- مدیریت اطلاعات مورد استفاده در اسناد و مکاتبات.
- مدیریت پیام‌ها و اطلاعیه‌های صفحه ورود.
- مدیریت اطلاعات عمومی و محتوای نمایشی سیستم.

### ۲.۲. مدیریت کاربران

- مدیریت حساب‌های کاربری.
- نگهداری اطلاعات پروفایل کاربران.
- مدیریت گروه‌های کاربری و دسترسی‌ها.
- امکان ارتباط اطلاعات کاربران با سایر بخش‌های سازمانی.
- تفکیک دسترسی‌ها بر اساس مجوزهای تعریف‌شده.

### ۲.۳. مدیریت اطلاعات پایه

- نگهداری اطلاعات مرجع مورد استفاده در بخش‌های مختلف.
- مدیریت دسته‌بندی‌ها و طبقه‌بندی‌های سازمانی.
- مدیریت اطلاعات جغرافیایی.
- مدیریت مشاغل و سمت‌ها.
- مدیریت انواع استخدام و وضعیت‌های کاری.
- مدیریت اطلاعات تحصیلی.
- مدیریت اطلاعات بیمه‌ای.
- مدیریت شیفت‌های کاری.
- مدیریت روابط خانوادگی.

### ۲.۴. مدیریت ساختار سازمانی

- ثبت اشخاص حقوقی.
- تعریف ارتباط میان شرکت‌ها و مجموعه‌ها.
- ایجاد ساختارهای سلسله‌مراتبی.
- مشخص‌کردن روابط والد و زیرمجموعه.
- مدیریت محل‌های کار.
- استفاده از اطلاعات سازمانی در سایر بخش‌های سیستم.

## ۳. مدیریت منابع انسانی

اپلیکیشن منابع انسانی یکی از بخش‌های اصلی Luminous ERP است و برای نگهداری اطلاعات پرسنل و سوابق وابسته طراحی شده است.

### ۳.۱. پرونده پرسنلی

برای هر پرسنل امکان نگهداری اطلاعات زیر فراهم شده است:

**اطلاعات هویتی:**

- نام و نام خانوادگی.
- نام پدر.
- کد ملی.
- شماره شناسنامه.
- جنسیت.
- تاریخ و محل تولد.

**اطلاعات شغلی:**

- نوع استخدام.
- وضعیت استخدام.
- تاریخ استخدام.
- تاریخ خاتمه همکاری.
- محل خدمت.
- شغل و سمت.
- گروه پرسنلی.
- شیفت کاری.

**اطلاعات تماس:**

- نشانی محل سکونت.
- شماره تلفن ثابت.
- شماره تلفن همراه.
- اطلاعات تماس اضطراری.
- نشانی پست الکترونیکی.

**اطلاعات مالی و بیمه‌ای:**

- شماره حساب بانکی.
- شماره کارت.
- شماره شبا.
- اطلاعات بیمه پایه.
- اطلاعات بیمه تکمیلی.
- اطلاعات بیمه عمر و حوادث.

**اطلاعات تکمیلی:**

- تصویر پرسنلی.
- تصویر امضا.
- ارتباط با حساب کاربری سیستم.

### ۳.۲. مدیریت اعضای خانواده

- ثبت اعضای خانواده پرسنل.
- نگهداری اطلاعات هویتی.
- تعیین نسبت خانوادگی.
- ثبت تاریخ تولد و جنسیت.
- نگهداری اطلاعات بیمه تکمیلی.
- ارتباط اطلاعات خانواده با پرونده پرسنلی.

### ۳.۳. مدیریت سوابق تحصیلی

- ثبت مقاطع تحصیلی.
- ثبت رشته و گرایش.
- تعیین مرکز آموزشی.
- ثبت معدل.
- ثبت تاریخ شروع و پایان تحصیل.
- ثبت عنوان پایان‌نامه یا پروژه.
- تعیین وضعیت فارغ‌التحصیلی.

### ۳.۴. مدیریت سوابق شغلی

- ثبت سوابق اشتغال.
- ثبت عنوان شغلی.
- ثبت محل کار.
- ثبت نوع و وضعیت استخدام.
- ثبت اطلاعات بیمه.
- نگهداری تاریخ شروع و پایان همکاری.

## ۴. امکانات مدیریتی و تجربه کاربری

### ۴.۱. محیط فارسی

تمام رابط کاربری با در نظر گرفتن زبان فارسی و چیدمان راست‌چین طراحی و سفارشی‌سازی شده است.

### ۴.۲. تقویم شمسی

امکان نمایش و ورود تاریخ در قالب تقویم شمسی برای بخش‌های پشتیبانی‌شده سیستم فراهم شده است.

### ۴.۳. محیط روشن و تاریک

کاربران می‌توانند از دو حالت نمایشی روشن و تاریک استفاده کنند.

### ۴.۴. جستجو و فیلتر

برای دسترسی سریع‌تر به اطلاعات، امکانات جستجو، فیلتر و مرتب‌سازی در صفحات مدیریتی فراهم شده است.

### ۴.۵. مدیریت حذف اطلاعات

در بخش‌های پشتیبانی‌شده، حذف اطلاعات به‌صورت منطقی انجام می‌شود؛ بنابراین اطلاعات حذف‌شده لزوماً از پایگاه داده پاک نمی‌شوند و امکان حفظ سوابق وجود دارد.

### ۴.۶. ثبت سوابق تغییرات

اطلاعات مربوط به ایجاد و آخرین ویرایش رکوردها، از جمله کاربر و زمان انجام عملیات، در بخش‌های پشتیبانی‌شده ثبت می‌شوند.

### ۴.۷. داشبورد مدیریتی

داشبورد سیستم امکاناتی برای مشاهده اطلاعات مدیریتی فراهم می‌کند:

- تعداد رکوردهای مدل‌های پشتیبانی‌شده.
- آمار فعالیت‌های امروز.
- آمار فعالیت‌های اخیر.
- آخرین فعالیت ثبت‌شده.
- نمودار فعالیت هفت روز اخیر.
- نمایش کاربران فعال‌تر.
- دسترسی سریع به بخش‌های مدیریتی.

## ۵. اپلیکیشن‌های اصلی و کاربرد آن‌ها

| اپلیکیشن | کاربرد |
|---|---|
| `App_Settings` | تنظیمات عمومی، کاربران و امکانات مشترک |
| `St_BasicInformation` | اطلاعات پایه و دسته‌بندی‌های سازمانی |
| `St_Infrastructure` | مدیریت اشخاص حقوقی و ساختار سازمان |
| `St_Hr` | مدیریت منابع انسانی و پرونده‌های پرسنلی |
| `admin_override` | تنظیم ساختار منوی مدیریتی |

## ۶. قابلیت‌های توسعه آتی

معماری سیستم برای توسعه حوزه‌های دیگر ERP در نظر گرفته شده است.

حوزه‌های توسعه مورد نظر عبارت‌اند از:

- حسابداری و امور مالی.
- دریافت و پرداخت.
- مدیریت خرید و تدارکات.
- فاکتورها و اسناد مالی.
- مدیریت خزانه‌داری.
- انبارداری و مدیریت موجودی.
- مدیریت حضور و غیاب.
- مدیریت درخواست‌های سازمانی.
- مدیریت غذاخوری و تغذیه.
- گردش کارهای اداری و سازمانی.
- گزارش‌های مدیریتی و عملیاتی.

این موارد در نقشه راه توسعه قرار دارند و نباید به‌عنوان قابلیت‌های تکمیل‌شده نسخه فعلی تلقی شوند.

---

# بخش دوم: مشخصات فنی و مستندات توسعه‌دهندگان

این بخش برای برنامه‌نویسان، معماران نرم‌افزار، توسعه‌دهندگان Django و مدیران فنی در نظر گرفته شده است.

## ۷. فناوری‌ها و ابزارهای توسعه

| بخش | فناوری |
|---|---|
| زبان برنامه‌نویسی | Python |
| فریم‌ورک Backend | Django 6.1 |
| پایگاه داده فعلی | SQLite |
| ORM | Django ORM |
| پنل مدیریت | Customized Django Admin |
| Frontend | HTML5, CSS3, JavaScript |
| JavaScript Library | jQuery |
| Workflow | Django Viewflow |
| Import / Export | Django Import-Export |
| Filtering | django-filter |
| Change History | django-old-new-history |
| Image Processing | Pillow |
| Static Files | WhiteNoise |
| Jalali Calendar | jdatetime, persiantools, django-jalali |

## ۸. معماری نرم‌افزار

پروژه با معماری ماژولار توسعه داده شده است.

### اصول طراحی

- Modular Architecture
- Reusable Components
- DRY
- Fat Models, Thin Views, Dumb Templates
- ORM Query Optimization
- Separation of Business Domains
- Security by Design
- Incremental Development

### هسته مشترک

اپلیکیشن `App_Settings` مسئول ارائه ساختارهای پایه و کامپوننت‌های مشترک است.

Mixinهای اصلی:

- `MainEntityMixin`
- `ForeignKeyEntityMixin`
- `BaseEntityMixin`

این ساختارها در مدل‌های مختلف برای مدیریت فیلدهای عمومی، وضعیت، حذف منطقی و اطلاعات ممیزی استفاده می‌شوند.

## ۹. سفارشی‌سازی‌های Django Admin

یکی از مهم‌ترین بخش‌های توسعه پروژه، امکاناتی است که به Django Admin اضافه شده‌اند و در حالت پیش‌فرض Django وجود ندارند.

### ۹.۱. کلاس‌های پایه Admin

- `admin_MainEntityMixin`
- `admin_MainEntityMixin_MasterDetail`
- `admin_ForeignKeyEntityMixin`
- `admin_BaseEntityMixin`

این کلاس‌ها رفتار مشترک مدل‌های مدیریتی را استاندارد می‌کنند.

### ۹.۲. Soft Delete

- حذف منطقی رکوردها.
- فیلتر رکوردهای حذف‌شده.
- عملیات گروهی حذف منطقی.
- مدیریت وضعیت فعال و غیرفعال.
- پشتیبانی از حذف منطقی Inlineها.
- حفظ اطلاعات وابسته.

### ۹.۳. Audit Metadata

ثبت خودکار:

- Creator
- LastModifier
- Creation Date
- Modification Date

### ۹.۴. Custom Actions

- Bulk Soft Delete
- Bulk Enable
- Bulk Disable

### ۹.۵. Master-Detail

- Inlineهای سفارشی.
- مدیریت ذخیره‌سازی والد و فرزند.
- حذف منطقی فرزندان.
- ثبت اطلاعات ممیزی فرزندان.
- محدودسازی تعداد رکوردهای وابسته.
- QuerySet سفارشی برای Inlineها.

### ۹.۶. Changelist Enhancements

- Custom Pagination
- Custom Ordering
- Multi-field Search
- Status Filters
- Custom List Display
- Read-only Audit Fields
- Autocomplete
- Relationship Loading Optimization

### ۹.۷. Custom Widgets

- `BooleanRadioSelect`
- `BooleanSelect`
- `BooleanSelect_IsDeleted`

### ۹.۸. Admin Override

سفارشی‌سازی ترتیب نمایش اپلیکیشن‌ها و مدل‌ها در Sidebar با حفظ منطق دسترسی‌های Django.

### ۹.۹. تاریخچه تغییرات

استفاده از Django Admin Log و `django-old-new-history` برای پشتیبانی از ثبت و مشاهده سوابق تغییرات.

## ۱۰. داشبورد اختصاصی

صفحه Index پنل مدیریت توسعه داده شده و شامل آمار فعالیت‌ها، کارت‌های مدل‌ها و نمودارهای کوچک است.

Template Utilities:

- `model_count`
- `model_recent_changes`
- `model_today_changes`
- `model_last_activity`
- `model_daily_activity_persian_week`
- `top_contributors`
- `chart_polyline_points`
- `persian_last_activity`

نمودارهای فعالیت با استفاده از SVG تولید می‌شوند.

## ۱۱. سفارشی‌سازی Frontend و Templates

قالب‌های Django Admin در بخش‌های مختلف توسعه داده شده‌اند:

- Base Template
- Index / Dashboard
- Change Form
- Change List
- Results
- Sidebar
- Inline
- Pagination
- Search
- Filters
- Fieldsets
- Delete Confirmation
- Authentication Pages
- Password Management
- Widgets
- Error Pages

### استایل و رابط کاربری

- RTL Layout
- Persian Typography
- Light / Dark Theme
- Responsive CSS
- Custom Admin Navigation
- Custom Modal and Toast Components

فونت‌های استفاده‌شده:

- B Yekan
- Vazir
- IRANSans

## ۱۲. کامپوننت‌های JavaScript

| فایل | کاربرد |
|---|---|
| `ModalToast.js` | مدیریت Modal، Confirmation و Toast |
| `collapse.js` | باز و بسته کردن بخش‌ها |
| `collapse-inline.js` | مدیریت بخش‌های Inline |
| `HoverFocusDoubleClick.js` | تعامل با ردیف‌های جدول، Focus و Double Click |
| `ImproveSecurity.js` | محدودیت‌های سمت کاربر برای برخی میانبرهای مرورگر |
| `jDateTimeToday.js` | دریافت تاریخ جاری از Backend و مقداردهی فیلدهای تاریخ |

سایر قابلیت‌ها:

- jQuery Event Handling
- AJAX Communication
- Dynamic Form Interactions
- Custom UI Behaviors

برخی اسکریپت‌ها سراسری و برخی مخصوص صفحات یا اپلیکیشن‌های مشخص هستند.

محدودیت‌های اعمال‌شده در `ImproveSecurity.js` امنیت سمت سرور محسوب نمی‌شوند.

## ۱۳. API و یکپارچه‌سازی
<div dir="rtl" align="right">

Endpointهای اختصاصی برای موارد زیر در پروژه وجود دارند:

- دریافت جمله روز.
- دریافت اطلاعات سیستم و شرکت.
- دریافت لوگو و پیام‌های صفحه ورود.
- دریافت تاریخ جاری.
- دریافت تاریخ و زمان جاری.

Django Viewflow نیز به‌عنوان زیرساخت گردش کار در پروژه قرار دارد.
</div>

## ۱۴. مدیریت داده و اعتبارسنجی

### فیلدهای عمومی

- Title
- Code
- Order
- Status
- IsDeleted
- Creator
- LastModifier
- Creation Date
- Modification Date

### اعتبارسنجی‌ها

- Numeric Validation
- Fixed-length Numeric Validation
- Iranian National Code Validation
- Active Record Uniqueness
- Related Object Restrictions
- File Size Validation
- Model-level Validation

### مدیریت فایل

- Company Logos
- Letterheads
- Manager Signatures
- Personnel Photos
- Personnel Signatures

برای فایل‌های پشتیبانی‌شده، Signalهای مدیریت فایل نیز در نظر گرفته شده‌اند.

## ۱۵. عملکرد و بهینه‌سازی

اصول مورد توجه در توسعه:

- کاهش Queryهای غیرضروری.
- استفاده از `select_related` و `prefetch_related` در موارد مناسب.
- استفاده از فیلترهای بهینه ORM.
- استفاده از Index برای فیلدهای پرتکرار و جستجو.
- جلوگیری از N+1 Queries.
- استفاده از کلاس‌ها و ابزارهای مشترک.
- کنترل دسترسی و اعتبارسنجی در سمت سرور.

این موارد اصول و اهداف مهندسی پروژه هستند و میزان بهینه‌سازی هر اپلیکیشن باید جداگانه با تست و پروفایلینگ ارزیابی شود.

## ۱۶. امنیت

- استفاده از مکانیزم‌های امنیتی Django.
- اعتبارسنجی داده‌ها.
- کنترل مجوزهای کاربران.
- مدیریت امن فرم‌ها.
- CSRF Protection.
- جلوگیری از SQL Injection از طریق استفاده صحیح از ORM.
- رعایت اصول جلوگیری از XSS در خروجی‌های HTML.
- محدودیت‌های سمت کاربر صرفاً به‌عنوان لایه کمکی.

## ۱۷. وضعیت توسعه و نقشه راه

نسخه فعلی شامل اپلیکیشن‌های هسته تنظیمات، اطلاعات پایه، زیرساخت سازمانی و منابع انسانی است.

توسعه ماژول‌های مالی، حسابداری، خرید، انبار، حضور و غیاب، درخواست‌ها و گردش کارهای سازمانی در نقشه راه پروژه قرار دارد.

**توجه:** وجود یک کتابخانه یا زیرساخت در پروژه به معنی تکمیل تمام قابلیت‌های مرتبط با آن نیست.

---

## مجوز

Proprietary — Copyright (c) 2026 Reza Mezerji. All rights reserved.

See [LICENSE](LICENSE) for the full text.