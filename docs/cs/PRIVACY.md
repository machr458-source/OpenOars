# Soukromí

[English](../../PRIVACY.md) | **Čeština**

Autoři OpenOars od tebe nedostávají nic: žádný účet, statistiky, obrázky, texty, hlasy ani videa. Nic z toho, co vytvoříš, se nepoužívá k trénování, pokud se sám nerozhodneš něco poslat (viz níže).

**Co zůstává v tvém počítači**, ve složce programu: hotová videa (`hotovo`), jejich oddělená řeč, hudba a zvuky (`engine/zdroje`), čekající úlohy (`ulohy`), nastavení, co se program naučil z tvých úprav, tvoje volby mezi pokusy (`engine/poznatky.db`), tvoje doplňky (`doplnky`), potvrzení pravidel (verze pravidel a programu, datum a čas) a záznamy o běhu. Smazáním složky smažeš všechno.

**Kdy se program připojí k internetu**

| Kam | Proč | Kdy |
|---|---|---|
| Hugging Face | stažení modelů a hlasů | první použití dané funkce |
| GitHub | nová verze | při spuštění (jde vypnout v Nastavení) a při aktualizaci |
| Cloudflare (naše schránka) | hlášení chyby nebo nápadu | jen když ho odešleš tlačítkem |
| PyPI, PyTorch, GitHub | Python a knihovny | instalace a aktualizace |

Tyhle služby vidí tvoji IP adresu jako u každého stahování a mají vlastní pravidla.

**Hlášení.** Text hlášení nejdřív uvidíš a odejde, jen když zmáčkneš tlačítko. Obsahuje to, co napíšeš, verzi programu a systému, název karty, poslední chybu a konec záznamu o běhu, kde mohou být i jména věcí z popisu videa; tyhle údaje jde vypnout. Obrázky ani videa v něm nejsou a tvoje domovská složka je z něj vymazaná. Jde do naší schránky (Cloudflare) a z ní do soukromého úložiště na GitHubu, které vidí jen autor programu. Cloudflare vidí IP adresu jako u každé webové stránky, my ji neukládáme. O smazání hlášení si můžeš napsat přes Issues na GitHubu. Když schránka neodpovídá, otevře se GitHub v prohlížeči; tam hlášení odesíláš sám a je veřejné.

**Pomoc s vývojem** (Nastavení, na začátku vypnutá). Když ji zapneš, program si pamatuje, který ze dvou pokusů se ti líbil víc, jako číslo nastavení a směr. Tlačítko „Poslat, co jsem zjistil“ nejdřív ukáže přesný text: tahle čísla, nastavení nalezené nočním učením, výsledky společného testu (čísla a náhodné číslo počítače) a jména běžných věcí z našeho slovníku, které v hotových videích chyběly (třeba „red tractor“), s počtem. Popisy videí, obrázky ani videa v něm nejsou. Na GitHubu ho odesíláš sám a je tam veřejný pod tvým účtem, můžeš ho tam upravit nebo smazat. Výsledky společného testu jde posílat i samy, jen když to zvlášť zapneš: náhodné číslo počítače a známky nakreslených obrázků jdou do naší schránky, která je veřejně uloží na GitHub. Tvůj účet u nich není; provozovatel schránky (Cloudflare) vidí IP adresu jako u každé webové stránky, my ji neukládáme. Z těchhle voleb se počítá společné nastavení modelu.

**Učení doplňků** (`uceni`) běží jen v tvém počítači, tvoje videa v něm zůstávají. **Noční učení** a **kontrola obrazu** běží taky jen tady; učení kontroly si stahuje fotky Open Images z Hugging Face a po použití je maže.

**AI značky.** Videa nesou název programu a údaj, že vznikla pomocí AI. Údaj v souboru obsahuje i vnitřní název videa s datem a časem vytvoření. O tobě ani o tvém počítači tam nic není.

**Údaje jiných lidí.** Když do videa dáš osobní údaje jiných lidí, odpovídáš za ně ty.
