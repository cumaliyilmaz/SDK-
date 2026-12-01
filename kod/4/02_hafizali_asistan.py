"""
Bölüm 4 - Mini Proje: Hafızalı Görev Asistanı

Bölüm 3'teki to-do agent'ının SQLiteSession ile genişletilmiş hali.
Artık kullanıcı "az önce eklediğim görevi tamamla" gibi geçmişe
atıf yapan ifadeler kullanabiliyor.

Çalıştırmak için:
    python kod/02_hafizali_asistan.py --interaktif
"""

import sys
from dotenv import load_dotenv
from agents import Agent, Runner, SQLiteSession
from agents.decorators import tool

load_dotenv()

gorevler = []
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
        "Kullanıcının önceki mesajlarındaki bağlamı (hangi görevden bahsettiği gibi) "
        "hatırla ve buna göre doğru tool'u çağır. "
        "Kullanıcı 'az önce eklediğim görev' gibi bir ifade kullanırsa, konuşma "
        "geçmişinden hangi görevi kastettiğini çıkar."
        "Kullanıcıya görevleri ekleme, listeleme, tamamlama ve silme konularında yardımcı ol."
        "Görev silme ve tamamlama işlemlerinde, kullanıcıya hangi ID'ye sahip görevi sildiğini veya tamamladığını bildir."
    ),
    model="gpt-4o-mini",
    tools=[gorev_ekle, gorevleri_listele, gorev_tamamla, gorev_sil],
)


def sohbet_dongusu():
    session = SQLiteSession("gorev_asistani_demo", "gorevler.db")
    print("Hafızalı Görev Asistanı hazır. Çıkmak için 'q' yaz.\n")
    while True:
        kullanici_girdisi = input("Sen: ").strip()
        if kullanici_girdisi.lower() in {"q", "quit", "exit"}:
            print("Görüşürüz!")
            break
        result = Runner.run_sync(agent, kullanici_girdisi, session=session)
        print(f"Asistan: {result.final_output}\n")


def otomatik_demo():
    session = SQLiteSession("gorev_asistani_demo", ":memory:")
    komutlar = [
        "Yarın toplantı hazırlığı yapmam lazım, listeye ekle.",
        "Market alışverişi yapmam gerekiyor, onu da ekle.",
        "Az önce eklediğim ilk görevi tamamladım.",  # geçmişe atıf - session olmadan bu çalışmazdı
        "Listeyi göster.",
        "Az önce eklediğim ikinci görevi sil.",
        "Listeyi tekrar göster.",
    ]
    for komut in komutlar:
        result = Runner.run_sync(agent, komut, session=session)
        print(f"Sen: {komut}")
        print(f"Asistan: {result.final_output}\n")


if __name__ == "__main__":
    if "--interaktif" in sys.argv:
        sohbet_dongusu()
    else:
        print("(Otomatik demo modu - interaktif için: python kod/02_hafizali_asistan.py --interaktif)\n")
        otomatik_demo()
