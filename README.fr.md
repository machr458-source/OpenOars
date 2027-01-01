<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=version&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Tests](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=tests)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![License GPL-3.0](https://img.shields.io/badge/licence-GPL--3.0-blue)](LICENSE)
[![Free](https://img.shields.io/badge/prix-gratuit-brightgreen)](#ce-quil-sait-faire)
[![Windows and Linux](https://img.shields.io/badge/syst%C3%A8me-Windows%20%7C%20Linux-0078D6)](#ce-quil-te-faut)
[![NVIDIA, AMD or no card](https://img.shields.io/badge/GPU-NVIDIA%20%7C%20AMD%20%7C%20sans%20carte-76B900)](#ce-quil-te-faut)
[![Runs on your computer](https://img.shields.io/badge/fonctionne-en%20local-8A2BE2)](#confidentialité-et-licence)
[![Alpha version](https://img.shields.io/badge/%C3%A9tat-alpha-orange)](https://github.com/machr458-source/OpenOars/issues)

**Écris une phrase et obtiens une courte vidéo avec voix, musique et sons.**<br>
Tout est calculé par ton propre ordinateur : gratuit, sans compte, tes vidéos restent chez toi.

### [⬇️ Télécharger OpenOars](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Démarrage](#démarrage) · [Ce qu’il sait faire](#ce-quil-sait-faire) · [Ce qu’il te faut](#ce-quil-te-faut) · [Guide (en anglais)](docs/HOWTO.md) · [Signaler un bug](https://github.com/machr458-source/OpenOars/issues)

<sub>[English](README.md) · [Čeština](README.cs.md) · [Deutsch](README.de.md) · [Español](README.es.md) · **Français** · [Polski](README.pl.md)</sub>

</div>

![Une porte de garage et un volet roulant s’ouvrent](docs/demo.jpg)
*« La porte du garage s’ouvre et une voiture rouge est à l’intérieur. » · « Des volets roulants blancs montent lentement. » Images de deux vidéos créées par le programme.*

| Écris | Regarde | Demande |
|---|---|---|
| ![Écris](docs/en/simple.png) | ![Regarde](docs/en/done.png) | ![Demande](docs/en/help.png) |

> **Version alpha.** Des choses peuvent encore mal se passer. Dans le programme, clique sur **Signaler l’erreur**, ou écris-nous dans les [Issues](https://github.com/machr458-source/OpenOars/issues).

## Démarrage

1. Télécharge le ZIP et décompresse-le.
2. Windows : ouvre `START.bat`. Linux : ouvre `start.sh`.
3. Écris ce qui doit se passer et clique sur **Créer la vidéo**.

Le premier démarrage télécharge environ 5 Go de programmes, les modèles suivent avec la première vidéo. Windows peut signaler un éditeur inconnu, car le programme n’a pas de signature payante : **Informations complémentaires** → **Exécuter quand même**, seulement si tu l’as téléchargé depuis cette page. Pour le désinstaller, supprime le dossier.

## Ce qu’il sait faire

- **Vidéo à partir d’un texte ou d’une photo**, jusqu’à 3 minutes en plusieurs scènes, jusqu’en 4K.
- **Voix** en 7 langues, **musique** et **sons**, le tout selon la description.
- **Images** à partir d’un texte, même sur un ordinateur sans carte graphique.
- **Modifications** d’une vidéo terminée avec des mots simples : « coupe à 5 secondes », « ajoute des nuages dans le ciel ».
- **Aide** qui dit ce qui n’a pas marché et refait la vidéo.
- **Simple, Personnalisé et Pro** : un seul bouton, ou tout à la main.

[Tout ce qu’il sait faire, et comment (en anglais)](docs/HOWTO.md)

**Nouveautés de la 0.6 :** une première image nette par FLUX pour chaque scène, deux essais par défaut, l’aide, le même personnage dans plusieurs scènes, une musique et des sons améliorés, et environ 470 choses de plus dont le programme connaît l’apparence.

## Ce qu’il te faut

| | |
|---|---|
| Système | Windows 10 ou 11, ou Linux x86-64 (expérimental) |
| Carte graphique | NVIDIA avec 6 Go ou plus, **12 Go recommandés**. AMD est nouveau et expérimental : Radeon RX 7000 et RX 9000 sous Windows 11 avec le pilote le plus récent, ou une Radeon sous Linux. Sans carte, une image prend quelques minutes et les vidéos sont très lentes. |
| Mémoire et disque | 16 Go de RAM, environ 50 Go libres. Pour les images seules, 8 Go de RAM suffisent. |

Cinq secondes de vidéo prennent très approximativement 5 à 10 minutes sur une RTX 3060 12 Go, moins avec un seul essai.

## Limites volontaires

- Les photos avec des personnes sont refusées, pour que personne n’anime de vraies personnes. Décris quelqu’un avec des mots et le programme l’invente.
- La nudité et les contenus sexuels sont refusés.
- Chaque vidéo porte une marque invisible indiquant qu’elle a été faite avec l’IA. Elle ne dit rien sur toi.

Merci de garder cela si tu construis sur ce projet. **Tu es responsable de ce que tu crées** : respecte les droits des autres et ne présente pas les vidéos comme de vraies images.

## Confidentialité et licence

Le programme se connecte à internet seulement pour les modèles, les bibliothèques, les nouvelles versions et un rapport que tu envoies toi-même. En anglais : [Confidentialité](PRIVACY.md) · [Règles d’utilisation](ACCEPTABLE-USE.md) · [Avertissement](DISCLAIMER.md)

OpenOars est sous licence **GPL-3.0-or-later**, sans aucune garantie. Les modèles ont leurs propres licences, voir [LICENCES.md](LICENCES.md). Avec les réglages par défaut, les résultats peuvent aussi être utilisés commercialement.

Pour les développeurs : les tests sont dans `vyvoj/tests/test_all.py`, les notes dans [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (en tchèque).
