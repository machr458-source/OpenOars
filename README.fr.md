<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**Des vidéos IA à partir d'une phrase.** D'une phrase (et d'une image, si tu veux) naît une courte vidéo avec voix, musique et sons. Tout est calculé par **ton propre ordinateur** : pas de compte, pas de frais, rien n'est envoyé. Le programme ne va en ligne que pour les modèles et pour demander une nouvelle version (désactivable).

[English](README.en.md) | [Čeština](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | **Français** | [Polski](README.pl.md)

## [⬇️ Télécharger OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Toujours la dernière version testée, ZIP de 6 Mo pour Windows et Linux. Décompresse-le et ouvre `START.bat` ou `start.sh`.

La fenêtre est en français. Le guide complet est en [anglais](README.en.md).

> **Version alpha.** Certaines choses peuvent encore ne pas marcher.

| | |
|---|---|
| ![](docs/en/simple.png) | ![](docs/en/done.png) |

## Ce qu'il te faut

- Windows 10 ou 11, Linux x86-64 (expérimental)
- NVIDIA ou AMD (ROCm) dès 6 Go, **12 Go recommandés**. Sans carte, le processeur calcule, très lentement.
- environ 50 Go libres sur le disque

## Démarrage

1. [Télécharge le ZIP](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) et décompresse-le.
2. Windows : lance `START.bat`. Linux : `bash start.sh`. Le premier démarrage télécharge environ 5 Go, les modèles suivent avec la première vidéo.
3. Écris ce qui doit se passer et clique sur **Créer la vidéo**.

## Utiliser les nouvelles fonctions

🧪 = expérimental

| | |
|---|---|
| **Un store ou une porte de garage en mouvement** | écris-le : « maison blanche, le store screen descend lentement », « la porte de garage s'ouvre » |
| **Changer quelque chose dans une vidéo finie 🧪** | **Modifier la vidéo** → choisis la vidéo → « ajoute des nuages dans le ciel », « enlève la table ». Vidéos OpenOars seulement, 20 s au plus. |
| **Choisir l'endroit à la main 🧪** | **Modifier la vidéo** → **Voix, musique, sons, réparer un endroit** → **Réparer une zone** |
| **Comparer la vidéo au texte 🧪** | automatique ; pour désactiver : **Détaillé** → **Surveiller la description** |
| **Image plus nette et plus calme** | **Détaillé** → **Fluidité** → **24 images par seconde** |
| **Utiliser une extension (LoRA)** | **Réglages** → **Extensions (LoRA)** → **Ajouter une extension** |
| **Grand modèle avec 8–10 Go 🧪** | **Réglages** → **Utiliser le grand modèle** (16 Go de RAM) |
| **Le laisser apprendre la nuit 🧪** | **Réglages** → **Apprentissage de nuit** |

## Des limites voulues

Le programme refuse les images de personnes et la nudité. Chaque vidéo porte une marque IA invisible. Tu es responsable de ce que tu crées. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md)

## Licence

OpenOars : **GPL-3.0-or-later**. Les modèles ont leurs propres licences, voir [LICENCES.md](LICENCES.md).
