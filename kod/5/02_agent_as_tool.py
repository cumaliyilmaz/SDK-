"""
Bölüm 5 - Agent-as-Tool örneği.

Handoff'tan farkı: ana agent kontrolü elinde tutar, çevirmen
agent'ı sadece bir "alt görev" için çağırır ve sonucu kendi
cevabına harmanlar.
"""

from dotenv import load_dotenv
from agents import Agent, Runner
from typing import Literal
from pydantic import BaseModel, Field

load_dotenv()

class CeviriGirdisi(BaseModel):
    metin: str = Field(description="Türkçeden çevrilecek metin")
    hedef_dil: Literal["İngilizce", "Almanca"] = Field(
        description="Çevirinin yapılacağı hedef dil"
    )

ceviri_agent = Agent(
    name="Çevirmen",
    instructions="Sana yapılandırılmış bir girdi verilecek. "
                 "metin alanındaki Türkçe yazıyı hedef_dil alanında belirtilen dile çevir. "
                 "Hedef dil İngilizceyse doğal İngilizce, Almancaysa doğal Almanca kullan. "
                 "Yalnızca çeviriyi döndür.",
    model="gpt-4o-mini",
)

yazi_asistani = Agent(
    name="Yazı Asistanı",
    instructions=(
        "Kullanıcıya e-posta ve mesaj yazmakta yardımcı olan bir asistansın. "
        "Kullanıcı yazdığın metnin İngilizcesini de isterse, metni_cevir tool'unu kullan "
        "ve hem Türkçe hem İngilizce halini birlikte sun."
        "İngilizce veya Almanca çeviri istenirse metni_cevir aracını kullan. "
        "İki dil de istenirse aracı her hedef dil için ayrı çağır. "
    ),
    model="gpt-4o-mini",
    tools=[
        ceviri_agent.as_tool(
            tool_name="metni_cevir",
            tool_description="Türkçe metni seçilen İngilizce veya Almanca dile çevirir.",
            parameters=CeviriGirdisi,
        )
    ],
)


def main():
    result = Runner.run_sync(
        yazi_asistani,
        "Müşterime kısa bir teşekkür mesajı yaz: siparişinin gönderildiğini bildir. "
        "Hem Türkçesini hem İngilizcesini hemde Almancasını istiyorum.",
    )
    # Dikkat: burada last_agent hâlâ "Yazı Asistanı" olacak - çünkü kontrol
    # hiç devredilmedi, sadece bir alt görev için Çevirmen'e "danışıldı".
    print(f"Cevabı veren agent: {result.last_agent.name}")
    print(result.final_output)


if __name__ == "__main__":
    main()
