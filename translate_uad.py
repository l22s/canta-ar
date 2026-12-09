#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
يحمّل قائمة UAD ويترجم حقل "description" فقط إلى العربية، ويحفظ ملف uad_lists_ar.json
Downloads the UAD list and translates ONLY the "description" field to Arabic.

التشغيل / Run:
    pip install deep-translator
    python translate_uad.py
يمكن إيقافه واستئنافه: يحفظ التقدم في translation_cache.json
"""
import json, os, sys, time, urllib.request

URL = ("https://raw.githubusercontent.com/Universal-Debloater-Alliance/"
       "universal-android-debloater-next-generation/main/resources/assets/uad_lists.json")
OUT = "uad_lists_ar.json"
CACHE = "translation_cache.json"
FAKE = "--fake" in sys.argv          # للاختبار فقط (بدون إنترنت)
SRC = next((a for a in sys.argv[1:] if not a.startswith("--")), None)  # ملف محلي اختياري

def load_source():
    if SRC:
        with open(SRC, encoding="utf-8") as f:
            return json.load(f)
    print("جارٍ تحميل القائمة الأصلية ...")
    with urllib.request.urlopen(URL, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))

def make_translator():
    if FAKE:
        return lambda t: "[ar] " + t
    from deep_translator import GoogleTranslator
    tr = GoogleTranslator(source="en", target="ar")
    def f(text):
        for attempt in range(5):
            try:
                return tr.translate(text)
            except Exception as e:
                time.sleep(2 * (attempt + 1))
        return None          # يبقى النص الإنجليزي إن فشلت الترجمة
    return f

def main():
    data = load_source()
    if not isinstance(data, list):
        sys.exit("صيغة غير متوقعة: الملف ليس قائمة (list).")
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    translate = make_translator()
    texts = sorted({e.get("description", "") for e in data
                    if isinstance(e, dict) and e.get("description", "").strip()})
    todo = [t for t in texts if t not in cache]
    print(f"عدد الأوصاف الفريدة: {len(texts)} | المتبقي للترجمة: {len(todo)}")
    for i, t in enumerate(todo, 1):
        res = translate(t)
        if res:
            cache[t] = res
        if i % 25 == 0 or i == len(todo):
            with open(CACHE, "w", encoding="utf-8") as f:
                json.dump(cache, f, ensure_ascii=False)
            print(f"  {i}/{len(todo)}")
        if not FAKE:
            time.sleep(0.3)
    out, changed = [], 0
    for e in data:
        e = dict(e)                      # كل الحقول الأخرى كما هي
        d = e.get("description", "")
        if d in cache:
            e["description"] = cache[d]; changed += 1
        out.append(e)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"تم: {changed} وصف مترجم من {len(out)} عنصر -> {OUT}")

if __name__ == "__main__":
    main()
