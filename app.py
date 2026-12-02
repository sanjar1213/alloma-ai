# -*- coding: utf-8 -*-
"""Alloma AI — demo veb-sayt backendi (FastAPI + Gemini, OpenAI yoki Claude API)."""
import asyncio
import json
import mimetypes
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from datetime import date
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from personas import PERSONAS, TOPIC3D_IDS, public_list, system_prompt

BASE = Path(__file__).parent
load_dotenv(BASE / ".env")


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


# ---------- AI provayder: Google Gemini (bepul tarif), OpenAI yoki Anthropic Claude ----------
GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "").strip()
ANTHROPIC_KEY = os.getenv("ANTHROPIC_API_KEY", "").strip()
# kalit adashib boshqa nom bilan yozilgan bo'lsa, ko'rinishidan aniqlaymiz (Gemini: AIza... yoki AQ...., Claude: sk-ant-...)
_GEMINI_PREFIX = ("AIza", "AQ.")
for _k in (OPENAI_KEY, ANTHROPIC_KEY):
    if _k.startswith(_GEMINI_PREFIX) and not GEMINI_KEY:
        GEMINI_KEY = _k
if OPENAI_KEY.startswith(_GEMINI_PREFIX):
    OPENAI_KEY = ""
if ANTHROPIC_KEY and not ANTHROPIC_KEY.startswith("sk-ant-"):
    if not OPENAI_KEY and not ANTHROPIC_KEY.startswith(_GEMINI_PREFIX):
        OPENAI_KEY = ANTHROPIC_KEY
    ANTHROPIC_KEY = ""
_KEYS = {"gemini": GEMINI_KEY, "openai": OPENAI_KEY, "anthropic": ANTHROPIC_KEY}
PROVIDER = os.getenv("PROVIDER", "").strip().lower()
if not _KEYS.get(PROVIDER):  # PROVIDER yozilmagan bo'lsa: kaliti bor birinchi provayder (Gemini birinchi — bepul)
    PROVIDER = next((p for p, k in _KEYS.items() if k), "mock")

# Bir nechta model vergul bilan yozilishi mumkin: birinchisining bepul limiti tugasa, keyingisiga o'tiladi.
DEFAULT_MODELS = {"gemini": "gemini-flash-lite-latest,gemini-3.5-flash-lite,gemini-flash-latest",
                  "openai": "gpt-4.1-mini", "anthropic": "claude-haiku-5-5"}


def _model_fits(m: str) -> bool:  # boshqa provayderning modeli adashib yozilmaganmi
    if PROVIDER == "gemini":
        return m.startswith(("gemini", "gemma"))
    if PROVIDER == "anthropic":
        return m.startswith("claude")
    return not m.startswith(("claude", "gemini", "gemma"))


MODELS = [m.strip() for m in os.getenv("MODEL", "").split(",") if m.strip() and _model_fits(m.strip())]
MODELS = MODELS or [m for m in DEFAULT_MODELS.get(PROVIDER, "").split(",") if m]
MODEL = MODELS[0] if MODELS else ""
# Fikrlash darajasi (gpt-5/o-seriya va Gemini uchun): minimal | low | medium. Gemini'da "low" — tez va tejamkor.
REASONING_EFFORT = os.getenv("REASONING_EFFORT", "low" if PROVIDER == "gemini" else "").strip()
# Tejamkor rejim: alloma tanlangan bo'lsa, mavzuni aniqlash uchun alohida AI so'rovi yuborilmaydi
ECONOMY = os.getenv("ECONOMY", "1" if PROVIDER == "gemini" else "0").strip() == "1"
LIMIT_PER_USER = _env_int("LIMIT_PER_USER", 500)    # bitta brauzerga jami savollar
LIMIT_PER_IP = _env_int("LIMIT_PER_IP", 2000)       # bitta IP manzilga jami savollar
LIMIT_PER_DAY = _env_int("LIMIT_PER_DAY", 5000)     # butun sayt uchun kunlik savollar (xarajat chegarasi)
RATE_PER_MIN = _env_int("RATE_PER_MIN", 12)         # bitta IP'dan daqiqasiga so'rovlar
MAX_TOKENS = _env_int("MAX_TOKENS", 1000)
LOG_QUESTIONS = os.getenv("LOG_QUESTIONS", "1").strip() != "0"
TRUST_PROXY = os.getenv("TRUST_PROXY", "0").strip() == "1"
MAX_HISTORY_CHARS = 12000
MOCK = PROVIDER == "mock"  # kalit bo'lmasa — sinov rejimi (API chaqirilmaydi)

GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/").strip()

# ---------- ElevenLabs agenti: bitta alloma (standart — Ibn Sino) bilan jonli ovozli suhbat ----------
EL_AGENT_ID = os.getenv("ELEVENLABS_AGENT_ID", "").strip()
EL_API_KEY = os.getenv("ELEVENLABS_API_KEY", "").strip()  # bo'lsa — yopiq agent, kalit faqat serverda turadi
VOICE_PERSONA = os.getenv("VOICE_PERSONA", "ibnsino").strip().lower()
if EL_AGENT_ID and not re.fullmatch(r"[A-Za-z0-9_-]{4,100}", EL_AGENT_ID):
    print("ELEVENLABS_AGENT_ID noto'g'ri yozilgan (masalan: agent_01abc...). Jonli ovozli suhbat o'chirildi.")
    EL_AGENT_ID = ""

# ---------- Simli agenti: jonli gapiradigan video avatar (yuz + ovoz + bilim Simli'da sozlanadi) ----------
SIMLI_API_KEY = os.getenv("SIMLI_API_KEY", "").strip()
SIMLI_AGENT_ID = os.getenv("SIMLI_AGENT_ID", "").strip()
if SIMLI_AGENT_ID and not re.fullmatch(r"[A-Za-z0-9-]{8,64}", SIMLI_AGENT_ID):
    print("SIMLI_AGENT_ID noto'g'ri yozilgan. Simli avatari o'chirildi.")
    SIMLI_AGENT_ID = ""
# 0 — Simli yuzi ko'rsatilmaydi: sahnada allomaning o'z portreti qoladi, Simli'dan faqat ovoz va javob olinadi.
# 1 — Simli videosi ko'rsatiladi (agentga allomaning o'z yuzi ulangandan keyin yoqing: tools/simli_face.py).
SIMLI_VIDEO = os.getenv("SIMLI_VIDEO", "0").strip() == "1"

# Jonli suhbat provayderi: ikkalasi sozlangan bo'lsa — Simli (LIVE_PROVIDER=elevenlabs bilan o'zgartiriladi)
_live = {"simli": bool(SIMLI_API_KEY and SIMLI_AGENT_ID), "elevenlabs": bool(EL_AGENT_ID)}
LIVE = os.getenv("LIVE_PROVIDER", "").strip().lower()
if not _live.get(LIVE):
    LIVE = next((k for k, on in _live.items() if on), "")
if LIVE and VOICE_PERSONA not in PERSONAS:
    print(f"VOICE_PERSONA='{VOICE_PERSONA}' allomalar ro'yxatida yo'q. Jonli suhbat o'chirildi.")
    LIVE = ""

client = None
if PROVIDER in ("openai", "gemini"):
    import openai

    if PROVIDER == "gemini":  # Gemini OpenAI bilan bir xil formatda ishlaydi
        # qayta urinishsiz: model band bo'lsa yoki limiti tugasa, kutib o'tirmasdan darhol keyingi modelga o'tamiz
        client = openai.AsyncOpenAI(api_key=GEMINI_KEY, base_url=GEMINI_BASE_URL, timeout=30.0, max_retries=0)
    else:
        client = openai.AsyncOpenAI(api_key=OPENAI_KEY, timeout=60.0, max_retries=2)
elif PROVIDER == "anthropic":
    import anthropic

    client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_KEY, timeout=60.0, max_retries=2)

_cooldown: dict[str, float] = {}             # limiti tugagan model -> qachongacha ishlatilmaydi
_unsupported: set[tuple[str, str]] = set()   # (model, parametr) — model qo'llamaydigan qo'shimcha parametrlar


async def llm(system: str, messages: list[dict], max_tokens: int, json_mode: bool = False) -> str:
    """Tanlangan provayderga so'rov yuboradi va javob matnini qaytaradi."""
    if PROVIDER == "anthropic":
        resp = await client.messages.create(model=MODEL, max_tokens=max_tokens, system=system, messages=messages)
        return "".join(b.text for b in resp.content if getattr(b, "type", "") == "text").strip()

    now = time.time()
    order = [m for m in MODELS if _cooldown.get(m, 0) <= now] or MODELS
    msgs = [{"role": "system", "content": system}, *messages]
    last_err: Exception | None = None
    for model in order:
        extra = {}
        if REASONING_EFFORT and (model, "reasoning_effort") not in _unsupported:
            extra["reasoning_effort"] = REASONING_EFFORT
        if json_mode and (model, "response_format") not in _unsupported:
            extra["response_format"] = {"type": "json_object"}
        # fikrlovchi modellarda yashirin fikrlash tokenlari ham shu chegaraga kiradi — zaxira qo'shamiz
        limit = max_tokens + (2000 if REASONING_EFFORT else 0)
        limit_kw = {"max_tokens": limit} if PROVIDER == "gemini" else {"max_completion_tokens": limit}
        while True:
            try:
                resp = await client.chat.completions.create(model=model, messages=msgs, **limit_kw, **extra)
                return (resp.choices[0].message.content or "").strip()
            except openai.BadRequestError as e:
                if not extra:
                    raise
                # model qo'shimcha parametrni qo'llamasligi mumkin: xatoda nomi tilga olinganini
                # (aniqlanmasa — hammasini) olib tashlab, qayta urinamiz
                for p in [p for p in extra if p in str(e)] or list(extra):
                    _unsupported.add((model, p))
                    extra.pop(p)
            except (openai.RateLimitError, openai.NotFoundError, openai.InternalServerError,
                    openai.APITimeoutError, openai.APIConnectionError) as e:
                s = str(e)
                if "insufficient_quota" in s:  # hisobda pul yo'q — boshqa model ham yordam bermaydi
                    raise
                last_err = e
                if isinstance(e, openai.NotFoundError):
                    wait, why = 86400, "topilmadi"
                elif isinstance(e, openai.RateLimitError):
                    daily = "PerDay" in s or "per day" in s.lower()
                    wait, why = (3600, "kunlik limit tugadi") if daily else (60, "daqiqalik limit tugadi")
                elif isinstance(e, openai.APIConnectionError):  # vaqt tugashi ham shu turga kiradi
                    wait, why = 120, "javob bermadi"
                else:
                    wait, why = 60, "band"
                _cooldown[model] = time.time() + wait
                print(f"'{model}' modeli hozir ishlamayapti ({why}), keyingi model sinab ko'riladi.")
                break
    raise last_err or RuntimeError("Ishlaydigan model topilmadi")


async def llm_stream(system: str, messages: list[dict], max_tokens: int):
    """llm() ning oqimli varianti: javob matnini bo'laklab beradi. Birinchi bo'lak kelmaguncha model band bo'lsa,
    keyingi modelga o'tiladi (llm() dagi kabi); javob boshlangandan keyin xato bo'lsa — to'xtaydi."""
    if PROVIDER == "anthropic":
        async with client.messages.stream(model=MODEL, max_tokens=max_tokens, system=system, messages=messages) as s:
            async for text in s.text_stream:
                yield text
        return

    now = time.time()
    order = [m for m in MODELS if _cooldown.get(m, 0) <= now] or MODELS
    msgs = [{"role": "system", "content": system}, *messages]
    last_err: Exception | None = None
    for model in order:
        extra = {}
        if REASONING_EFFORT and (model, "reasoning_effort") not in _unsupported:
            extra["reasoning_effort"] = REASONING_EFFORT
        limit = max_tokens + (2000 if REASONING_EFFORT else 0)
        limit_kw = {"max_tokens": limit} if PROVIDER == "gemini" else {"max_completion_tokens": limit}
        started = False
        while True:
            try:
                stream = await client.chat.completions.create(model=model, messages=msgs, stream=True, **limit_kw, **extra)
                async for ch in stream:
                    d = ch.choices[0].delta.content if ch.choices and ch.choices[0].delta else None
                    if d:
                        started = True
                        yield d
                return
            except openai.BadRequestError as e:
                if started or not extra:
                    raise
                for p in [p for p in extra if p in str(e)] or list(extra):
                    _unsupported.add((model, p))
                    extra.pop(p)
            except (openai.RateLimitError, openai.NotFoundError, openai.InternalServerError,
                    openai.APITimeoutError, openai.APIConnectionError) as e:
                s = str(e)
                if started or "insufficient_quota" in s:
                    raise
                last_err = e
                if isinstance(e, openai.NotFoundError):
                    wait, why = 86400, "topilmadi"
                elif isinstance(e, openai.RateLimitError):
                    daily = "PerDay" in s or "per day" in s.lower()
                    wait, why = (3600, "kunlik limit tugadi") if daily else (60, "daqiqalik limit tugadi")
                elif isinstance(e, openai.APIConnectionError):
                    wait, why = 120, "javob bermadi"
                else:
                    wait, why = 60, "band"
                _cooldown[model] = time.time() + wait
                print(f"'{model}' modeli hozir ishlamayapti ({why}), keyingi model sinab ko'riladi.")
                break
    raise last_err or RuntimeError("Ishlaydigan model topilmadi")


def _api_error(where: str, e: Exception):
    s = repr(e)
    if "insufficient_quota" in s or "credit balance" in s:
        print(f"{where}: AI hisobida mablag' yo'q! Bepul variant: Gemini kaliti (aistudio.google.com/apikey).")
    elif "RESOURCE_EXHAUSTED" in s or "RateLimitError" in s:
        print(f"{where}: bepul limit tugadi (daqiqalik yoki kunlik). Birozdan keyin yoki ertaga qayta urinib ko'ring.")
    elif "invalid_api_key" in s or "API_KEY_INVALID" in s or "authentication" in s.lower():
        print(f"{where}: API kalit noto'g'ri yoki o'chirilgan. .env faylini tekshiring.")
    elif "location is not supported" in s.lower() or "FAILED_PRECONDITION" in s:
        print(f"{where}: bu xizmat sizning hududingizda ishlamayapti (VPN yoki boshqa provayder kerak).")
    elif "model_not_found" in s or "does not exist" in s or "NotFoundError" in s:
        print(f"{where}: model topilmadi ({', '.join(MODELS)}). .env dagi MODEL qiymatini tekshiring.")
    print(f"{where}:", s[:500])

# ---------- ma'lumotlar bazasi (SQLite) ----------
DB_PATH = Path(os.getenv("USAGE_DB") or BASE / "usage.db")  # USAGE_DB — sinov uchun alohida baza (tests/ui_check.py)
_lock = threading.Lock()
_db = sqlite3.connect(DB_PATH, check_same_thread=False)
_db.execute("CREATE TABLE IF NOT EXISTS usage (key TEXT PRIMARY KEY, n INTEGER NOT NULL)")
_db.execute("CREATE TABLE IF NOT EXISTS log (ts REAL, user_id TEXT, persona TEXT, q TEXT)")
_db.execute("CREATE TABLE IF NOT EXISTS feedback (ts REAL, user_id TEXT, persona TEXT, value INTEGER, text TEXT)")
_db.commit()


def _count(key: str) -> int:
    row = _db.execute("SELECT n FROM usage WHERE key=?", (key,)).fetchone()
    return row[0] if row else 0


def _add(key: str, delta: int):
    _db.execute(
        "INSERT INTO usage(key, n) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET n = MAX(0, n + ?)",
        (key, max(0, delta), delta),
    )


def _reserve(user_id: str, ip: str) -> int:
    """Limitlarni tekshiradi va savolni oldindan band qiladi (bir vaqtdagi so'rovlar limitdan oshib ketmasligi uchun).
    Qolgan savollar sonini qaytaradi."""
    ukey, ikey, dkey = "u:" + user_id, "ip:" + ip, "d:" + date.today().isoformat()
    with _lock:
        used = _count(ukey)
        if used >= LIMIT_PER_USER:
            raise HTTPException(429, f"Savollar limiti tugadi ({LIMIT_PER_USER} ta).")
        if _count(ikey) >= LIMIT_PER_IP:
            raise HTTPException(429, "Bu tarmoqdan savollar limiti tugadi.")
        if _count(dkey) >= LIMIT_PER_DAY:
            raise HTTPException(429, "Bugungi umumiy savollar limiti tugadi. Ertaga qayta urinib ko'ring.")
        for k in (ukey, ikey, dkey):
            _add(k, 1)
        _db.commit()
        return max(0, LIMIT_PER_USER - used - 1)


def _release(user_id: str, ip: str):
    """Javob olinmasa, band qilingan savolni qaytaradi."""
    with _lock:
        for k in ("u:" + user_id, "ip:" + ip, "d:" + date.today().isoformat()):
            _add(k, -1)
        _db.commit()


def _log(user_id: str, persona: str, q: str):
    with _lock:
        _db.execute("INSERT INTO log VALUES(?,?,?,?)",
                    (time.time(), user_id, persona, q[:500] if LOG_QUESTIONS else ""))
        _db.commit()


# ---------- so'rovlar tezligini cheklash (xotirada) ----------
_hits: dict[str, deque] = defaultdict(deque)
_hits_lock = threading.Lock()


def _rate_limit(ip: str, per_min: int = RATE_PER_MIN):
    now = time.time()
    with _hits_lock:
        q = _hits[ip]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= per_min:
            raise HTTPException(429, "Juda tez so'rov yuboryapsiz. Bir daqiqadan keyin qayta urinib ko'ring.")
        q.append(now)
        if len(_hits) > 10000:  # xotira to'lib ketmasligi uchun
            for k in [k for k, v in _hits.items() if not v or now - v[-1] > 60]:
                del _hits[k]


def client_ip(request: Request) -> str:
    """Haqiqiy IP. Proksi sarlavhalariga faqat so'rov shu kompyuterdagi proksidan
    (cloudflared, nginx, Caddy) kelganda yoki TRUST_PROXY=1 bo'lganda ishoniladi."""
    direct = request.client.host if request.client else "?"
    if TRUST_PROXY or direct in ("127.0.0.1", "::1", "localhost"):
        h = request.headers
        for name in ("cf-connecting-ip", "x-real-ip"):
            if h.get(name):
                return h[name].strip()[:64]
        if h.get("x-forwarded-for"):
            # oxirgi manzil — bizning proksi ko'rgan manzil (oldingilarini klient o'zi yozishi mumkin)
            return h["x-forwarded-for"].split(",")[-1].strip()[:64]
    return direct


# ---------- alloma rasmlari va jonli videolari ----------
IMG_DIR = BASE / "static" / "personas"
IMG_EXTS = (".png", ".webp", ".jpg", ".jpeg")
VID_EXTS = (".mp4", ".webm")  # mp4 birinchi: hamma brauzerlarda (iPhone'da ham) ishlaydi
POSTER_EXTS = (".jpg", ".jpeg", ".png", ".webp")
mimetypes.add_type("video/mp4", ".mp4")  # Windows reyestri noto'g'ri tur bersa ham video ochilishi uchun
mimetypes.add_type("video/webm", ".webm")


def _media(name: str, exts: tuple) -> str | None:
    """static/personas/ dagi birinchi topilgan fayl manzili (?v= — fayl yangilansa, brauzer keshi yangilanadi)."""
    for ext in exts:
        f = IMG_DIR / (name + ext)
        try:
            if f.is_file():
                return f"/static/personas/{f.name}?v={int(f.stat().st_mtime)}"
        except OSError:  # fayl ayni paytda yozilayotgan/o'chirilayotgan bo'lsa
            pass
    return None


def persona_image(pid: str) -> dict:
    out = {"img": None, "photo": False}
    for ext in IMG_EXTS:
        if url := _media(pid, (ext,)):
            out = {"img": url, "photo": ext in (".jpg", ".jpeg")}  # jpg — foni bor rasm, chetlari so'ndiriladi
            break
    return out | {
        "idle": _media(pid + "_idle", VID_EXTS),        # jim turish halqasi (video rejimi uchun shart)
        "talk": _media(pid + "_talk", VID_EXTS),        # gapirish halqasi (bo'lmasa, idle ishlatiladi)
        "talk2": _media(pid + "_talk2", VID_EXTS),      # ikkinchi gapirish halqasi (navbat bilan almashadi)
        "think": _media(pid + "_think", VID_EXTS),      # javobni o'ylash halqasi
        "poster": _media(pid + "_poster", POSTER_EXTS),  # video yuklanguncha ko'rinadigan kadr
        "depth": _media(pid + "_depth", (".png",)),      # 3D portret uchun chuqurlik xaritasi (tools/make_depth.py)
        "mask": _media(pid + "_mask", (".png",)),        # jonli harakat niqobi: bosh (R) va ko'z ochig'i (G)
        "rig": _rig(pid),                                # bo'yin nuqtasi va nigoh siljishi (tools/make_depth.py)
    }


def _rig(pid: str) -> dict | None:
    f = IMG_DIR / f"{pid}_rig.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        pv, gz, fc = d["pivot"], d["gaze"], d.get("face") or []
        nums = lambda xs: all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in xs)  # noqa: E731
        if not (nums([*pv, *gz]) and len(pv) == len(gz) == 2):
            return None
        return {"pivot": pv, "gaze": gz} | ({"face": fc} if len(fc) == 3 and nums(fc) else {})
    except (OSError, ValueError, KeyError, TypeError):
        return None


# ---------- 3D kutubxona: siqilgan (gzip) holda beriladi ----------
VENDOR_DIR = BASE / "static" / "vendor"


def _gz(path: Path) -> Path | None:
    """vendor/*.js ning .gz nusxasi (yo'q yoki eskirgan bo'lsa, yangilanadi). Telefonga 4 barobar kam ma'lumot ketadi."""
    import gzip
    gz = path.with_name(path.name + ".gz")
    try:
        if not gz.is_file() or gz.stat().st_mtime < path.stat().st_mtime:
            tmp = gz.with_name(gz.name + ".tmp")
            tmp.write_bytes(gzip.compress(path.read_bytes(), 9))
            os.replace(tmp, gz)
        return gz
    except OSError:
        return None


def asset_url(name: str) -> str | None:
    f = VENDOR_DIR / name
    return f"/static/vendor/{name}?v={int(f.stat().st_mtime)}" if f.is_file() else None


# ---------- API ----------
app = FastAPI(title="Alloma AI")


class Msg(BaseModel):
    role: str = Field(pattern="^(user|assistant)$")
    content: str = Field(max_length=6000)


class ChatIn(BaseModel):
    user_id: str = Field(min_length=6, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    persona: str = Field(default="auto", max_length=32)
    history: list[Msg] = Field(default_factory=list, max_length=20)
    message: str = Field(min_length=1, max_length=2000)
    name: str = Field(default="", max_length=40)


@app.get("/api/personas")
def personas():
    items = [p | persona_image(p["id"]) for p in public_list()]
    return {"personas": items, "limit": LIMIT_PER_USER, "mock": MOCK, "log": LOG_QUESTIONS,
            "voice": VOICE_PERSONA if LIVE else None, "live": LIVE or None,
            "liveVideo": LIVE == "simli" and SIMLI_VIDEO, "v3d": asset_url("stage3d.min.js")}


@app.get("/static/vendor/{name}")
def vendor_js(name: str, request: Request):
    """vendor papkasidagi .js fayllar: brauzer qabul qilsa, oldindan siqilgan nusxasi beriladi."""
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.js", name) or not (VENDOR_DIR / name).is_file():
        raise HTTPException(404, "Topilmadi")
    f = VENDOR_DIR / name
    headers = {"Cache-Control": "public, max-age=604800", "Vary": "Accept-Encoding"}
    if "gzip" in request.headers.get("accept-encoding", "") and (gz := _gz(f)):
        return FileResponse(gz, media_type="text/javascript", headers=headers | {"Content-Encoding": "gzip"})
    return FileResponse(f, media_type="text/javascript", headers=headers)


@app.get("/api/usage/{user_id}")
def usage(user_id: str):
    with _lock:
        used = _count("u:" + user_id[:64])
    return {"used": used, "remaining": max(0, LIMIT_PER_USER - used)}


ROUTER_PROMPT = (
    "Sen savollarni tahlil qiluvchi yo'naltiruvchisan. O'quvchi savoli qaysi fanga tegishli ekanini aniqla "
    "va shu fanga asos solgan yoki eng katta hissa qo'shgan allomani quyidagi ro'yxatdan tanla.\n"
    + "\n".join(f"- {pid}: {p['name']} — {p['fields']}" for pid, p in PERSONAS.items())
    + "\nFaqat bitta qatorda JSON qaytar, boshqa hech narsa yozma: "
    '{"fan": "<fan nomi o\'zbekcha, 1-3 so\'z>", "alloma": "<id>", '
    '"mavzu": "<savol mavzusi o\'zbekcha, 1-3 so\'z, masalan: O\'simlik hujayrasi>", "belgi": "<mavzuga mos bitta emoji>"}\n'
    "Agar savol hech bir fanga mos kelmasa: alloma = farobiy, fan = Umumiy."
)

MAVZU_PROMPT = (
    "O'quvchi savolining mavzusini aniqla. Faqat bitta qatorda JSON qaytar: "
    '{"mavzu": "<o\'zbekcha, 1-3 so\'z>", "belgi": "<mavzuga mos bitta emoji>"}'
)

# Sinov rejimi uchun kalit so'zlar (so'z boshidan qidiriladi: "son" endi "inson" ichida topilmaydi)
MOCK_RULES = [
    ("ibnsino", "Tibbiyot", ["yurak", "qon", "kasal", "tana", "hujayra", "sog'liq", "tib", "biolog", "vitamin", "immunitet"]),
    ("ulugbek", "Astronomiya", ["yulduz", "sayyora", "quyosh", "oy ", "oy?", "koinot", "fazo", "astronom", "rasadxona"]),
    ("beruniy", "Geografiya", ["yer ", "yerning", "materik", "geograf", "xarita", "tarix", "tosh", "fasl"]),
    ("nyuton", "Fizika", ["kuch", "tezlik", "harakat", "tortish", "fizik", "yorug'lik", "energiya", "olma", "kamalak"]),
    ("mendeleyev", "Kimyo", ["kimyo", "element", "atom", "modda", "reaksiya", "kislota", "molekula", "davriy"]),
    ("termiziy", "Hadis ilmi", ["hadis", "isnod", "roviy", "muhaddis"]),
    ("navoiy", "Adabiyot", ["she'r", "adabiyot", "g'azal", "doston", "insho", "xamsa"]),
    ("koshgariy", "Tilshunoslik", ["so'z", "til ", "tilshunos", "lug'at", "sheva", "grammatika", "turkiy"]),
    ("farobiy", "Falsafa", ["falsafa", "mantiq", "axloq", "musiqa", "baxt", "adolat"]),
    ("xorazmiy", "Matematika", ["algebra", "tenglama", "son ", "sonlar", "hisob", "matemat", "algoritm", "dastur", "x +"]),
]


def _has_word(text: str, w: str) -> bool:
    return re.search(r"(?<![\w'])" + re.escape(w), text) is not None


def _mock_topic(question: str) -> str:
    words = question.strip(" ?!.").split()
    return " ".join(words[:3]).capitalize()[:40] if words else "Umumiy"


def _emoji(value, default: str) -> str:
    s = str(value or "").strip()
    if not s:
        return default
    s = s.split()[0]
    return s[:8] if not s[0].isalnum() else default  # matn emas, emoji bo'lishi kerak


def _subject(pid: str) -> str:
    return PERSONAS[pid]["subject"].split(",")[0].strip()


async def _json_call(system: str, question: str) -> tuple[dict, str]:
    text = await llm(system, [{"role": "user", "content": question}], 150, json_mode=True)
    try:
        data = json.loads(text[text.index("{"): text.rindex("}") + 1])
        return (data if isinstance(data, dict) else {}), text
    except Exception:
        return {}, text


async def analyze(question: str, fixed: str | None = None) -> dict:
    """Savolni tahlil qiladi: {alloma, fan, mavzu, belgi}. fixed berilsa, alloma o'zgarmaydi."""
    if MOCK:
        q = question.lower() + " "
        pid, fan = "farobiy", "Umumiy"
        for p_, f_, words in MOCK_RULES:
            if any(_has_word(q, w) for w in words):
                pid, fan = p_, f_
                break
        if fixed:
            pid, fan = fixed, _subject(fixed)
        return {"alloma": pid, "fan": fan, "mavzu": _mock_topic(question), "belgi": PERSONAS[pid]["emoji"]}
    if fixed and ECONOMY:  # bepul limitni tejash: mavzu uchun alohida so'rov yo'q, sahnadagi mavzu o'zgarmaydi
        return {"alloma": fixed, "fan": _subject(fixed), "mavzu": "", "belgi": ""}
    if fixed:
        data, _ = await _json_call(MAVZU_PROMPT, question)
        pid, fan = fixed, _subject(fixed)
    else:
        data, text = await _json_call(ROUTER_PROMPT, question)
        pid = str(data.get("alloma", "")).strip().lower()
        if pid not in PERSONAS:
            pid = next((k for k in PERSONAS if k in text.lower()), "farobiy")
        fan = str(data.get("fan", "")).strip()[:40] or "Umumiy"
    mavzu = str(data.get("mavzu", "")).strip()[:40] or _mock_topic(question)
    return {"alloma": pid, "fan": fan, "mavzu": mavzu, "belgi": _emoji(data.get("belgi"), PERSONAS[pid]["emoji"])}


# AI javob oxiriga [3D: yurak] kabi belgi qo'yadi (personas.TOPIC3D_RULE): u matndan olinadi va alohida qaytariladi
_MARK3D = re.compile(r"[ \t]*[*_~`]*\[\s*3D\s*:\s*([^\]\n]{0,40}?)\s*\][*_~`]*", re.I)


def extract_model(text: str) -> tuple[str, str | None]:
    """Javobdagi barcha [3D: …] belgilarini olib tashlaydi; ro'yxatdagi birinchi to'g'ri model id'sini qaytaradi."""
    found: list[str] = []

    def drop(m: re.Match) -> str:
        mid = re.sub(r"[ʻʼ'’‘`]", "", m.group(1).strip().lower())
        mid = re.sub(r"\s+", "_", mid)
        if mid in TOPIC3D_IDS:
            found.append(mid)
        return ""

    out = _MARK3D.sub(drop, text)
    out = re.sub(r"[ \t]+\n", "\n", out)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    return out, (found[0] if found else None)


def clean_history(items: list[Msg]) -> list[dict]:
    """Klient yuborgan tarixni tozalaydi: ketma-ket bir xil rollarni birlashtiradi,
    user bilan boshlanib assistant bilan tugashini ta'minlaydi va umumiy hajmni cheklaydi."""
    out: list[dict] = []
    for m in items[-10:]:
        c = m.content.strip()
        if not c:
            continue
        if out and out[-1]["role"] == m.role:
            out[-1]["content"] += "\n\n" + c
        else:
            out.append({"role": m.role, "content": c})
    total = sum(len(m["content"]) for m in out)
    while out and (out[0]["role"] != "user" or total > MAX_HISTORY_CHARS):
        total -= len(out.pop(0)["content"])
    while out and out[-1]["role"] != "assistant":  # keyingi xabar user bo'lgani uchun
        out.pop()
    return out


def _mock_reply(persona: str, name: str, info: dict) -> str:
    p = PERSONAS[persona]
    return (
        f"Albatta{', ' + name if name else ''}!\n"
        f"Bu SINOV REJIMI javobi — men {p['name']} uslubida shunday tuzilgan javob beraman:\n"
        f"1. **Asosiy g'oya** – mavzuning qisqa tushuntirishi.\n"
        f"2. **Muhim qism** – hayotiy misol bilan izoh.\n"
        f"3. **Xulosa** – eslab qolish uchun qisqa qoida.\n"
        f"Haqiqiy javob olish uchun .env fayliga GEMINI_API_KEY ni yozing.\n"
        f"Yana qaysi mavzuni o'rganamiz?"
    )


async def _prepare(body: "ChatIn"):
    """Savolni tahlil qiladi: (routed, info, persona, name, messages)."""
    routed = body.persona not in PERSONAS  # "auto" yoki noma'lum — tahlil qilinadi
    try:
        info = await analyze(body.message, None if routed else body.persona)
    except Exception as e:
        _api_error("Tahlil xatosi", e)
        pid = "farobiy" if routed else body.persona
        info = {"alloma": pid, "fan": "Umumiy", "mavzu": _mock_topic(body.message), "belgi": PERSONAS[pid]["emoji"]}
    name = "".join(ch for ch in body.name if ch.isalpha() or ch in " '-ʻʼ").strip()[:30]
    messages = clean_history(body.history) + [{"role": "user", "content": body.message}]
    return routed, info, info["alloma"], name, messages


@app.post("/api/chat")
async def chat(body: ChatIn, request: Request):
    ip = client_ip(request)
    _rate_limit(ip)
    remaining = await asyncio.to_thread(_reserve, body.user_id, ip)

    try:
        routed, info, persona, name, messages = await _prepare(body)
        if MOCK:
            reply = _mock_reply(persona, name, info)
        else:
            try:
                reply = await llm(system_prompt(persona, name), messages, MAX_TOKENS)
            except Exception as e:  # API xatosi
                _api_error("AI API xatosi", e)
                raise HTTPException(502, "AI hozircha javob bera olmadi. Birozdan keyin qayta urinib ko'ring.")
            if not reply:
                raise HTTPException(502, "AI bo'sh javob qaytardi. Savolni boshqacharoq yozib ko'ring.")
    except BaseException:
        await asyncio.to_thread(_release, body.user_id, ip)
        raise

    reply, model = extract_model(reply)  # 3D belgisi matndan olinadi (chatga, nusxaga va tarixga chiqmaydi)
    await asyncio.to_thread(_log, body.user_id, persona, body.message)
    return {"persona": persona, "fan": info["fan"], "mavzu": info["mavzu"], "belgi": info["belgi"],
            "routed": routed, "reply": reply, "model": model, "remaining": remaining}


@app.post("/api/chat/stream")
async def chat_stream(body: ChatIn, request: Request):
    """Javob oqim bo'lib keladi — AI yozgan zahoti so'zma-so'z ko'rinadi (to'liq javobni kutish shart emas).
    Har qator — JSON: {"t":"meta",...} (alloma aniqlangan), {"t":"delta","d":"..."} (matn bo'lagi),
    {"t":"done",...,"reply","model","remaining"} yoki {"t":"error","detail"}."""
    ip = client_ip(request)
    _rate_limit(ip)
    remaining = await asyncio.to_thread(_reserve, body.user_id, ip)
    try:
        routed, info, persona, name, messages = await _prepare(body)
    except BaseException:
        await asyncio.to_thread(_release, body.user_id, ip)
        raise
    meta = {"persona": persona, "fan": info["fan"], "mavzu": info["mavzu"], "belgi": info["belgi"], "routed": routed}

    async def gen():
        line = lambda o: (json.dumps(o, ensure_ascii=False) + "\n").encode("utf-8")
        yield line({"t": "meta", **meta})
        parts, ok = [], False
        try:
            if MOCK:
                for w in re.split(r"(\s+)", _mock_reply(persona, name, info)):
                    parts.append(w)
                    yield line({"t": "delta", "d": w})
                    await asyncio.sleep(0.02)
            else:
                async for d in llm_stream(system_prompt(persona, name), messages, MAX_TOKENS):
                    parts.append(d)
                    yield line({"t": "delta", "d": d})
            reply, model = extract_model("".join(parts))
            if not reply:
                raise RuntimeError("AI bo'sh javob qaytardi")
            ok = True
            await asyncio.to_thread(_log, body.user_id, persona, body.message)
            yield line({"t": "done", **meta, "reply": reply, "model": model, "remaining": remaining})
        except Exception as e:
            _api_error("AI API xatosi (oqim)", e)
            yield line({"t": "error", "detail": "AI hozircha javob bera olmadi. Birozdan keyin qayta urinib ko'ring."})
        finally:
            if not ok:  # javob chiqmadi (xato yoki foydalanuvchi sahifani yopdi) — savol limitga qaytariladi
                await asyncio.to_thread(_release, body.user_id, ip)

    return StreamingResponse(gen(), media_type="application/x-ndjson",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


class VoiceIn(BaseModel):
    user_id: str = Field(min_length=6, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")


def _el_token() -> str:
    """Yopiq agent uchun bir martalik suhbat tokeni (WebRTC). API kalit brauzerga hech qachon berilmaydi."""
    url = ("https://api.elevenlabs.io/v1/convai/conversation/token?"
           + urllib.parse.urlencode({"agent_id": EL_AGENT_ID}))
    req = urllib.request.Request(url, headers={"xi-api-key": EL_API_KEY, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        token = json.loads(r.read().decode("utf-8")).get("token")
    if not token:
        raise RuntimeError("ElevenLabs javobida token yo'q")
    return token


def _el_error(e: Exception):
    if isinstance(e, urllib.error.HTTPError):
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        why = {401: "API kalit noto'g'ri yoki o'chirilgan (ELEVENLABS_API_KEY)",
               403: "kalitda agentlar uchun ruxsat yo'q yoki tarif bunga yetmaydi",
               404: "agent topilmadi (ELEVENLABS_AGENT_ID ni tekshiring)",
               429: "ElevenLabs limiti tugadi yoki bir vaqtdagi suhbatlar soni to'ldi"}.get(e.code, "xatolik")
        if "missing_permissions" in body or "missing the permission" in body:
            why = ("API kalitga agentlar uchun ruxsat berilmagan: elevenlabs.io -> Developers -> API Keys -> "
                   "kalitni tahrirlang va ElevenAgents (Conversational AI) uchun Write ruxsatini yoqing")
        print(f"ElevenLabs: {why}. HTTP {e.code}: {body}")
    else:
        print("ElevenLabs bilan aloqa xatosi:", repr(e)[:300])


SIMLI_BASE = "https://api.simli.ai"


def _simli_call(method: str, path: str, body: dict | None = None, headers: dict | None = None,
                with_key: bool = True) -> dict:
    h = {"Accept": "application/json", **(headers or {})}
    if with_key:
        h["x-simli-api-key"] = SIMLI_API_KEY
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(SIMLI_BASE + path, data=data, method=method, headers=h)
    with urllib.request.urlopen(req, timeout=25) as r:
        out = json.loads(r.read().decode("utf-8") or "{}")
    return out if isinstance(out, dict) else {}


def _simli_start() -> dict:
    """Simli'da saqlangan agent uchun sessiya ochadi va video xona manzilini qaytaradi.
    API kalit faqat serverda ishlatiladi; brauzer faqat shu bitta sessiya xonasining manzilini oladi."""
    tok = _simli_call("POST", "/auto/token",
                      {"expiryStamp": int(time.time()) + 300, "createTranscript": False}).get("session_token")
    if not tok:
        raise RuntimeError("Simli javobida session_token yo'q")
    aid = urllib.parse.quote(SIMLI_AGENT_ID, safe="")
    try:
        d = _simli_call("GET", f"/auto/start/{aid}", headers={"session-token": tok}, with_key=False)
    except urllib.error.HTTPError as e:
        if e.code not in (404, 405, 422):
            raise
        d = _simli_call("GET", f"/auto/start/{aid}/{urllib.parse.quote(tok, safe='')}", with_key=False)
    room = str(d.get("roomUrl") or "")
    if not room.startswith("https://"):
        raise RuntimeError(f"Simli javobida roomUrl yo'q (maydonlar: {sorted(d)[:8]})")
    return {"roomUrl": room}


def _simli_error(e: Exception):
    if isinstance(e, urllib.error.HTTPError):
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")[:300]
        except Exception:
            pass
        why = {401: "API kalit noto'g'ri (SIMLI_API_KEY)",
               402: "Simli daqiqalari tugagan yoki to'lov ma'lumoti kerak",
               403: "ruxsat yo'q: agent yoki yuz boshqa hisobniki, yoki daqiqalar tugagan",
               404: "agent topilmadi (SIMLI_AGENT_ID — yuz ID'si emas, agent ID'si bo'lishi kerak)",
               429: "bir vaqtdagi sessiyalar soni to'ldi (bepul tarifda faqat 1 ta) yoki limit"}.get(e.code, "xatolik")
        print(f"Simli: {why}. HTTP {e.code}: {body}")
    else:
        print("Simli bilan aloqa xatosi:", repr(e)[:300])


@app.post("/api/voice/session")
async def voice_session(body: VoiceIn, request: Request):
    """Jonli suhbatni boshlash. Simli: video xona manzili; ElevenLabs: token (yopiq agent) yoki agent ID (ochiq).
    Har bir suhbat bitta savol sifatida limitdan yechiladi."""
    if not LIVE:
        raise HTTPException(404, "Jonli suhbat sozlanmagan.")
    ip = client_ip(request)
    _rate_limit("voice:" + ip, per_min=6)
    remaining = await asyncio.to_thread(_reserve, body.user_id, ip)
    try:
        if LIVE == "simli":
            out = {"provider": "simli"} | await asyncio.to_thread(_simli_start)
        elif EL_API_KEY:
            out = {"provider": "elevenlabs", "conversationToken": await asyncio.to_thread(_el_token)}
        else:  # ochiq agent: ElevenLabs sozlamalarida sayt manzili ruxsat etilganlar ro'yxatida bo'lishi kerak
            out = {"provider": "elevenlabs", "agentId": EL_AGENT_ID}
    except Exception as e:
        await asyncio.to_thread(_release, body.user_id, ip)
        (_simli_error if LIVE == "simli" else _el_error)(e)
        raise HTTPException(502, "Jonli suhbatni boshlab bo'lmadi. Birozdan keyin qayta urinib ko'ring.")
    await asyncio.to_thread(_log, body.user_id, VOICE_PERSONA, f"[jonli suhbat: {LIVE}]")
    return out | {"persona": VOICE_PERSONA, "remaining": remaining}


class FeedbackIn(BaseModel):
    user_id: str = Field(min_length=6, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    persona: str = Field(max_length=32)
    value: int = Field(ge=-1, le=1)
    text: str = Field(default="", max_length=8000)


@app.post("/api/feedback")
def feedback(body: FeedbackIn, request: Request):
    _rate_limit("fb:" + client_ip(request), per_min=20)
    if body.persona not in PERSONAS:
        raise HTTPException(400, "Noma'lum alloma.")
    with _lock:
        _db.execute("INSERT INTO feedback VALUES(?,?,?,?,?)",
                    (time.time(), body.user_id, body.persona, body.value, body.text[:2000]))
        _db.commit()
    return {"ok": True}


@app.get("/api/stats")
def stats():
    """Demo uchun oddiy statistika (faqat umumiy sonlar, shaxsiy ma'lumot yo'q)."""
    with _lock:
        total = _db.execute("SELECT COUNT(*) FROM log").fetchone()[0]
        users = _db.execute("SELECT COUNT(DISTINCT user_id) FROM log").fetchone()[0]
        by = dict(_db.execute("SELECT persona, COUNT(*) FROM log GROUP BY persona").fetchall())
        likes = _db.execute("SELECT COALESCE(SUM(value=1),0), COALESCE(SUM(value=-1),0) FROM feedback").fetchone()
    return {"savollar": total, "foydalanuvchilar": users, "allomalar_boyicha": by,
            "yoqdi": likes[0], "yoqmadi": likes[1]}


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html", headers={"Cache-Control": "no-cache"})


if __name__ == "__main__":
    import uvicorn

    print("Rejim:", "SINOV (kalitsiz)" if MOCK else f"ISHCHI ({PROVIDER}: {', '.join(MODELS)})")
    if LIVE == "simli":
        print(f"Jonli suhbat: {PERSONAS[VOICE_PERSONA]['name']} — Simli agenti (agent {SIMLI_AGENT_ID[:8]}..., "
              f"{'Simli videosi ko`rsatiladi' if SIMLI_VIDEO else 'sahnada allomaning o`z portreti'})")
    elif LIVE == "elevenlabs":
        print(f"Jonli ovoz: {PERSONAS[VOICE_PERSONA]['name']} — ElevenLabs agenti "
              f"({'yopiq, token server orqali' if EL_API_KEY else 'ochiq agent'})")
    uvicorn.run(app, host=os.getenv("HOST", "0.0.0.0"), port=_env_int("PORT", 8000),
                proxy_headers=False)
