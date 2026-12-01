"""
Bölüm 4 - Sessions ile otomatik konuşma geçmişi yönetimi.

Bu script, session KULLANMADAN ve session KULLANARAK aynı
senaryoyu çalıştırıp farkı somut şekilde gösterir.
"""

from dotenv import load_dotenv
from agents import Agent, Runner, SQLiteSession

load_dotenv()

agent = Agent(
    name="Asistan",
    instructions="Kısa ve net cevaplar ver. Kullanıcı hakkında bildiğin bilgileri hatırla.",
    model="gpt-4o-mini",
)


def session_olmadan():
    print("=== Session OLMADAN ===")
    result1 = Runner.run_sync(agent, "Benim adım Ayşe.")
    print(f"1. Cevap: {result1.final_output}")

    # Bu ikinci çağrı, birincisinden HABERSİZ - bağımsız bir istek
    result2 = Runner.run_sync(agent, "Benim adım neydi?")
    print(f"2. Cevap: {result2.final_output}")
    print("(Muhtemelen adını bilemedi, çünkü her run bağımsızdı)\n")


def session_ile():
    print("=== Session İLE ===")
    # ":memory:" -> sadece bu çalıştırma sırasında geçerli, dosyaya yazmaz
    session = SQLiteSession("demo_kullanici", "sohbet.db")

    result1 = Runner.run_sync(agent, "Benim adım Ayşe.", session=session)
    print(f"1. Cevap: {result1.final_output}")

    result2 = Runner.run_sync(agent, "Benim adım neydi?", session=session)
    print(f"2. Cevap: {result2.final_output}")
    print("(Bu sefer session sayesinde geçmişi hatırladı)\n")


def farkli_kullanicilar_karismiyor():
    print("=== Farklı Session'lar Birbirine Karışmıyor ===")
    session_ayse = SQLiteSession("kullanici_ayse", ":memory:")
    session_mehmet = SQLiteSession("kullanici_mehmet", ":memory:")

    Runner.run_sync(agent, "Benim adım Ayşe.", session=session_ayse)
    Runner.run_sync(agent, "Benim adım Mehmet.", session=session_mehmet)

    cevap_ayse = Runner.run_sync(agent, "Benim adım neydi?", session=session_ayse)
    cevap_mehmet = Runner.run_sync(agent, "Benim adım neydi?", session=session_mehmet)

    print(f"Ayşe'nin session'ı: {cevap_ayse.final_output}")
    print(f"Mehmet'in session'ı: {cevap_mehmet.final_output}")


if __name__ == "__main__":
    session_olmadan()
    session_ile()
    farkli_kullanicilar_karismiyor()
