# deadpixel

Play a video in your terminal using ten characters, from a space for the darkest pixels to `@` for the brightest.

![Skull rendered in green ASCII](assets/preview.gif)

## Run it

On Windows, [download the ZIP](https://github.com/duldularmar/deadpixel/archive/refs/heads/main.zip), extract it and double-click `demo.bat` with Python installed. Pick **2** and press **Enter** at the file prompt for the skull demo. You can also drop a photo or video onto the launcher.

From a terminal, run these commands inside the project folder with a Python virtual environment active.

```sh
python -m pip install -r requirements.txt
python deadpixel.py assets/skull.mp4 --green
```

## Controls

`Space` pauses playback, `C` cycles colors and `Q` quits. Use `+` and `-` to change video speed. Videos play without audio.

Run `python deadpixel.py` for the menu or pass a file path or `cam` directly.

```sh
python deadpixel.py assets/skull.png -w 72 --color violet
python deadpixel.py assets/skull.png -w 100 > art.txt
python deadpixel.py cam --color rgb
```

`-w` sets the width in characters. Try `-w 60` if the output lags or `--invert` for a light background. Color options are `classic`, `matrix`, `amber`, `violet` and `rgb`.
