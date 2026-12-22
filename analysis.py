"""5 நிமிட candle-ல் trend / momentum / level அலசல். Indication மட்டும்."""
def advice(b, day):
    today, old = b[b.index.date == day], b[b.index.date < day]
    if len(today) < 2 or old.empty or len(b) < 22:
        return None
    c, price = b.Close, float(today.Close.iloc[-1])
    fast, slow = c.ewm(span=9, adjust=False).mean().iloc[-1], c.ewm(span=21, adjust=False).mean().iloc[-1]
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean().iloc[-1]
    down = (-d.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean().iloc[-1]
    rsi = 100 * up / (up + down) if up + down else 50.0
    prev = old[old.index.date == old.index.date[-1]]
    pivot = (prev.High.max() + prev.Low.min() + prev.Close.iloc[-1]) / 3
    st = b.st.iloc[-1]
    checks = [("Supertrend", int(price > st) - int(price < st)), ("EMA 9/21", int(fast > slow) - int(fast < slow)),
              ("RSI", int(rsi > 55) - int(rsi < 45)), ("Pivot", int(price > pivot) - int(price < pivot)),
              ("Heikin-Ashi", int(b.ha.iloc[-1])), ("SAR", int(b.sdir.iloc[-1])),
              ("50 MA", int(price > b.ma50.iloc[-1]) - int(price < b.ma50.iloc[-1]))]
    score = int(sum(v for _, v in checks))
    bias = "CALL பக்கம் பலம்" if score >= 5 else "PUT பக்கம் பலம்" if score <= -5 else "தெளிவு இல்லை, காத்திரு"
    levels = [prev.High.max(), prev.Low.min(), pivot, 2 * pivot - prev.Low.min(), 2 * pivot - prev.High.max(),
              today.High.max(), today.Low.min()]
    above, below = [x for x in levels if x > price], [x for x in levels if x < price]
    return dict(bias=bias, score=score, rsi=round(float(rsi)),
                support=round(float(max(below))) if below else None,
                resist=round(float(min(above))) if above else None,
                checks=[[n, int(v)] for n, v in checks])
