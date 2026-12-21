import random, string

UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36"

def _hdr(extra=None):
    h = {
        "User-Agent": UA,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-IN,en;q=0.9",
        "Origin": "https://www.google.com",
        "Referer": "https://www.google.com/",
    }
    if extra:
        h.update(extra)
    return h

def _dummy_body():
    return random.choice([
        "Your OTP is {code}. Valid for 10 minutes. Do not share.",
        "Verification code: {code}. Expires in 5 min.",
        "Your login code is {code}. Never share this.",
        "Security code {code}. Valid once.",
        "{code} is your verification code.",
    ]).format(code="".join(random.choices(string.digits, k=6)))

# ─────────────────────────────────────────────────────────────
# Each API is a dict:
#   name    : label for logs
#   build   : fn(number, message) -> (url, method, kwargs)
#   expect  : fn(response) -> bool  (success check)
# ─────────────────────────────────────────────────────────────

APIS = []

# 1) Fast2SMS — Indian, transactional route
def _fast2sms(num, msg):
    import os
    key = os.environ.get("FAST2SMS_KEY", "")
    return (
        "https://www.fast2sms.com/dev/bulkV2",
        "POST",
        {
            "headers": {"authorization": key, "Content-Type": "application/json"},
            "json": {"route": "q", "message": msg, "flash": 0, "numbers": num.lstrip("+")},
        },
    )
APIS.append({"name": "fast2sms", "build": _fast2sms, "expect": lambda r: r.status_code in (200, 201)})

# 2) 2Factor — OTP API, common in India
def _twofactor(num, msg):
    import os
    key = os.environ.get("TWOFACTOR_KEY", "")
    otp = "".join(random.choices(string.digits, k=6))
    return (
        f"https://2factor.in/API/V1/{key}/SMS/{num.lstrip('+')}/{otp}",
        "GET",
        {"headers": _hdr()},
    )
APIS.append({"name": "2factor", "build": _twofactor, "expect": lambda r: r.status_code in (200, 201)})

# 3) MSG91 — Indian aggregator
def _msg91(num, msg):
    import os
    key = os.environ.get("MSG91_KEY", "")
    return (
        "https://api.msg91.com/api/v5/flow/",
        "POST",
        {
            "headers": {"authkey": key, "Content-Type": "application/json"},
            "json": {
                "sender": os.environ.get("MSG91_SENDER", "MSGIND"),
                "mobiles": num.lstrip("+"),
                "flow_id": os.environ.get("MSG91_FLOW", ""),
                "message": msg,
            },
        },
    )
APIS.append({"name": "msg91", "build": _msg91, "expect": lambda r: r.status_code == 200})

# 4) Textlocal India
def _textlocal(num, msg):
    import os
    key = os.environ.get("TEXTLOCAL_KEY", "")
    return (
        "https://api.textlocal.in/send/",
        "POST",
        {
            "data": {
                "apikey": key,
                "numbers": num.lstrip("+"),
                "message": msg,
                "sender": os.environ.get("TEXTLOCAL_SENDER", "TXTLCL"),
            }
        },
    )
APIS.append({"name": "textlocal", "build": _textlocal, "expect": lambda r: r.status_code == 200})

# 5) BulkSMS India
def _bulksms(num, msg):
    import os
    key = os.environ.get("BULKSMS_KEY", "")
    if not key: return (None, None, None)
    user, pwd = key.split(":", 1)
    return (
        "https://bulksms.vsms.net/eapi/submission/send_sms/2/2.0",
        "POST",
        {
            "data": {
                "username": user, "password": pwd,
                "message": msg, "msisdn": num.lstrip("+"),
            }
        },
    )
APIS.append({"name": "bulksms", "build": _bulksms, "expect": lambda r: r.status_code == 200})

# 6) Cliqo — India
def _cliqo(num, msg):
    import os
    key = os.environ.get("CLIQO_KEY", "")
    return (
        "https://cliqo.in/api/v1/send",
        "POST",
        {"headers": {"X-API-Key": key, "Content-Type": "application/json"},
         "json": {"to": num, "text": msg}},
    )
APIS.append({"name": "cliqo", "build": _cliqo, "expect": lambda r: r.status_code in (200, 201)})

# 7) Wati — Indian WhatsApp/SMS gateway
def _wati(num, msg):
    import os
    key = os.environ.get("WATI_TOKEN", "")
    return (
        "https://live-server-119425.wati.io/api/v1/sendSessionMessage/" + num.lstrip("+"),
        "POST",
        {
            "headers": {"Authorization": f"Bearer {key}"},
            "data": {"messageText": msg},
        },
    )
APIS.append({"name": "wati", "build": _wati, "expect": lambda r: r.status_code in (200, 201)})

# 8) Karia — India SMS
def _karia(num, msg):
    import os
    key = os.environ.get("KARIA_KEY", "")
    return (
        "https://api.karia.in/v1/sms/send",
        "POST",
        {
            "headers": {"Authorization": key, "Content-Type": "application/json"},
            "json": {"mobile": num.lstrip("+"), "message": msg},
        },
    )
APIS.append({"name": "karia", "build": _karia, "expect": lambda r: r.status_code in (200, 201)})

# 9) Neodove — India
def _neodove(num, msg):
    import os
    key = os.environ.get("NEODOVE_KEY", "")
    return (
        "https://api.neodove.com/in/engage/v1/whatsapp/send",
        "POST",
        {
            "headers": {"Authorization": f"Bearer {key}"},
            "json": {"phone": num.lstrip("+"), "content": msg},
        },
    )
APIS.append({"name": "neodove", "build": _neodove, "expect": lambda r: r.status_code in (200, 201)})

# 10) SmsChef — India
def _smschef(num, msg):
    import os
    key = os.environ.get("SMSCHEF_KEY", "")
    return (
        "https://api.smschef.com/send",
        "POST",
        {"headers": {"apikey": key}, "data": {"to": num, "msg": msg}},
    )
APIS.append({"name": "smschef", "build": _smschef, "expect": lambda r: r.status_code == 200})
