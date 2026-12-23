"""App-க்குள் இருந்தே key சேமித்து connect. Key-ஐ screen-க்கு ஒருபோதும் திருப்பி அனுப்பாது."""
import base64, json
import ai, startup
import angel as N
import kite as K

FIELDS = dict(gemini=("api_key",), angel=N.FIELDS, kite=("api_key", "api_secret"))


def load(kind):
    try:
        return json.loads((K.DIR / f"{kind}.json").read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def saved(kind):
    if kind == "gemini":
        return bool(ai.key())
    d = load(kind)
    return all(d.get(f) for f in FIELDS[kind])


def status():
    ok = dict(gemini=ai.state == "OK", angel=bool(N.session["jwt"]), kite=bool(K.client))
    return {k: "✅ connect ஆச்சு" if ok[k] else "💾 key இருக்கு, connect ஆகலை" if saved(k) else "✖ key இல்லை"
            for k in FIELDS}


def save(kind, values):
    """காலியாக விட்ட box-க்கு பழைய value இருக்கும். பிரச்சனை என்றால் அதன் விளக்கம்."""
    new = {f: str(values.get(f, "")).strip()[:200] for f in FIELDS[kind]}
    data = {f: new[f] or load(kind).get(f, "") for f in FIELDS[kind]}
    if kind == "angel" and new["totp_secret"]:
        s = data["totp_secret"] = new["totp_secret"].replace(" ", "").upper()
        try:
            base64.b32decode(s + "=" * (-len(s) % 8))
            assert len(s) >= 16
        except Exception:
            return "TOTP secret தப்பு. 6 இலக்க code இல்லை; QR கீழே உள்ள நீள எழுத்து (A-Z, 2-7)."
    if kind == "gemini":
        if not new["api_key"] and not ai.key():
            return "Key போடு."
    elif not all(data.values()):
        return "எல்லா box-ஐயும் நிரப்பு."
    K.DIR.mkdir(parents=True, exist_ok=True)
    if kind == "gemini":
        if new["api_key"]:
            (startup.FILE.parent / "gemini.txt").write_text(new["api_key"], encoding="utf-8")
        ai.chat("hi", "machan", [], ("calm", ""))           # உடனே test
        return "Gemini connect ஆச்சு." if ai.state == "OK" else f"Gemini: {ai.state}"
    (K.DIR / f"{kind}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    K._cache.clear()
    if kind == "angel":
        N.session["jwt"] = None
        try:
            N.login(data)                                   # ஒரே ஒரு முயற்சி (account lock ஆகாமல்)
        except Exception as ex:
            return f"Angel fail: {str(ex)[:80]}"
        return "Angel One connect ஆச்சு."
    K.client = None
    K.SESSION.unlink(missing_ok=True)
    return ""                                               # Kite: அடுத்து browser login
