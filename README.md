<h1 align="center">deadpixel</h1>
<p align="center">Turn photos, videos and live webcam feeds into ASCII art in your terminal.</p>
<p align="center">
  <img src="assets/preview.gif" width="680" alt="A green ASCII skull moves its eyes and jaw in a dark terminal">
</p>

## Play the demo

**Windows** · Install [Python](https://www.python.org/downloads/), [download the ZIP](https://github.com/duldularmar/deadpixel/archive/refs/heads/main.zip) and extract it. Double-click `demo.bat`. The first launch installs OpenCV in a local virtual environment. Choose **2**, then press **Enter** at the file prompt to play the skull animation. Press **C** to cycle colors.

You can also drag a photo or video onto `demo.bat`.

**From a terminal** · Run these commands with Python 3.13 and Git installed. On macOS or Linux, use `python3` if needed.

```sh
git clone https://github.com/duldularmar/deadpixel.git
cd deadpixel
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in bash or zsh.

```sh
python -m pip install -r requirements.txt
python deadpixel.py
```

## Playback controls

| Key | Action |
| --- | --- |
| `Space` | Pause or resume |
| `C` | Cycle through Matrix, Classic, Amber, Violet and RGB |
| `+` / `-` | Adjust video speed from 0.25× to 4× |
| `Q` | Stop playback |

Videos play without sound. The status line shows the source frame rate. RGB uses the original pixel colors and works best in a true-color terminal.

## Command line

Pass a file path or `cam` to skip the menu.

```sh
python deadpixel.py assets/skull.mp4 --green
python deadpixel.py assets/skull.png -w 72 --color violet
python deadpixel.py assets/skull.png -w 100 > art.txt
python deadpixel.py cam --color rgb
```

Use `-w` to set the width in characters and `--invert` for a light background. If playback lags, try `-w 60` and a single color. The menu also lets you export an image as plain text with **4** or change settings for the current session with **5**.

## How it works

The renderer lives in [`to_ascii()`](deadpixel.py). OpenCV converts each frame to grayscale and resizes it to a grid. Since terminal characters are roughly twice as tall as they are wide, the renderer halves the row count to keep the picture in proportion.

Each pixel has a brightness from 0 to 255. This maps it to one of ten characters, from a blank space to `@`.

```python
shades = ' .:-=+*#%@'
character = shades[int(pixel) * len(shades) // 256]
```

Video repeats the same steps for each frame and moves the cursor back to the top before printing again.
