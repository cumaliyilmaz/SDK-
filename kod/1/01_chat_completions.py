"""
Bölüm 1 - Chat Completions API ile çok turlu konuşma örneği.

Bu script, konuşma geçmişinin API'ye NEDEN her seferinde
tam olarak gönderilmesi gerektiğini gösterir (API stateless'tir).
"""

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

def sohbet():
    # Geçmişi tutan liste - her yeni mesaj burada birikir
    messages = [
        {"role": "system", "content": "Python’ı basitçe anlatan bir ders yardımcısısın."}
    ]

    turlar = [
        "Python'da değişken nedir? Çok basit anlat.",
        "Değişkenlerle ilgili kısa bir kod örneği göster.",
        "Az önceki örneğe benzer, çözmem için kolay bir alıştırma ver."
    ]

    for kullanici_mesaji in turlar:
        messages.append({"role": "user", "content": kullanici_mesaji})

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,
        )

        cevap = response.choices[0].message.content
        print(f"\n[Kullanıcı]: {kullanici_mesaji}")
        print(f"[Asistan]: {cevap}")

        # Modelin cevabını da geçmişe ekliyoruz ki bir sonraki
        # istekte "hatırlıyormuş" gibi davransın.
        messages.append({"role": "assistant", "content": cevap})


if __name__ == "__main__":
    sohbet()
