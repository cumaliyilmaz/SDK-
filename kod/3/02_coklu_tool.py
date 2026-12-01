"""
Bölüm 3 - Birden fazla tool'u olan ve bunları art arda
zincirleyerek kullanabilen bir agent örneği.

Agent, "İstanbul'da hava kaç derece, Fahrenheit'a çevir" gibi
bir istekte önce hava_durumu_al'ı, sonra sonucu kullanarak
celsius_to_fahrenheit'ı çağırmayı KENDİSİ planlar.
"""

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.decorators import tool

load_dotenv()


@tool
def hava_durumu_al(sehir: str) -> str:
    """Belirtilen şehir için güncel hava durumunu Celsius cinsinden döner.
    Örnek çıktı: 'İstanbul: 22 derece Celsius, parçalı bulutlu'"""
    sahte_veri = {
        "istanbul": (22, "parçalı bulutlu"),
        "ankara": (18, "açık"),
        "izmir": (26, "güneşli"),
    }
    anahtar = sehir.strip().replace("İ", "i").replace("I", "i").lower()
    derece, durum = sahte_veri.get(anahtar, (None, None))
    if derece is None:
        return f"{sehir} için veri yok"
    return f"{sehir}: {derece} derece Celsius, {durum}"


@tool
def celsius_to_fahrenheit(celsius: float) -> float:
    """Verilen Celsius sıcaklığını Fahrenheit'a çevirir."""
    return round((celsius * 9 / 5) + 32, 1)


agent = Agent(
    name="Hava Durumu Hesaplayıcı",
    instructions=(
        "Kullanıcıya hava durumu sorularında yardımcı ol. "
        "Kullanıcı Fahrenheit isterse önce Celsius değerini al, "
        "sonra dönüştürme tool'unu kullan."
    ),
    model="gpt-4o-mini",
    tools=[hava_durumu_al, celsius_to_fahrenheit],
)


def main():
    result = Runner.run_sync(
        agent,
        "İstanbul'da hava kaç derece? Bunu Fahrenheit olarak da söyler misin?",
    )
    print(result.final_output)

    # result.new_items içinde, agent'ın hangi tool'ları hangi sırayla
    # çağırdığını görebilirsin - Bölüm 8'de bunu detaylı işleyeceğiz.
    print("\n--- Agent'ın attığı adımlar ---")
    for item in result.new_items:
        print(f"  - {type(item).__name__}")


if __name__ == "__main__":
    main()
