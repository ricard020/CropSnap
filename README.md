# CropSnap | Herramienta de Recorte de Imagenes

<img src="assets/logo/logo-png.png" width="200" alt="CropSnap Logo">

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)

CropSnap es una aplicacion de escritorio avanzada para el recorte de imagenes, con soporte para arrastrar y soltar (Drag and Drop) y controles intuitivos de edicion.

## Vista Previa

![Captura de pantalla](assets/images/screenshot.png)

## Caracteristicas Principales

- **Arrastrar y Soltar:** Importa imagenes simplemente soltandolas en la ventana.
- **Recorte Preciso:** Seleccion manual de area con previsualizacion en tiempo real.
- **Control de Zoom:** Soporte para acercar y alejar imagenes mediante teclado y mouse.
- **Guardado Rapido:** Exportacion directa de las areas recortadas con alta calidad.

## Requisitos

- Python 3.8 o superior.
- Librerias listadas en `requirements.txt`.

## Instalacion

1. Clona el repositorio o descarga los archivos.
2. Abre una terminal en la carpeta del proyecto.
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Uso

1. Ejecuta la aplicacion:
   ```bash
   python main.py
   ```
2. Arrastra una imagen a la aplicacion.
3. Define el area de recorte con el mouse.
4. Presiona el boton de recortar para guardar el resultado.

## Estructura del Proyecto

```text
Recortar imagenes/
├── main.py                    # Punto de entrada
├── requirements.txt           # Dependencias (Pillow, tkinterdnd2)
├── assets/                    # Iconos y logos
├── src/                       # Codigo fuente
│   ├── gui/                   # Interfaz con soporte DND
│   ├── logic/                 # Motor de procesamiento de imagen
│   └── utils/                 # Helpers de sistema
```

## Tecnologias Utilizadas

- [Python](https://www.python.org/)
- [Tkinter](https://docs.python.org/3/library/tkinter.html) - GUI
- [Pillow](https://python-pillow.org/) - Procesamiento de archivos de imagen
- [TkinterDnD2](https://github.com/pmgagne/tkinterdnd2) - Soporte para Drag and Drop

## Licencia

Este proyecto es de uso libre para propositos educativos y personales.

## Autor

- **Ricardo** - [GitHub](https://github.com/[tu-usuario])
