"""All user-facing Persian (Farsi) strings for Onyx Freedom bot.

Keeping every string here makes the bot fully translatable/maintainable
and guarantees no hard-coded English text leaks into handlers.
"""
from __future__ import annotations

BOT_TITLE = "🔐 Onyx Freedom"

WELCOME = (
    "🔐 <b>به Onyx Freedom خوش آمدید</b>\n\n"
    "این ربات به‌صورت رایگان کانفیگ‌های V2Ray / VLESS در اختیار شما قرار می‌دهد.\n"
    "هر کاربر هر <b>{interval}</b> روز یک‌بار می‌تواند یک کانفیگ رایگان دریافت کند.\n\n"
    "❤️ برای حمایت از ربات، برای یک کودک کار غذا تهیه کنید.\n"
    "برای شروع، از دکمه‌های زیر استفاده کنید 👇"
)

HOME_MENU_TEXT = "🏠 <b>منوی اصلی Onyx Freedom</b>\n\nیکی از گزینه‌های زیر را انتخاب کنید:"

BTN_GET_CONFIG = "🎁 دریافت کانفیگ رایگان"
BTN_TIME_LEFT = "📅 زمان باقی مانده"
BTN_CHANNEL = "📢 کانال ما"
BTN_SUPPORT = "☎️ پشتیبانی"
BTN_ABOUT = "ℹ️ درباره ما"
BTN_BACK = "🔙 بازگشت"
BTN_JOIN_CHANNEL = "📢 عضویت در کانال"
BTN_CHECK_MEMBERSHIP = "✅ بررسی عضویت"
BTN_INVITE = "👥 لینک دعوت من"

# --- Membership gate ---
MUST_JOIN_CHANNEL = (
    "🚫 <b>عضویت الزامی</b>\n\n"
    "برای استفاده از ربات و دریافت کانفیگ رایگان، ابتدا باید در کانال ما عضو شوید.\n\n"
    "پس از عضویت، روی دکمه «✅ بررسی عضویت» بزنید."
)
NOT_MEMBER_YET = "❌ شما هنوز در کانال عضو نشده‌اید. لطفاً ابتدا عضو شوید سپس دوباره تلاش کنید."
MEMBERSHIP_CONFIRMED = "✅ عضویت شما تأیید شد! اکنون می‌توانید از ربات استفاده کنید."

# --- Onboarding survey ---
SURVEY_INTRO = "📝 پیش از دریافت اولین کانفیگ، لطفاً چند سؤال کوتاه را پاسخ دهید."
SURVEY_ASK_NAME = "👤 نام شما چیست؟"
SURVEY_ASK_DEVICE = "📱 از چه دستگاهی استفاده می‌کنید؟"
SURVEY_ASK_APP = "⚙️ از چه برنامه‌ای برای اتصال استفاده می‌کنید؟"
SURVEY_DONE = "✅ اطلاعات شما با موفقیت ذخیره شد. اکنون می‌توانید کانفیگ رایگان خود را دریافت کنید."

DEVICE_ANDROID = "Android"
DEVICE_IPHONE = "iPhone"
DEVICE_WINDOWS = "Windows"
DEVICE_MAC = "Mac"
DEVICE_LINUX = "Linux"

APP_V2RAYNG = "v2rayNG"
APP_NEKOBOX = "Nekobox"
APP_HIDDIFY = "Hiddify"
APP_STREISAND = "Streisand"
APP_SHADOWROCKET = "Shadowrocket"
APP_OTHER = "Other"

# --- Config distribution ---
NO_ACTIVE_CONFIG = (
    "😔 در حال حاضر هیچ کانفیگ فعالی موجود نیست.\n"
    "لطفاً بعداً دوباره تلاش کنید یا با پشتیبانی در تماس باشید."
)

CONFIG_DELIVERED = (
    "🎉 <b>کانفیگ رایگان شما آماده است!</b>\n\n"
    "<code>{config}</code>\n\n"
    "✅ این کانفیگ را در برنامه دلخواه خود وارد کنید.\n"
    "📅 کانفیگ بعدی شما تا <b>{interval}</b> روز دیگر قابل دریافت است."
)

BONUS_CONFIG_DELIVERED = (
    "🎁 <b>تبریک! کانفیگ پاداش رفرال شما</b>\n\n"
    "<code>{config}</code>\n\n"
    "این کانفیگ به‌خاطر دعوت موفق دوستان به شما اهدا شد. 🙌"
)

WAIT_MESSAGE = (
    "⏳ <b>شما این هفته کانفیگ خود را دریافت کرده‌اید.</b>\n\n"
    "زمان باقی‌مانده:\n\n{remaining}\n\n"
    "لطفاً بعداً دوباره مراجعه کنید 🌟"
)

# --- Static pages ---
ABOUT_TEXT_DEFAULT = (
    "ℹ️ <b>درباره Onyx Freedom</b>\n\n"
    "Onyx Freedom یک ربات ارائه‌دهنده کانفیگ رایگان V2Ray/VLESS است که با هدف دسترسی آزاد "
    "و امن به اینترنت برای همه کاربران راه‌اندازی شده است.\n\n"
    "تیم ما به‌صورت مداوم کانفیگ‌های جدید اضافه می‌کند."
)

SUPPORT_TEXT = "☎️ برای ارتباط با پشتیبانی روی لینک زیر بزنید:\n\n👉 @{support_username}"

CHANNEL_TEXT = "📢 برای عضویت در کانال رسمی ما روی لینک زیر بزنید:\n\n👉 {channel_link}"

INVITE_TEXT = (
    "👥 <b>لینک دعوت اختصاصی شما</b>\n\n"
    "{link}\n\n"
    "📊 تعداد دعوت‌های موفق: <b>{count}</b>\n"
    "🎁 هر <b>{needed}</b> دعوت موفق = یک کانفیگ پاداش رایگان!"
)

# --- Errors / generic ---
GENERIC_ERROR = "⚠️ خطایی رخ داد. لطفاً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید."
NOT_ADMIN = "🚫 شما دسترسی ادمین ندارید."
SURVEY_REQUIRED_FIRST = "📝 لطفاً ابتدا پرسشنامه کوتاه ورود را تکمیل کنید."

# --- Admin panel ---
ADMIN_PANEL_TITLE = "🛠️ <b>پنل مدیریت Onyx Freedom</b>\n\nیک گزینه را انتخاب کنید:"
BTN_ADD_CONFIG = "➕ افزودن کانفیگ"
BTN_REMOVE_CONFIG = "➖ حذف کانفیگ"
BTN_LIST_CONFIGS = "📋 لیست کانفیگ‌ها"
BTN_ACTIVATE = "✅ فعال کردن"
BTN_DEACTIVATE = "❌ غیرفعال کردن"
BTN_USER_COUNT = "👥 تعداد کاربران"
BTN_STATS = "📊 آمار"
BTN_BROADCAST = "📢 ارسال همگانی"
BTN_EXPORT_CSV = "📤 خروجی کاربران CSV"

ASK_CONFIG_TEXT = "✍️ لطفاً متن کانفیگ (vless:// یا vmess:// یا trojan:// یا reality://) را ارسال کنید:"
CONFIG_ADDED = "✅ کانفیگ با شناسه #{config_id} با موفقیت ذخیره شد."
CONFIG_INVALID = "❌ فرمت کانفیگ نامعتبر است. کانفیگ باید با vless:// ، vmess:// ، trojan:// یا reality:// شروع شود."

ASK_CONFIG_ID_REMOVE = "🔢 شناسه (ID) کانفیگی که می‌خواهید حذف کنید را ارسال کنید:"
ASK_CONFIG_ID_ACTIVATE = "🔢 شناسه (ID) کانفیگی که می‌خواهید فعال کنید را ارسال کنید:"
ASK_CONFIG_ID_DEACTIVATE = "🔢 شناسه (ID) کانفیگی که می‌خواهید غیرفعال کنید را ارسال کنید:"
CONFIG_NOT_FOUND = "❌ کانفیگی با این شناسه یافت نشد."
CONFIG_REMOVED = "🗑️ کانفیگ #{config_id} حذف شد."
CONFIG_ACTIVATED = "✅ کانفیگ #{config_id} فعال شد."
CONFIG_DEACTIVATED = "❌ کانفیگ #{config_id} غیرفعال شد."
INVALID_ID_FORMAT = "❌ لطفاً یک عدد معتبر ارسال کنید."

CONFIG_LIST_HEADER = "📋 <b>لیست کانفیگ‌ها</b>\n\n"
CONFIG_LIST_ROW = "#{id} | {status} | استفاده‌شده: {used} بار\n"
CONFIG_LIST_EMPTY = "📭 هنوز هیچ کانفیگی ثبت نشده است."
STATUS_ACTIVE = "✅ فعال"
STATUS_INACTIVE = "❌ غیرفعال"

USER_COUNT_TEXT = "👥 تعداد کل کاربران ربات: <b>{count}</b> نفر"

STATS_TEXT = (
    "📊 <b>آمار کلی ربات</b>\n\n"
    "👥 کاربران: <b>{users}</b>\n"
    "🗂️ کانفیگ‌های فعال: <b>{active_configs}</b>\n"
    "🗂️ کل کانفیگ‌ها: <b>{total_configs}</b>\n"
    "🎁 کل کانفیگ‌های ارسال‌شده: <b>{total_claims}</b>\n"
)

ASK_BROADCAST_TEXT = "📝 پیام همگانی خود را ارسال کنید (برای همه کاربران ارسال می‌شود):"
BROADCAST_STARTED = "📢 ارسال همگانی آغاز شد. لطفاً منتظر بمانید..."
BROADCAST_FINISHED = "✅ ارسال همگانی پایان یافت.\n\nموفق: {success}\nناموفق: {failure}"

CSV_EXPORT_CAPTION = "📤 خروجی کامل کاربران ربات"
CSV_EXPORT_EMPTY = "📭 هیچ کاربری برای خروجی گرفتن وجود ندارد."

ADMIN_ACTION_CANCELLED = "🚫 عملیات لغو شد."
BTN_CANCEL = "🚫 لغو عملیات"
