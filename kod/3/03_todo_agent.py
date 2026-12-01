"""
Bölüm 3 - Mini Proje: Kişisel Görev Listesi (To-Do) Agent'ı

Kullanıcının doğal dille verdiği komutlarla görev ekleyen,
listeleyen ve tamamlanmış işaretleyen basit bir agent.

Not: Bu örnekte görevler sadece bellekte (RAM'de) tutulur,
script kapanınca kaybolur. Bölüm 4'te kalıcı hafızayı işleyeceğiz.

Çalıştırmak için:
    python kod/03_todo_agent.py
"""

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.decorators import tool

load_dotenv()

# --- Basit "veritabanı": bellekte bir liste ---
gorevler = []  # her görev: {"id": int, "baslik": str, "tamamlandi": bool}
_sonraki_id = 1


@tool
def gorev_ekle(baslik: str) -> str:
    """Görev listesine yeni bir görev ekler ve eklenen görevin ID'sini döner."""
    global _sonraki_id
    gorevler.append({"id": _sonraki_id, "baslik": baslik, "tamamlandi": False})
    mesaj = f"Görev eklendi (ID: {_sonraki_id}): '{baslik}'"
    _sonraki_id += 1
    return mesaj


@tool
def gorevleri_listele() -> str:
    """Tüm görevleri, tamamlanma durumlarıyla birlikte listeler."""
    if not gorevler:
        return "Henüz hiç görev yok."

    satirlar = []
    for g in gorevler:
        durum = "✔ tamamlandı" if g["tamamlandi"] else "◻ bekliyor"
        satirlar.append(f"[{g['id']}] {g['baslik']} - {durum}")
    return "\n".join(satirlar)


@tool
def gorev_tamamla(gorev_id: int) -> str:
    """Belirtilen ID'ye sahip görevi tamamlandı olarak işaretler."""
    for g in gorevler:
        if g["id"] == gorev_id:
            g["tamamlandi"] = True
            return f"Görev tamamlandı: '{g['baslik']}'"
    return f"ID {gorev_id} ile bir görev bulunamadı."

@tool
def gorev_sil(gorev_id: int) -> str:
    """Belirtilen ID'ye sahip görevi listeden siler."""
    global gorevler
    for g in gorevler:
        if g["id"] == gorev_id:
            gorevler = [gorev for gorev in gorevler if gorev["id"] != gorev_id]
            return f"Görev silindi: '{g['baslik']}'"
    return f"ID {gorev_id} ile bir görev bulunamadı."


agent = Agent(
    name="Görev Asistanı",
    instructions=(
        "Sen kullanıcının kişisel görev listesini yöneten bir asistansın. "
        "Kullanıcı bir şey yapılacaklar listesine eklemek istediğinde gorev_ekle'yi kullan. "
        "Kullanıcı listeyi görmek istediğinde gorevleri_listele'yi kullan. "
        "Kullanıcı bir görevi bitirdiğini söylediğinde, önce listeden doğru görevi bul, "
        "sonra gorev_tamamla'yı doğru ID ile çağır. "
        "Kullanıcı görev ID'sini bilmiyorsa, önce listeleyip ID'yi sen bul."
        "Kullanıcı bir görevi silmek istediğinde gorev_sil aracını kullan. "
    ),
    model="gpt-4o-mini",
    tools=[gorev_ekle, gorevleri_listele, gorev_tamamla, gorev_sil],
)


def sohbet_dongusu():
    print("Görev Asistanı hazır. Çıkmak için 'q' yaz.\n")
    while True:
        kullanici_girdisi = input("Sen: ").strip()
        if kullanici_girdisi.lower() in {"q", "quit", "exit"}:
            print("Görüşürüz!")
            break

        result = Runner.run_sync(agent, kullanici_girdisi)
        print(f"Asistan: {result.final_output}\n")


def otomatik_demo():
    """Interaktif terminal yerine hazır komutlarla demo çalıştırır."""
    komutlar = [
        "Yarın toplantı hazırlığı yapmam lazım, listeye ekle.",
        "Market alışverişi yapmam gerekiyor, onu da ekle.",
        "Şu anki görevlerimi göster.",
        "Toplantı hazırlığını tamamladım.",
        "Listeyi tekrar göster.",
        "Market alışverişi görevini sil.",
        "Listeyi tekrar göster.",
        "Tesekkürler, çıkıyorum.",
    ]

    for komut in komutlar:
        result = Runner.run_sync(agent, komut)
        print(f"Sen: {komut}")
        print(f"Asistan: {result.final_output}\n")


if __name__ == "__main__":
    import sys

    if "--interaktif" in sys.argv:
        sohbet_dongusu()
    else:
        print("(Otomatik demo modu - interaktif için: python kod/03_todo_agent.py --interaktif)\n")
        otomatik_demo()
