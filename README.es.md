<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**Vídeos con IA a partir de una frase.** De una frase (y, si quieres, una imagen) sale un vídeo corto con voz, música y sonidos. Todo lo calcula **tu propio ordenador**: sin cuenta, sin pagos y sin subir nada. Solo se conecta para descargar los modelos y preguntar por una versión nueva (se puede desactivar).

[English](README.en.md) | [Čeština](README.md) | [Deutsch](README.de.md) | **Español** | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ Descargar OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Siempre la última versión probada, ZIP de 20 MB para Windows y Linux. Descomprímelo y abre `START.bat` o `start.sh`.

La ventana está en español. La guía completa está en [inglés](README.en.md).

> **Versión alfa.** Algunas cosas aún pueden fallar.

| | |
|---|---|
| ![](docs/en/simple.png) | ![](docs/en/done.png) |

## Qué necesitas

- Windows 10 u 11, Linux x86-64 (experimental)
- NVIDIA o AMD (ROCm) desde 6 GB, **12 GB recomendados**. Sin tarjeta calcula el procesador, muy despacio.
- unos 50 GB libres en el disco

## Inicio

1. [Descarga el ZIP](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) y descomprímelo.
2. Windows: abre `START.bat`. Linux: `bash start.sh`. La primera vez se descargan unos 5 GB; los modelos llegan con el primer vídeo.
3. Escribe qué debe pasar y pulsa **Crear vídeo**.

## Cómo usar las funciones nuevas

🧪 = experimental

| | |
|---|---|
| **Una persiana o puerta de garaje en movimiento** | escríbelo: «casa blanca, el estor exterior baja despacio», «la puerta del garaje se abre» |
| **Cambiar algo en un vídeo terminado 🧪** | **Editar vídeo** → elige el vídeo → «añade nubes al cielo», «quita la mesa». Solo vídeos de OpenOars, hasta 20 s. |
| **Elegir el lugar a mano 🧪** | **Editar vídeo** → **Voz, música, sonidos, reparar una zona** → **Reparar una zona** |
| **Comparar el vídeo con el texto 🧪** | funciona solo; para desactivarlo: **Detallado** → **Vigilar la descripción** |
| **Imagen más nítida y tranquila** | **Detallado** → **Fluidez** → **24 fotogramas por segundo** |
| **Usar un complemento (LoRA)** | **Ajustes** → **Complementos (LoRA)** → **Añadir complemento** |
| **Modelo grande con 8–10 GB 🧪** | **Ajustes** → **Usar el modelo grande** (16 GB de RAM) |
| **Que aprenda por la noche 🧪** | **Ajustes** → **Aprendizaje nocturno** |

## Límites a propósito

El programa rechaza imágenes con personas y desnudos. Cada vídeo lleva una marca invisible de IA. Eres responsable de lo que creas. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md)

## Licencia

OpenOars: **GPL-3.0-or-later**. Los modelos tienen sus propias licencias, mira [LICENCES.md](LICENCES.md).
