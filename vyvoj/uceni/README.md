# Teaching your own add-on (LoRA)

**English below** | Česky

## Česky
Tahle složka není v ZIPu s programem. Stáhni ji přes `git clone` a polož jako `vyvoj/uceni` do složky programu.

Doplněk naučí model jednu věc nebo styl, který neumí. Nic odsud neodchází, všechno běží na tvém počítači.

1. **Videa.** Do složky `videa` dej 20 až 50 krátkých videí (3 až 5 vteřin) na jedno téma: různé strany, světlo a místa, kamera v klidu. Jen svoje, nebo se souhlasem autora. **Bez lidí, značek firem a SPZ.** Videa s lidmi příprava vynechá, i tak je ale zkontroluj.
2. **`1_PRIPRAV.bat`** videa zkontroluje, nastříhá a založí `popisy.csv`.
3. **Popisy.** V `popisy.csv` (Excel) napiš ke každému klipu jednu větu, co se na něm děje. Popis rozhoduje o výsledku.
4. **`2_UCENI.bat`** učí. OpenOars musí být zavřený. Zastavit jde kdykoli přes Ctrl+C a příště to naváže.
   - `2_UCENI.bat --jmeno screeny --slovo SCREENX` = jméno doplňku a slovo, které ho v popisu připomene (program ho přidá sám)
   - `2_UCENI.bat --maly --kroky 500` = levná zkouška na malém modelu
5. Hotový doplněk je ve složce `doplnky`. Zapneš ho v **Nastavení → Doplňky**.

Doplněk platí jen pro tu velikost modelu, na které se učil: velký pro karty od 12 GB, malý pro menší. Učení velkého modelu na 12GB kartě zatím nikdo nevyzkoušel. Když se nevejde, program to napíše.

Hotový doplněk můžeš zveřejnit, platí pro něj licence LTX-Video (LICENCES.md) i s jejími zákazy.

### Učení kontroly obrazu
`3_KONTROLA.bat` změří, jak často se kontrola plete, doučí ji na 100 000 fotkách Open Images a změří ji znovu. Fotky se po použití hned mažou, stačí 8 GB místa. Nová kontrola se použije, jen když projde zkouškou líp. `--test` jen měří, `--fotek 1000000` učí na milionu. Zastavit jde kdykoli, příště to naváže.

### Učení podle kontroly (pokusné)
`4_PODLE_KONTROLY.bat` nechá model nakreslit 240 zadání, každé 4×. Kontrola vybere obrázky, kde nic nechybí, a z nich se naučí doplněk. Na konci je zkouška na věcech, které nikdy neviděl, i s kontrolou, že model jen nešidí (věci moc velké, jiný obraz, méně pohybu). Doplněk se do složky `doplnky` uloží, jen když projde, a zapneš ho sám. Obrázky k porovnání: `data_rozhodci_13b/porovnani_1.jpg`. Učí to držet se zadání, ne nové věci. OpenOars musí být zavřený, zastavit jde kdykoli.

## English
`4_PODLE_KONTROLY.bat` (experimental): the model draws 240 ideas four times each, the check picks pictures where nothing is missing and an add-on learns from them. It is kept only when it passes an exam on things it never saw.

`3_KONTROLA.bat` measures the check of the picture, teaches it on 100,000 photos of Open Images and measures it again (`--test` = only measures). The new one is used only when it passes the exam better.

An add-on teaches the model one thing or style it does not know. Nothing leaves your computer.

1. Put 20–50 short videos (3–5 s) of one topic into `videa`: your own or with consent, **no people, brands or number plates**.
2. `1_PRIPRAV.bat` checks and cuts them and creates `popisy.csv`.
3. Write one sentence about every clip into `popisy.csv`.
4. `2_UCENI.bat` teaches (close OpenOars first; Ctrl+C stops, next time it continues). `--maly` = the small model, `--jmeno`, `--slovo`, `--kroky` = name, trigger word, steps.
5. The add-on appears in `doplnky`, switch it on in **Settings → Add-ons**.

Linux: `../../engine/env/bin/python priprav.py`, then `uc.py`. Teaching the big model on a 12 GB card has not been tried yet. A published add-on is under the LTX-Video licence with its restrictions.

`secti.py` is for the author: it joins the votes and words people sent.
