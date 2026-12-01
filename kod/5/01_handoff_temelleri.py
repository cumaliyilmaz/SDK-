"""
Bölüm 5 - Handoffs (agent'lar arası iş devri) temel örneği.

Bir "yönlendirici" (triage) agent, gelen soruyu okuyup doğru
uzman agent'a devrediyor.
"""

from dotenv import load_dotenv
from agents import Agent, Runner, handoff

load_dotenv()

faturalama_agent = Agent(
    name="Faturalama Uzmanı",
    instructions=(
        "Sen faturalama ve ödeme sorunlarında uzman bir destek temsilcisisin. "
        "Kısa, net ve empatik cevaplar ver."
    ),
    model="gpt-4o-mini",
)

teknik_destek_agent = Agent(
    name="Teknik Destek Uzmanı",
    instructions=(
         "Sen teknik sorunlarda yardımcı olan bir destek uzmanısın. "
        "Kullanıcı şifresinin doğru olduğunu söylediyse, şifreyi tekrar kontrol etmesini önerme. "
        "Önbelleği temizleme veya farklı cihaz deneme gibi uygulanabilir adımlar sun. "
        "Şifre ya da doğrulama kodu isteme. "
        "Hesap durumuna erişimin olmadığından, doğrulayamadığın bir nedeni kesinmiş gibi söyleme. "
        "Kodda olmayan bir destek hattı veya özellik uydurma."
    ),
    model="gpt-4o-mini",
)

iade_uzmanı_agent = Agent(
    name="İade Uzmanı",
    instructions=(
        "Sen iade ve değişim konularında uzman bir destek temsilcisisin. "
        "Kısa, net ve empatik cevaplar ver."
    ),
    model="gpt-4o-mini",
)

triage_agent = Agent(
    name="Yönlendirici",
    instructions=(
        "Kullanıcının mesajını oku ve konuya göre doğru uzmana yönlendir: "
        "faturalama/ödeme ile ilgiliyse Faturalama Uzmanı'na, "
        "teknik bir sorunsa Teknik Destek Uzmanı'na devret. "
        "Konu belirsizse, devretmeden önce kullanıcıya netleştirici bir soru sor."
        "İade veya değişim talebiyle ilgiliyse İade Uzmanı'na devret. "
    ),
    model="gpt-4o-mini",
    handoffs=[
    handoff(faturalama_agent, tool_name_override="faturalama_uzmani"),
    handoff(teknik_destek_agent, tool_name_override="teknik_destek_uzmani"),
    handoff(iade_uzmanı_agent, tool_name_override="iade_uzmani"),
],
)


def main():
    sorular = [
        "Kredi kartımdan bu ay yanlış tutar çekilmiş, neden?",
        "Uygulamaya giriş yapamıyorum, sürekli 'hatalı şifre' hatası alıyorum ama şifrem doğru.",
        "Ürünümü iade etmek istiyorum, nasıl ilerleyebilirim?",
    ]

    for soru in sorular:
        result = Runner.run_sync(triage_agent, soru)
        print(f"[Soru]: {soru}")
        print(f"[Cevabı veren agent]: {result.last_agent.name}")
        print(f"[Cevap]: {result.final_output}\n")


if __name__ == "__main__":
    main()
