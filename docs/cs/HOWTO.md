# Jak používat OpenOars

[English](../HOWTO.md) | **Čeština** · [Zpět na hlavní stránku](../../README.cs.md)

🧪 = pokusné, hlášení se hodí.

| Chci… | Udělej |
|---|---|
| **vědět, proč video dopadlo takhle** | **Poradna**: „Proč nemá zvuk?“, „Proč je rozmazané?“ Odpověď je z poznámek k tvému videu. |
| **nechat video opravit** 🧪 | **Poradna** → napiš vlastními slovy, co je špatně, třeba „loď je moc malá“ → **Opravit a udělat znovu** |
| **stejnou postavu ve všech scénách** 🧪 | **+ Postavy** → popiš ji, vyber obrázek a ve scénách pak piš její jméno |
| **ať je to rychlejší** | **Profi** → **Obraz**: jeden pokus místo dvou a bez prvního obrázku od FLUXu |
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

## Všechno, co umí

- **Video z textu nebo z obrázku** až 1344 × 768 (nebo Full HD a 4K, doostřené malým AI modelem). Malé obličeje vymyšlených lidí dopočítá znovu a podrobněji. Vestavěný slovník asi 1100 věcí řekne modelu, jak opravdu vypadají („liška“ → oranžová srst, černé nohy…). Můžeš načíst doplňky (LoRA) a [naučit vlastní](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md).
- **Videa do 3 minut složená ze scén.** Každá scéna (nejvýš 20 vteřin, délku můžeš nechat na programu) má vlastní text a když chceš, i vlastní fotku na začátku a na konci. Scéna bez fotky buď navazuje na předchozí, nebo začne střihem.
- **Jednoduchý, Vlastní a Profi**: text a jedno tlačítko; nebo formát, kvalita až 4K, řeč, hudba a vlastní zvuky; nebo všechno ručně.
- **Klip ze záběrů**: Moje videa → Spojit do klipu spojí záběry s přechody a tvojí písničkou.
- **Filmový nebo realistický** vzhled, vyhlazené hrany a jemné doostření. Okno ukazuje vždy jednu věc: zadání, tvorbu, nebo hotové video.
- **Rady při psaní**: co se často nepovede, a tlačítka pro kameru, světlo, počasí a styl.
- **Nahlášení** chyby nebo nápadu jedním klikem, bez účtu. Odešle se jen text, který předem vidíš, a uvidí ho jen autor programu. Samo od sebe hlášení nikdy neodejde.
- **Řeč** česky, slovensky, anglicky, německy, polsky, španělsky a francouzsky. Hlas se vybere podle kontextu.
- **Hudbu**: stačí napsat „v pozadí hraje veselá hospodská hudba“.
- **Zvuky** podle popisu.
- **Jen obrázek**: místo videa jedna fotka, kterou můžeš potom tlačítkem rozhýbat. Kreslí ji FLUX a poprvé stáhne jen asi 5 GB. Jde to i bez grafické karty s 8 GB paměti, jeden obrázek pak trvá asi 3 až 10 minut, na slabém dvoujádrovém notebooku i přes 20 minut, a je menší (896 × 512, s 8 GB paměti 640 × 384).
- **Malá AI dopíše scénu** (místo, světlo, pohyb), když je zadání krátké. Co dopsala, vidíš u zadání a můžeš to změnit, smazat nebo celé vypnout. Běží v tvém počítači, poprvé stáhne 4,5 GB.
- **Učí se z vlastních pokusů**: po náčrtu kontrola řekne, co chybí, zkusí se jiný popis a program si zapíše, který u které věci pomohl. Příště tím začne.
- **Úprava hotového videa**: zkrácení, změna řeči, hlasů, hudby, zvuků a hlasitosti bez nového počítání obrazu. Původní video zůstává.
- **Oprava jednoho místa**: označíš ho myší a napíšeš, co tam má být. Přepočítá se jen tahle část, větší a podrobněji, a vloží se zpět s měkkými okraji. Když se věc hýbe, oprava jde s ní. Jen u videí z OpenOars.
- **Učí se z tvých úprav**: když uděláš stejnou změnu dvakrát, zeptá se, jestli to tak má dělat i příště. Naučené zůstává jen v počítači (`engine/pouceni.json`) a v Nastavení se dá zapomenout nebo celé učení vypnout.
- **Úpravy podle textu**: u hotového videa stiskni **Úpravy videa** a napiš třeba „ořízni na prvních 5 sekund, zrychli 2×, vypni zvuk, přidej titulek "Ahoj"“. Originál zůstane.
- **Přehledný průběh**: kroky, procenta, odpočet a náhled. Při stahování je vidět, co se stahuje, kolik už je hotovo a jak dlouho to potrvá. Po restartu se naváže tam, kde to skončilo.
- **Nastavení podle grafické karty.**
