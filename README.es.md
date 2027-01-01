<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=versi%C3%B3n&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Tests](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=pruebas)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![License GPL-3.0](https://img.shields.io/badge/licencia-GPL--3.0-blue)](LICENSE)
[![Free](https://img.shields.io/badge/precio-gratis-brightgreen)](#qué-sabe-hacer)
[![Windows and Linux](https://img.shields.io/badge/sistema-Windows%20%7C%20Linux-0078D6)](#qué-necesitas)
[![NVIDIA, AMD or no card](https://img.shields.io/badge/GPU-NVIDIA%20%7C%20AMD%20%7C%20sin%20tarjeta-76B900)](#qué-necesitas)
[![Runs on your computer](https://img.shields.io/badge/funciona-en%20tu%20PC-8A2BE2)](#privacidad-y-licencia)
[![Alpha version](https://img.shields.io/badge/estado-alfa-orange)](https://github.com/machr458-source/OpenOars/issues)

**Escribe una frase y obtén un vídeo corto con voz, música y sonidos.**<br>
Todo lo calcula tu propio ordenador: gratis, sin cuenta, tus vídeos se quedan contigo.

### [⬇️ Descargar OpenOars](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Inicio](#inicio) · [Qué sabe hacer](#qué-sabe-hacer) · [Qué necesitas](#qué-necesitas) · [Guía (en inglés)](docs/HOWTO.md) · [Informar de un error](https://github.com/machr458-source/OpenOars/issues)

<sub>[English](README.md) · [Čeština](README.cs.md) · [Deutsch](README.de.md) · **Español** · [Français](README.fr.md) · [Polski](README.pl.md)</sub>

</div>

![Se abren una puerta de garaje y una persiana](docs/demo.jpg)
*«La puerta del garaje se abre y dentro hay un coche rojo.» · «Las persianas blancas suben despacio.» Imágenes de dos vídeos hechos con el programa.*

| Escribe | Mira | Pregunta |
|---|---|---|
| ![Escribe](docs/en/simple.png) | ![Mira](docs/en/done.png) | ![Pregunta](docs/en/help.png) |

> **Versión alfa.** Algo todavía puede fallar. En el programa pulsa **Informar del error** o escríbenos en [Issues](https://github.com/machr458-source/OpenOars/issues).

## Inicio

1. Descarga el ZIP y descomprímelo.
2. Windows: abre `START.bat`. Linux: abre `start.sh`.
3. Escribe qué debe pasar y pulsa **Crear vídeo**.

El primer inicio descarga unos 5 GB de programas; los modelos llegan con el primer vídeo. Windows puede avisar de un editor desconocido, porque el programa no tiene una firma de pago: **Más información** → **Ejecutar de todas formas**, solo si lo descargaste de esta página. Para desinstalarlo, borra la carpeta.

## Qué sabe hacer

- **Vídeo a partir de texto o de una foto**, hasta 3 minutos con varias escenas, hasta 4K.
- **Voz** en 7 idiomas, **música** y **sonidos**, todo según la descripción.
- **Imágenes** a partir de texto, incluso en un ordenador sin tarjeta gráfica.
- **Cambios** en un vídeo terminado con palabras sencillas: «recorta a 5 segundos», «añade nubes al cielo».
- **Ayuda** que dice qué salió mal y vuelve a hacer el vídeo.
- **Sencillo, A medida y Pro**: un solo botón o todo a mano.

[Todo lo que sabe hacer y cómo (en inglés)](docs/HOWTO.md)

**Novedades de la 0.6:** una primera imagen nítida de FLUX para cada escena, dos intentos por defecto, la ayuda, el mismo personaje en varias escenas, mejor música y sonidos, y unas 470 cosas más cuyo aspecto conoce el programa.

## Qué necesitas

| | |
|---|---|
| Sistema | Windows 10 u 11, o Linux x86-64 (experimental) |
| Tarjeta gráfica | NVIDIA con 6 GB o más, **se recomiendan 12 GB**. AMD es nuevo y experimental: Radeon RX 7000 y RX 9000 en Windows 11 con el controlador más reciente, o una Radeon en Linux. Sin tarjeta, una imagen tarda unos minutos y los vídeos van muy lentos. |
| Memoria y disco | 16 GB de RAM, unos 50 GB libres. Solo para imágenes bastan 8 GB de RAM. |

Cinco segundos de vídeo tardan muy aproximadamente de 5 a 10 minutos en una RTX 3060 de 12 GB, menos con un solo intento.

## Límites a propósito

- Se rechazan las fotos con personas, para que nadie anime a personas reales. Describe a una persona con palabras y el programa inventa una.
- Se rechazan los desnudos y el contenido sexual.
- Cada vídeo lleva una marca invisible de que se hizo con IA. No dice nada sobre ti.

Por favor, consérvalo si construyes sobre el proyecto. **Tú eres responsable de lo que creas**: respeta los derechos de los demás y no presentes los vídeos como grabaciones reales.

## Privacidad y licencia

El programa se conecta a internet solo para los modelos, las bibliotecas, las versiones nuevas y un informe que envíes tú. En inglés: [Privacidad](PRIVACY.md) · [Uso aceptable](ACCEPTABLE-USE.md) · [Aviso legal](DISCLAIMER.md)

OpenOars tiene la licencia **GPL-3.0-or-later**, sin ninguna garantía. Los modelos tienen sus propias licencias, consulta [LICENCES.md](LICENCES.md). Con los ajustes predeterminados, los resultados también se pueden usar con fines comerciales.

Para desarrolladores: las pruebas están en `vyvoj/tests/test_all.py` y las notas en [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (en checo).
