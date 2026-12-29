<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

Z jedné věty (a když chceš, i z obrázku) udělá krátké video s řečí, hudbou a zvuky.
Všechno počítá **tvůj vlastní počítač**. Bez účtu, bez poplatků, nic se nikam neposílá. K internetu se připojí jen kvůli stažení modelů a při spuštění se zeptá GitHubu na novou verzi (jde vypnout v Nastavení).

[English](README.md) | **Čeština** | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ Stáhnout OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Vždy nejnovější otestovaná verze, ZIP 20 MB pro Windows a Linux. Rozbal ho a otevři `START.bat` nebo `start.sh`.

| Jednoduchý | Profi |
|---|---|
| ![Jednoduchý](docs/cs/simple.png) | ![Profi](docs/cs/detailed.png) |
| **Tvorba** | **Hotovo** |
| ![Tvorba](docs/cs/making.png) | ![Hotovo](docs/cs/done.png) |

> **Alfa verze.** Něco se ještě může pokazit nebo změnit. Problémy prosím hlas v Issues.

## Co umí

- **Video z textu nebo z obrázku** až 1344 × 768 (nebo Full HD a 4K, doostřené malým AI modelem). Malé obličeje vymyšlených lidí dopočítá znovu a podrobněji. Vestavěný slovník asi 1100 věcí řekne modelu, jak opravdu vypadají („liška“ → oranžová srst, černé nohy…). Můžeš načíst doplňky (LoRA) a [naučit vlastní](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md).
- **Videa do 3 minut složená ze scén.** Každá scéna (nejvýš 20 vteřin, délku můžeš nechat na programu) má vlastní text a když chceš, i vlastní fotku na začátku a na konci. Scéna bez fotky buď navazuje na předchozí, nebo začne střihem.
- **Jednoduchý, Vlastní a Profi**: text a jedno tlačítko; nebo formát, kvalita až 4K, řeč, hudba a vlastní zvuky; nebo všechno ručně.
- **Klip ze záběrů**: Moje videa → Spojit do klipu spojí záběry s přechody a tvojí písničkou.
- **Filmový nebo realistický** vzhled, vyhlazené hrany a jemné doostření. Okno ukazuje vždy jednu věc: zadání, tvorbu, nebo hotové video.
- **Rady při psaní**: co se často nepovede, a tlačítka pro kameru, světlo, počasí a styl.
- **Nahlášení** problému nebo nápadu přímo z programu; text předem vidíš a na GitHub ho odešleš sám.
- **Řeč** česky, slovensky, anglicky, německy, polsky, španělsky a francouzsky. Hlas se vybere podle kontextu.
- **Hudbu**: stačí napsat „v pozadí hraje veselá hospodská hudba“.
- **Zvuky** podle popisu.
- **Jen obrázek**: místo videa jedna fotka, kterou můžeš potom tlačítkem rozhýbat.
- **Malá AI dopíše scénu** (místo, světlo, pohyb), když je zadání krátké. Co dopsala, vidíš u zadání a můžeš to změnit, smazat nebo celé vypnout. Běží v tvém počítači, poprvé stáhne 4,5 GB.
- **Učí se z vlastních pokusů**: po náčrtu kontrola řekne, co chybí, zkusí se jiný popis a program si zapíše, který u které věci pomohl. Příště tím začne.
- **Úprava hotového videa**: zkrácení, změna řeči, hlasů, hudby, zvuků a hlasitosti bez nového počítání obrazu. Původní video zůstává.
- **Oprava jednoho místa**: označíš ho myší a napíšeš, co tam má být. Přepočítá se jen tahle část, větší a podrobněji, a vloží se zpět s měkkými okraji. Když se věc hýbe, oprava jde s ní. Jen u videí z OpenOars.
- **Učí se z tvých úprav**: když uděláš stejnou změnu dvakrát, zeptá se, jestli to tak má dělat i příště. Naučené zůstává jen v počítači (`engine/pouceni.json`) a v Nastavení se dá zapomenout nebo celé učení vypnout.
- **Úpravy podle textu**: u hotového videa stiskni **Úpravy videa** a napiš třeba „ořízni na prvních 5 sekund, zrychli 2×, vypni zvuk, přidej titulek "Ahoj"“. Originál zůstane.
- **Přehledný průběh**: kroky, procenta, odpočet a náhled. Při stahování je vidět, co se stahuje, kolik už je hotovo a jak dlouho to potrvá. Po restartu se naváže tam, kde to skončilo.
- **Nastavení podle grafické karty.**

## Jak používat nové funkce

Novinky ve verzi 0.4.8: pohyblivé rolety a garážová vrata, kontrola naučená na 100 000 fotkách a nepovedená úprava už nenahradí tvoje video. Věci se značkou 🧪 jsou pokusné, takže hlášení se hodí. Nejlíp jdou změny oblohy a země; přidání věci se často nepovede a trvá pak asi 10 minut.

| Chci… | Udělej |
|---|---|
| **ukázat roletu nebo garážová vrata v pohybu** | Prostě to napiš: „bílý dům, screenová roleta pomalu sjíždí dolů“, „garážová vrata se otevírají“. Funguje dolů i nahoru. Markýzy a žaluzie se zatím nehýbou spolehlivě. |
| **přidat, změnit nebo odstranit něco v hotovém videu** 🧪 | **Úpravy videa** → vyber video → napiš „přidej mraky na oblohu“, „změň trávník na sníh“, „odstraň stůl“. Program si místo najde sám a zbytek nechá být. Pro videa z OpenOars do 20 s. |
| **vybrat místo sám** 🧪 | **Úpravy videa** → **Řeč, hudba, zvuky, oprava místa** → **Opravit místo** → nakresli obdélník → **Přidat nebo změnit, co popíšu** |
| **hlídat, jestli video sedí se zadáním** 🧪 | Zapnuté samo. Když v hrubém obraze něco chybí, program zkusí jiný a u hotového videa napíše, co ani tak nenašel. Vypnutí: **Profi** → **Hlídat zadání** |
| **ostřejší a klidnější obraz** | **Profi** → **Plynulost** → **24 snímků za vteřinu** (trvá déle) |
| **použít doplněk (LoRA)** | **Nastavení** → **Doplňky (LoRA)** → **Přidat doplněk**. Jen pro LTX-Video 0.9.x, `.safetensors`. |
| **naučit vlastní doplněk** 🧪 | vlastní videa bez lidí, viz [vyvoj/uceni/README.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md) |
| **velký model s 8–10 GB** 🧪 | **Nastavení** → **Používat velký model** (potřebuje 16 GB RAM, je několikrát pomalejší) |
| **nechat ho učit přes noc** 🧪 | **Nastavení** → **Noční učení** → **Učit se, když je karta volná** a nech okno otevřené. Změna se použije, až projde dvěma zkouškami. |
| **video na slabém počítači** | Nic nenastavuj. Bez karty nebo s méně než 6 GB si program sám zvolí **Úspornou** kvalitu. |
| **pomoct s laděním** | **Nastavení** → **Pomoct s vývojem**, pak udělej dva pokusy a vyber lepší. Nic neodejde, dokud to sám nepošleš. |
| **ovládat okno klávesnicí** | Tab posouvá, Enter nebo mezerník stiskne, Esc zavře. |

## Co potřebuješ

- Windows 10 nebo 11, případně Linux x86-64 (zatím na zkoušku)
- kartu NVIDIA, na Linuxu i AMD (ROCm, zatím nevyzkoušeno), s aspoň 6 GB paměti, **doporučeno 12 GB**. Bez karty běží video na procesoru, což je velmi pomalé. S 8 až 10 GB jde v Nastavení zapnout velký model (lepší obraz, pomalejší, potřebuje 16 GB RAM)
- asi 50 GB místa na disku

Na RTX 3060 12 GB trvá pět vteřin v nejlepší kvalitě asi 2,5 až 4 minuty.

## Spuštění

1. [Stáhni ZIP](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) a rozbal ho.
2. Na Windows spusť `START.bat`, na Linuxu poklepej na `start.sh` a zvol **Spustit** (když se nic nestane, napiš v terminálu `bash start.sh`). Na SteamOS to jde jen v režimu Plocha. Průběh prvního stahování je vidět v okně, později stačí klepnout na `OpenOars.desktop`. Poprvé stáhne asi 5 GB programů, modely se stáhnou s prvním videem.
3. Napiš, co se má stát, a dej **Vytvořit video**.

Windows může varovat před neznámým vydavatelem, protože program nemá placený podpis. **Další informace** → **Přesto spustit** zvol, jen když jsi ho stáhl z téhle stránky.

Odinstalace: smaž složku.

## Co program schválně nedělá

- Nerozhýbe obrázek, na kterém je člověk, aby nikdo neanimoval fotky skutečných lidí.
- Nedělá nahotu a sexuální obsah. Kontroluje text, fotky i hotové video, než ho uloží.
- Při prvním spuštění ukáže krátká pravidla a chce je potvrdit.

Když na projektu budeš stavět, nech tam prosím obojí.

Každé nové video nese dvě značky, že vzniklo pomocí AI: strojově čitelný údaj v souboru (XMP, IPTC digital source type) a neviditelnou značku v obraze a zvuku, která většinou přežije zmenšení i novou kompresi. Není v nich nic o tobě ani o tvém počítači. V jakémkoli videu je najde **Nastavení → Značka AI**. Neodstraňuj je prosím.

> ⚠️ **Za to, co vytvoříš, odpovídáš ty.** Respektuj práva a soukromí ostatních i zákony a nevydávej vytvořená videa za skutečné záběry. Program je bez záruky (viz licence).

## Soukromí a pravidla

Nic z toho, co vytvoříš, se autorům neposílá. Program se připojuje jen kvůli modelům, knihovnám a novým verzím.

[Soukromí](docs/cs/PRIVACY.md) · [Pravidla používání](docs/cs/ACCEPTABLE-USE.md) · [Upozornění](docs/cs/DISCLAIMER.md)

## Licence

OpenOars je pod **GPL-3.0-or-later**, modely mají vlastní licence, viz [LICENCES.md](LICENCES.md). Ve výchozím nastavení jdou výsledky použít i komerčně, výjimka je jen volba „Zvuky: podle obrazu“.
