#!/usr/bin/env python3
import sys
import time
import requests

BASE_URL = input("OpenAI-kompatible Base URL: ").strip()
API_KEY = input("API-Key: ").strip()

if not BASE_URL.endswith("/"):
    BASE_URL += "/"

headers = {
    "Authorization": f"Bearer {API_KEY}" if API_KEY else "Bearer no-key",
    "Content-Type": "application/json"
}

print(f"\n[+] Rufe Modell-Liste von {BASE_URL}models ab...")

try:
    response = requests.get(f"{BASE_URL}models", headers=headers, timeout=15)
    if response.status_code != 200:
        print(f"[-] Fehler: {response.status_code}")
        sys.exit(1)
        
    data = response.json()
    models_list = data.get("data", data) if isinstance(data, dict) else data
    
    if not models_list:
        print("[-] Keine Modelle gefunden.")
        sys.exit(0)
        
    model_ids = []
    for m in models_list:
        if isinstance(m, dict):
            mid = m.get("id") or m.get("name")
            if mid:
                model_ids.append(mid)
        elif isinstance(m, str):
            model_ids.append(m)
            
    print(f"[+] {len(model_ids)} Modelle gefunden. Starte Test...\n")
    print(f"{'MODELL-ID':<50} | {'STATUS':<15} | {'ZEIT'}")
    print("-" * 80)

    working_models = []

    for model_id in model_ids:
        test_payload = {
            "model": model_id,
            "messages": [{"role": "user", "content": "Hi"}],
            "max_tokens": 5
        }
        
        start_time = time.time()
        try:
            res = requests.post(f"{BASE_URL}chat/completions", headers=headers, json=test_payload, timeout=20)
            duration = round(time.time() - start_time, 2)
            
            if res.status_code == 200:
                print(f"{model_id:<50} | ONLINE          | {duration}s")
                working_models.append(model_id)
            else:
                err_msg = res.json().get("error", {}).get("message", res.text)[:25].replace('\n', ' ')
                print(f"{model_id:<50} | HTTP {res.status_code:<8} | {err_msg}")
        except requests.exceptions.Timeout:
            print(f"{model_id:<50} | TIMEOUT         | -")
        except Exception as e:
            print(f"{model_id:<50} | FEHLER          | {str(e)[:20]}")

    print("\n" + "="*80)
    print(f"[+] ZUSAMMENFASSUNG: {len(working_models)} von {len(model_ids)} Modellen sind verfügbar:")
    print("="*80)
    for m in working_models:
        print(f"  - {m}")

except Exception as e:
    print(f"[-] Kritischer Fehler: {e}")
    