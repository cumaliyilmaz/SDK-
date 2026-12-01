"""
Bölüm 1 - Responses API temel kullanımı.

Chat Completions'tan farkı: `previous_response_id` ile
OpenAI tarafında konuşma durumu saklanabilir, sen tüm
geçmişi manuel taşımak zorunda değilsin.
"""

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

def tek_seferlik_soru():
    response = client.responses.create(
        model="gpt-4o-mini",
        input="Kara delik nedir? İki cümleyle anlat.",
    )
    print("Cevap:", response.output_text)
    return response


def durumlu_devam(onceki_response_id: str):
    """
    previous_response_id vererek, OpenAI tarafında saklanan
    konuşma bağlamının üzerine devam ediyoruz - messages listesini
    kendimiz taşımıyoruz.
    """
    response = client.responses.create(
        model="gpt-4o-mini",
        input="Bunu basit bir benzetmeyle açıklar mısın?",
        previous_response_id=onceki_response_id,
    )
    print("Devam cevabı:", response.output_text)


if __name__ == "__main__":
    ilk_response = tek_seferlik_soru()
    durumlu_devam(ilk_response.id)
