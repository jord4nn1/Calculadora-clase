# calculadora jt

Calculadora hecha con Python, Kivy y KivyMD: diseño oscuro redondeado, operaciones
(+ − × ÷ ^ √ % paréntesis ±) e historial de todo lo calculado mientras la app está abierta.

## Ejecutar en la PC
```
pip install kivy==2.3.0 kivymd==1.2.0 pillow
python main.py
```

## Obtener el APK
1. Sube este proyecto a GitHub (rama `main`).
2. En la pestaña **Actions** corre el workflow **Build APK** (se ejecuta solo con cada push; la primera vez tarda ~25–40 min).
3. Descarga el `.apk` desde **Releases** (se puede bajar directo desde el teléfono) o desde el artefacto `calculadora-jt-apk` del run.
4. Instálalo en el teléfono (permite "instalar apps de orígenes desconocidos").
