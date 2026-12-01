"""
Bölüm 3 - Agents SDK ile ilk agent'ın.

Bölüm 2'de elle yazdığımız function calling döngüsünü
Agents SDK'nin nasıl birkaç satıra indirdiğini gösteriyor.
"""

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.decorators import tool

load_dotenv()


@tool
def hava_durumu_al(sehir: str) -> str:
    """Belirtilen şehir için güncel hava durumunu döner."""
    sahte_veri = {
        "istanbul": "22°C, parçalı bulutlu",
        "ankara": "18°C, açık",
        "izmir": "26°C, güneşli",
    }
    anahtar = sehir.strip().replace("İ", "i").replace("I", "i").lower()
    return sahte_veri.get(anahtar, "Bu şehir için hava durumu verisi yok")


agent = Agent(
    name="Hava Durumu Asistanı",
    instructions=(
        "Kullanıcıya hava durumu sorularında yardımcı ol. "
        "Sadece desteklenen şehirler için (İstanbul, Ankara, İzmir) bilgi verebilirsin. "
        "Kısa ve net cevaplar ver."
        "Desteklenmeyen şehirler için nazikçe hangi şehirler için veri olmadığını söyle."
    ),
    model="gpt-4o-mini",
    tools=[hava_durumu_al],
)


def main():
    sorular = [
        "İstanbul'da hava nasıl?",
        "Peki Ankara'da?",
        "Bugün Antalya'da hava nasıl?",  # desteklenmeyen şehir - agent'ın nasıl davrandığını gözlemle
    ]

    for soru in sorular:
        result = Runner.run_sync(agent, soru)
        print(f"[Soru]: {soru}")
        print(f"[Cevap]: {result.final_output}\n")


if __name__ == "__main__":
    main()
