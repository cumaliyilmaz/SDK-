from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel

load_dotenv()
client = OpenAI()


class YemekBilgisi(BaseModel):
    isim: str
    fiyat: float
    vejetaryen_mi: bool
    kalori: int


def yemek_bilgisi_cikar(metin: str) -> YemekBilgisi:
    response = client.responses.parse(
        model="gpt-4o-mini",
        input=metin,
        text_format=YemekBilgisi,
    )
    return response.output_parsed


if __name__ == "__main__":
    ornek_metin = (
        "Sebzeli makarna, 145 TL, vejetaryen ve porsiyon başına 420 kalori."
    )
    yemek = yemek_bilgisi_cikar(ornek_metin)

    print("Çıkarılan yemek bilgisi:")
    print(f"  İsim          : {yemek.isim}")
    print(f"  Fiyat         : {yemek.fiyat} TL")
    print(f"  Vejetaryen mi?: {yemek.vejetaryen_mi}")
    print(f"  Kalori        : {yemek.kalori}")
    
    if yemek.vejetaryen_mi:
        print("Bu yemek vejetaryenler için uygun.")
    else:
        print("Bu yemek vejetaryen değil.")