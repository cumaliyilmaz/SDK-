"""
Bölüm 2 - Manuel Function Calling örneği (Agents SDK KULLANMADAN).

Amaç: SDK'nin arkasında gerçekte ne olduğunu, adım adım elle
görmek. Bir sonraki bölümde aynı işi Agents SDK ile birkaç
satıra indireceğiz.
"""

import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()


# --- 1. Gerçek Python fonksiyonlarımız ---

def hava_durumu_al(sehir: str) -> str:
    """Gerçek hayatta burada bir hava durumu API'sine istek atılırdı."""
    sahte_veri = {
        "istanbul": "22°C, parçalı bulutlu",
        "ankara": "18°C, açık",
        "izmir": "26°C, güneşli",
        "sakarya": "20°C, yağmurlu",
    }
    anahtar = sehir.strip().replace("İ", "i").replace("I", "i").lower()
    sonuc = sahte_veri.get(anahtar, "Bu şehir için veri bulunamadı")
    return f"{sehir}: {sonuc}"

def doviz_kuru_al(para_birimi: str) -> str:
    ornek_kurlar = {
        "usd": "Test değeri: 999 TL ",
        "dolar": "Test değeri: 999 TL ",
    }

    anahtar = para_birimi.strip().lower()
    sonuc = ornek_kurlar.get(anahtar, "Bu para birimi için örnek veri bulunamadı")
    return f"{para_birimi.upper()}: {sonuc}"


# --- 2. Fonksiyonu modele "tool" olarak tanıtan şema ---

tools = [
    {
        "type": "function",
        "function": {
            "name": "hava_durumu_al",
            "description": "Belirtilen şehir için güncel hava durumunu döner.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sehir": {
                        "type": "string",
                        "description": "",
                    }
                },
                "required": ["sehir"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "doviz_kuru_al",
            "description": "Belirtilen para birimi için güncel döviz kurunu döner.",
            "parameters": {
                "type": "object",
                "properties": {
                    "para_birimi": {
                        "type": "string",
                        "description": "Döviz kuru sorgulanacak para birimi, örn. 'USD'",
                    }
                },
                "required": ["para_birimi"],
            },
        },
    }

]

# Fonksiyon adını gerçek Python fonksiyonuna eşleyen sözlük
mevcut_fonksiyonlar = {
    "hava_durumu_al": hava_durumu_al,
    "doviz_kuru_al": doviz_kuru_al,
}


def soru_sor(kullanici_mesaji: str):
    messages = [{"role": "user", "content": kullanici_mesaji}]

    # --- 3. İlk çağrı: model tool çağırmak isteyecek mi? ---
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
    )
    mesaj = response.choices[0].message

    if not mesaj.tool_calls:
        # Model tool'a ihtiyaç duymadan direkt cevap verdi
        print(mesaj.content)
        return

    # --- 4. Modelin cevabını geçmişe ekle ---
    messages.append(mesaj)

    # --- 5. İstenen her tool çağrısını gerçekten çalıştır ---
    for tool_call in mesaj.tool_calls:
        fonksiyon_adi = tool_call.function.name
        args = json.loads(tool_call.function.arguments)

        print(f"[SDK olmadan biz çalıştırıyoruz]: {fonksiyon_adi}({args})")
        sonuc = mevcut_fonksiyonlar[fonksiyon_adi](**args)

        # Sonucu "tool" rolüyle geri besliyoruz
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": sonuc,
        })

    # --- 6. Modelden, tool sonuçlarını yorumlayan final cevabı iste ---
    final_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
    )
    print(final_response.choices[0].message.content)


if __name__ == "__main__":
    soru_sor("İstanbul'da hava nasıl ve dolar kuru ne kadar?")
    print("-" * 40)
    soru_sor("Bana kendinden bahset kısaca.")