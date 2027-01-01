# OpenOars – poznatky a podněty

Sem se zapisuje, co jsme se naučili a co se má ještě udělat. Nové věci patří na konec příslušné části.

## Pravidla z chyb ve videích

- Drobný předmět v ruce (lžíce) se mění a mizí. Raději ho ze scény vynechat. *(program na to upozorní)*
- Věc ve vzduchu (ryba, můra) zůstane viset. Vyndat ji z obrázku, pohyb dodělat vrstvou navrch. *(upozorní)*
- Pták: klidná rozevřená křídla, mávání dělá nohy a hlavy navíc. *(program to do pokynu doplní sám)*
- Co pták nese, má být malé a tuhé, velký kus se zkroutí. *(upozorní)*
- Text a mapy dát předem do fotky, model je sám nenapíše. *(upozorní)*
- Dlouhou scénu dělit po 5–8 s a navázat posledním snímkem. *(výpočet po kusech asi 5 s, scéna nejvýš 20 s)*
- Zadaný i koncový snímek scénu výrazně uklidní. *(fotka na začátku a na konci scény)*
- Hodně odlišná fotka na konci se prolne až v posledních snímcích. Lepší jsou dvě podobné fotky.
- Jeden obrázek na 1–3 minuty nestačí, scény se pletou. Každá scéna má mít svou fotku a popis.
- Po výpočtu zkontrolovat začátek, prostředek a konec. *(náhled je střídá)*

### Z oprav celého klipu (36 záběrů, 25. 12.)

- „Zostřit“ prošlo všude, 2 až 4 minuty na místo. „Vymyslet znovu“ skupinu lidí zdeformuje. *(okno na to upozorní)*
- Popis opravy platí na všechny lidi ve výřezu: „bearded men“ dá vousy i tomu, kdo je nemá. *(okno na to upozorní)*
- Slova jako energetic nebo stomp dělají šmouhy, zostření je neodstraní. *(program na to upozorní)*
- Víc dějů za sebou (nejdřív, potom) model vynechá, jeden hlavní splní. *(program na to upozorní)*
- V širokém záběru rozhýbe loď a vodu, malé lidi skoro ne. Obecné „natural motion“ nestačí, pomohl popis pohybu vlevo, uprostřed i vpravo.
- Drobný předmět vydrží jen tehdy, když je už na prvním snímku.
- Hodně záleží na náhodě, dva pokusy se vyplatí.
- Statický obličej z fotky nalepený na hlavu je horší než šmouha.
- **Udělat:** měřit pohyb zvlášť vlevo, uprostřed a vpravo a hlídat stojící část i rozmazání; oprava více míst a více videí najednou; po výpočtu ukázat, co ze zadání vyšlo.

## Hodně detailů v pozadí: počítat po částech

Platí pro obrázky i video, vyzkoušeno na klipu.

- Malé obličeje, ruce, předměty a skupinky lidí vzadu se při výpočtu celku rozpadnou. Každé takové místo vyříznout s rezervou, spočítat zvlášť ve velkém rozlišení a vrátit na stejné místo.
- Neměnit úhel kamery ani složení záběru. Oprava detailu není důvod k přiblížení.
- Vadnou věc opravit, ne smazat. Lidé se mají dál hýbat.
- Do výřezu se musí vejít celý pohyb (ruka, veslo). V pokynu popsat jen to, co je ve výřezu vidět, a že kamera stojí.
- Stejný obrázek jako první i poslední snímek drží kameru i tvar předmětů.
- Při vracení prolnout okraje, srovnat barvy a ostrost. Když se podklad hýbe, posouvat výřez podle pevného bodu (trup lodi).
- Obličeje opravovat až nakonec.
- Padající nebo letící věc: připravit snímek před pádem, ve vzduchu a po dopadu.
- Zkontrolovat švy, zdvojené ruce a měnící se předměty. Spočítat aspoň dva pokusy.
- Racek s půlkou krajíce: krajíc už drží pevně, ale nohy navíc se pořád vracejí. Samotný pokyn na klidná křídla tedy nemusí stačit.

## Poznatky k programu

- Po kliknutí na Vytvořit video musí být hned vidět, že se něco děje: zešednutí, Zrušit, krok, procenta, čas.
- První stahování má asi 20 GB. Po zrušení i zavření naváže.
- Každé nahrání nové verze musí zvýšit `VERSION`, jinak ji tlačítko aktualizace nenabídne.
- Aktualizace vyžaduje veřejný repozitář. GitHub ukáže novou verzi až asi po 5 minutách.

- Převod popisu na pokyny (T5, 9,5 GB) nesmí běžet na procesoru v bf16: na běžném procesoru trvá desítky minut. Dělá ho karta po kouscích ve vlastním procesu, bez karty procesor ve float32.
- Windows nekreslí rámeček kolem plochých tlačítek, musí se lišit barvou.
- Stahování musí navazovat po zavření okna a musí být vidět, co se stahuje. Hudba a zvuky jsou každá dalších 11 GB.
- Z obecného slova „screen“ udělal model obrazovku s nesmyslným textem. Popisovat, co je vidět (látková roleta sjíždí přes okno), a zkontrolovat řádek „Model dostal“.
- RTX 3060 na Windows, nejlepší kvalita: 5 vteřin asi 2,7 minuty, paměť karty nejvýš 10,6 GB.
- Každý delší krok potřebuje procenta, jinak vypadá jako zaseknutý.

- Okno ukazuje vždy jen jednu věc: zadání → tvořím → hotovo. Nic, co není potřeba každý den, nepatří na hlavní obrazovku.
- V tkinteru se nesmí přepsat vnitřní jméno `_w` hlavního okna, přestalo by reagovat.
- Opravy: zvyky jednoho uživatele do `pouceni.json`, chyby hlášené víckrát přímo do programu. Teprve co nejde opravit pokynem ani opravou místa, patří do doplňku modelu (LoRA).

- Okno i výpočet musí hledat modely na stejném místě, i když má uživatel nastavené proměnné jiných AI programů (`HF_HUB_CACHE`). Jinak se stahuje dvakrát.
- Filtr nahoty hledá přesné tvary slov, části slov odmítaly i „nahoru“ nebo „nudle“. Od 0.4.3 zná i německá, španělská, francouzská a polská slova. Nahotu v obraze hledá `engine/zvuk/kontrola.py`: fotky a 8 snímků každé části videa. Plané poplachy ověřeny na 45 obrázcích, záchyt skutečné nahoty jsme nezkoušeli.
- Když se změní pravidla, zvýšit `TERMS` a okno si je nechá znovu potvrdit.
- Snímky okna pro README jsou v `docs/en` a `docs/cs`. README.md (hlavní stránka na GitHubu) je jen anglicky, README.cs.md česky, měnit vždy obojí.

## Právo (přehled, ne právní rada; prosinec 2026)

- Prohlášení „za nic neodpovídáme“ vůči poškozenému člověku nepůsobí (§ 2896 občanského zákoníku), předem se nedá vyloučit ani újma na přirozených právech (§ 2898). Slouží jen jako varování.
- Podobu člověka jde zachytit a šířit jen s jeho svolením (§ 84, § 85). Zneužití podoby k pornografii je od 1. 1. 2026 trestný čin (§ 191a trestního zákoníku).
- AI Act platí i pro otevřený software v částech 5 a 50: od 2. 12. 2026 zákaz nástrojů na intimní deepfaky bez pojistek a povinná strojově čitelná značka. Pojistky v programu proto zůstávají.
- Licence modelu LTX-Video zakazuje napodobovat lidi bez jejich souhlasu a šířit výsledky bez jasného upozornění, že je vytvořil stroj.
- GPL nedovoluje přidat závaznou podmínku k používání programu, uživatel ji smí odstranit. Omezení proto musí být v programu, ne v licenci.
- GDPR: autorům se nic neposílá, vše běží u uživatele. Kdyby někdy vznikla online verze nebo sběr dat, je to úplně jiná situace.
- Značka v metadatech je hotová. Od 0.4.2 je i neviditelný vodoznak (`engine/zvuk/znacka.py`). V obraze přežije zmenšení na 360p i kompresi, nepřežije ořez, který změní kratší stranu. V krátké řeči (pod 4 s) bývá slabý.

## Zbývá

- Podepsaná metadata (C2PA). Kodex EU je chce vedle vodoznaku, vyžadují ale certifikát, který do veřejného programu nejde schovat.

- Vyzkoušet na Windows: fotka na konci scény s velkým modelem, úprava videa, hudba na kartě.
- Karty s 6–10 GB a nad 15 GB, Linux s kartou NVIDIA.
- Hodnocení scén palcem s důvodem (obličej, ruka, předmět, pohyb) a přepočítání jedné scény. *(odloženo)*
- Oprava obličejů u lidí z textu: GFPGAN pomáhá od šířky asi 26 bodů, u menších dělá grimasu. Nejdřív ověřit licenci programu i vah pro komerční použití. Kontrola lidí na vložených obrázcích zůstává.
- Opravit místo ve videu: hotové ve 0.3.0. Zostření vyzkoušené, „Vymyslet znovu“ vyzkoušené jen s malým modelem na procesoru. Od 0.4.2 „Vymyslet znovu“ sleduje pohyb (`engine/zvuk/pohyb.py`) a dorovná okraje.
- Prostřední fotka scény pro věci, které padají nebo letí.
- Ukázkové video do README.
- Linux: ikona v nabídce aplikací a spuštění dvojklikem.
- Doplněk modelu (LoRA) na nejčastější chyby: ověřit nároky na paměť, licenci LTX a jestli jde použít s modelem Q4.
- Tlačítka ke stažení v README vedou na releases/latest/download/OpenOars.zip, aby GitHub počítal stažení. Ke každému novému release proto přilož ZIP přesně s názvem OpenOars.zip, jinak odkazy přestanou fungovat.
- Okno je rozdělené: `gui()` ve `vlastni.py` drží jen rám, společné prvky a hlídání práce, každá stránka má soubor v `engine/zvuk/window/` (new, characters, create, result, videos, editing, settings, helpdesk). Soubor má jednu funkci `add(app, win)`: `app` je hlavní program, `win` to, co si stránky sdílejí. Nahoře je vypsané, co si odkud bere. Hlavní program se v nich nikdy nehledá přes `__name__`, vždy `app`.
