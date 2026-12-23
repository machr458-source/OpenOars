# OpenOars – AI Video Creator

Z jedné věty (a když chceš, i z obrázku) udělá krátké video s řečí, hudbou a zvuky.
Všechno počítá **tvůj vlastní počítač**. Bez účtu, bez poplatků, nic se nikam neposílá. K internetu se připojí jen kvůli stažení modelů a při spuštění se zeptá GitHubu na novou verzi (jde vypnout v Nastavení).

[English](README.md)

> **Raná verze.** Když něco zlobí, napiš to prosím do Issues.

## Co umí

- **Video z textu nebo z obrázku** až 1344 × 768 (volitelně zvětšené na Full HD).
- **Dlouhá videa do 3 minut.** Počítají se po kusech asi 5 vteřin a skládají se, každý kus navazuje na pohyb předchozího. Prázdný řádek v popisu udělá střih.
- **Řeč** česky, slovensky, anglicky, německy, polsky, španělsky a francouzsky. Hlas se vybere podle kontextu.
- **Hudbu**: stačí napsat „v pozadí hraje veselá hospodská hudba“.
- **Zvuky** podle popisu.
- **Průběh, náhled a zbývající čas**, po restartu se pokračuje.
- **Nastavení podle grafické karty.**

## Co potřebuješ

- Windows 10 nebo 11, případně Linux x86-64 (zatím na zkoušku)
- kartu NVIDIA s aspoň 6 GB paměti, **doporučeno 12 GB**
- asi 50 GB místa na disku

Na RTX 3060 12 GB trvá pět vteřin v nejlepší kvalitě asi 2,5 minuty.

## Spuštění

1. Stáhni ZIP (zelené tlačítko **Code** → **Download ZIP**) a rozbal ho.
2. Na Windows spusť `START.bat`, na Linuxu v terminálu `bash start.sh`. Poprvé stáhne asi 5 GB programů, modely se stáhnou s prvním videem.
3. Napiš, co se má stát, a dej **Vytvořit video**.

Odinstalace: smaž složku.

## Co program schválně nedělá

- Nerozhýbe obrázek, na kterém je člověk, aby nikdo neanimoval fotky skutečných lidí.
- Nedělá nahotu a sexuální obsah.

Když na projektu budeš stavět, nech tam prosím obojí.

## Licence

OpenOars je pod **GPL-3.0-or-later**, modely mají vlastní licence, viz [LICENCES.md](LICENCES.md). Ve výchozím nastavení jdou výsledky použít i komerčně, výjimka je jen volba „Zvuky: podle obrazu“.
