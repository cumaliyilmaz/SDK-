"""
Bölüm 1 - Streaming: cevabı parça parça (token token) alma.

Kullanıcı deneyimi açısından, uzun cevaplarda "yazılıyor" efekti
vermek için kullanılır. Agents SDK'deki Runner.run_streamed()
mantığının temelini burada görüyoruz.
"""

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()


def akan_cevap_al(soru: str):
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": soru}],
        stream=True,
    )

    print("Model yazıyor: ", end="", flush=True)
    tam_cevap = ""
    for chunk in stream:
        parca = chunk.choices[0].delta.content
        if parca:
            print(parca, end="", flush=True)
            tam_cevap += parca

    print()  # satır sonu
    return tam_cevap


if __name__ == "__main__":
    akan_cevap_al("Dünya'da mevsimler neden oluşur?")
