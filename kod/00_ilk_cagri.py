"""
Bölüm 0 - İlk API Çağrısı

Bu script, kurulumunun doğru yapıldığını doğrulamak için
OpenAI API'sine basit bir "merhaba" çağrısı yapar.

Çalıştırmak için:
    python kod/00_ilk_cagri.py
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# .env dosyasındaki değişkenleri (OPENAI_API_KEY) ortama yükle
load_dotenv()

# İstemciyi oluşturmadan önce anahtarı kontrol et; OpenAI() anahtar yoksa hata verir.
def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("HATA: OPENAI_API_KEY bulunamadı. .env dosyanı kontrol et.")

    # Anahtar ortam değişkeninden otomatik okunur.
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": "Merhaba! Kısaca kendini tanıt."}
        ],
    )

    cevap = response.choices[0].message.content
    print("Model cevabı:\n")
    print(cevap)


if __name__ == "__main__":
    main()
