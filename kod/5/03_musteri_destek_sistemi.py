"""
Bölüm 5 - Mini Proje: 3 Uzmanlı Müşteri Destek Sistemi

Gerçekçi bir senaryo: bir yönlendirici agent, gelen destek
taleplerini faturalama ya da teknik destek uzmanına devrediyor.
Hiçbiri çözemezse, insan temsilciye devir mesajı üretiliyor.

Çalıştırmak için:
    python kod/03_musteri_destek_sistemi.py
"""

from dotenv import load_dotenv
from agents import Agent, Runner, SQLiteSession, handoff
from agents.decorators import tool

load_dotenv()

# --- Sahte "veritabanları" ---
FATURALAR = {
    "ORD-1001": {"tutar": 249.90, "durum": "ödendi", "tarih": "2026-08-01"},
    "ORD-1002": {"tutar": 89.50, "durum": "beklemede", "tarih": "2026-08-10"},
}

BILINEN_HATALAR = {
    "hatalı şifre": "Şifrenizi 'Şifremi Unuttum' bağlantısından sıfırlayabilirsiniz. "
                     "Sorun devam ederse tarayıcı önbelleğini temizlemeyi deneyin.",
    "uygulama açılmıyor": "Uygulamayı kapatıp yeniden açmayı, olmazsa telefonu yeniden "
                           "başlatmayı deneyin. En güncel sürümü kullandığınızdan emin olun.",
}


# --- Faturalama tool'ları ---

@tool
def fatura_sorgula(siparis_no: str) -> str:
    """Verilen sipariş numarasına ait fatura bilgisini döner."""
    fatura = FATURALAR.get(siparis_no.upper())
    if not fatura:
        return f"{siparis_no} numaralı bir sipariş bulunamadı."
    return (
        f"Sipariş {siparis_no}: {fatura['tutar']} TL, "
        f"durum: {fatura['durum']}, tarih: {fatura['tarih']}"
    )


@tool
def iade_talebi_olustur(siparis_no: str, sebep: str) -> str:
    """Belirtilen sipariş için iade talebi oluşturur."""
    if siparis_no.upper() not in FATURALAR:
        return f"{siparis_no} numaralı bir sipariş bulunamadığı için iade talebi oluşturulamadı."
    return f"İade talebiniz oluşturuldu (Sipariş: {siparis_no}, Sebep: {sebep}). 3-5 iş günü içinde işlenecek."


# --- Teknik destek tool'ları ---

@tool
def bilinen_hata_ara(anahtar_kelime: str) -> str:
    """Bilinen hatalar veritabanında verilen anahtar kelimeye uygun bir çözüm arar."""
    for hata, cozum in BILINEN_HATALAR.items():
        if hata in anahtar_kelime.lower() or anahtar_kelime.lower() in hata:
            return f"Bulunan çözüm: {cozum}"
    return "Bu sorun için bilinen bir çözüm bulunamadı."


@tool
def insana_devret(ozet: str) -> str:
    """Sorun otomatik çözülemediğinde, bir insan temsilciye devretmek için ticket açar."""
    return (
        f"Talebiniz bir insan temsilciye iletildi. Özet: '{ozet}'. "
        f"En kısa sürede sizinle iletişime geçilecek."
    )


# --- Uzman agent'lar ---

faturalama_agent = Agent(
    name="Faturalama Uzmanı",
    instructions=(
        "Sen faturalama ve ödeme konularında uzman bir destek temsilcisisin. "
        "Sipariş numarası verilen sorularda fatura_sorgula tool'unu kullan. "
        "Kullanıcı iade isterse iade_talebi_olustur tool'unu kullan. "
        "Sipariş numarası yoksa kullanıcıdan iste."
        "Sipariş numarası mesajda varsa fatura_sorgula aracını çağır; numarayı tekrar isteme. "
        "İade isteğinde önce konuşma geçmişinde verilen sipariş numarasını kullan. "
        "Numara geçmişte de yoksa kullanıcıdan iste. "
        "Yanıtını araç sonucuna dayandır, kayıt dışı neden uydurma. "
        "Kart numarası, güvenlik kodu veya şifre isteme. "
    ),
    model="gpt-4o-mini",
    tools=[fatura_sorgula, iade_talebi_olustur],
)

teknik_destek_agent = Agent(
    name="Teknik Destek Uzmanı",
    instructions=(
        "Her teknik sorun için önce bilinen_hata_ara aracını çağır. "
        "Çözüm bulunursa onu aktar ve insana_devret aracını çağırma. "
        "Yalnızca çözüm bulunamazsa insana_devret aracını kullan. "
        "Kullanıcı şifresinin doğru olduğunu söylediyse tekrar şifre kontrolü önermeden ilerle."
    ),
    model="gpt-4o-mini",
    tools=[bilinen_hata_ara, insana_devret],
)

triage_agent = Agent(
    name="Yönlendirici",
    instructions=(
        "Sen bir müşteri destek sisteminin giriş noktasısın. "
        "Gelen talebi oku: faturalama/ödeme/iade ile ilgiliyse Faturalama Uzmanı'na, "
        "teknik bir sorunsa (giriş, hata, çökme vb.) Teknik Destek Uzmanı'na devret."
    ),
    model="gpt-4o-mini",
    handoffs=[
        handoff(faturalama_agent, tool_name_override="faturalama_uzmani"), 
        handoff(teknik_destek_agent, tool_name_override="teknik_destek_uzmani")
],
)


def main():
    session = SQLiteSession("destek_demo", ":memory:")

    talepler = [
        "ORD-1002 numaralı siparişimin ödemesi neden hâlâ beklemede görünüyor?",
        "Bu ürünü iade etmek istiyorum, beğenmedim.",  # önceki bağlamdan sipariş no'yu hatırlayabilir mi?
        "Uygulamada sürekli hatalı şifre hatası alıyorum, şifremi doğru giriyorum.",
    ]

    for talep in talepler:
        result = Runner.run_sync(triage_agent, talep, session=session)
        print(f"[Müşteri]: {talep}")
        print(f"[Cevabı veren]: {result.last_agent.name}")
        print(f"[Cevap]: {result.final_output}\n")


if __name__ == "__main__":
    main()
