import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import sys
import time

import cv2


SHADES = ' .:-=+*#%@'
ASSETS = Path(__file__).parent / 'assets'
RESET = '\033[0m'
COLORS = {'matrix': '\033[92m', 'classic': RESET, 'amber': '\033[38;2;255;180;60m',
          'violet': '\033[38;2;181;140;255m', 'rgb': ''}
PRESETS = list(COLORS)


def to_ascii(frame, width, invert, color=None):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    height, original_width = gray.shape

    # A terminal character is roughly twice as tall as it is wide.
    rows = max(1, round(height / original_width * width / 2))
    small = cv2.resize(gray, (width, rows), interpolation=cv2.INTER_AREA)
    shades = SHADES[::-1] if invert else SHADES
    if color == 'rgb':
        pixels = cv2.resize(frame, (width, rows), interpolation=cv2.INTER_AREA)

    lines = []
    for y, row in enumerate(small):
        line = ''
        for x, pixel in enumerate(row):
            index = int(pixel) * len(shades) // 256
            if color == 'rgb' and shades[index] != ' ':
                b, g, r = pixels[y, x]
                line += f'\033[38;2;{r};{g};{b}m'
            line += shades[index]
        lines.append(line)
    art = '\n'.join(lines)
    return COLORS[color] + art + RESET if color else art


@contextmanager
def keyboard(enabled):
    if not enabled:
        yield lambda: ''
    elif os.name == 'nt':
        import msvcrt
        yield lambda: msvcrt.getwch().lower() if msvcrt.kbhit() else ''
    else:
        import select
        import termios
        import tty
        original = termios.tcgetattr(sys.stdin)
        try:
            tty.setcbreak(sys.stdin)
            yield lambda: sys.stdin.read(1).lower() if select.select([sys.stdin], [], [], 0)[0] else ''
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, original)


def clock(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f'{minutes:02}:{seconds:02}'


def fit(frame, width):
    columns, rows = shutil.get_terminal_size()
    height, pixels = frame.shape[:2]
    return max(1, min(width, columns - 1, int((rows - 4) * 2 * pixels / height)))


def play(source, width, invert, color):
    camera = source == 'cam'
    video = cv2.VideoCapture(0 if camera else source)
    terminal = sys.stdout.isatty()
    try:
        ok, frame = video.read()
        if not ok:
            raise ValueError(f'Could not open {source}. Check the file or camera.')

        fps = video.get(cv2.CAP_PROP_FPS) or 30
        total = 0 if camera else int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        number = 1
        paused = False
        speed = 1.0
        if terminal:
            print('\033[2J\033[?25l', end='')  # clear screen and hide cursor
        with keyboard(terminal and sys.stdin.isatty()) as read_key:
            while ok:
                start = time.perf_counter()
                if terminal:
                    size = fit(frame, width)
                    art = to_ascii(frame, size, invert, color)
                    rows = art.count('\n') + 1
                    limit = max(1, shutil.get_terminal_size().columns - 1)
                    state = 'PAUSED' if paused else ('LIVE' if camera else f'{speed:g}x')
                    status = f'{state}  {color.upper()}  {size}x{rows}  {fps:g} FPS'
                    bar = ''
                    if total > 0:
                        status += f'  {clock(number / fps)} / {clock(total / fps)}'
                        bar = ('#' * round(limit * number / total)).ljust(limit, '-')
                    keys = 'Q quit  SPACE pause  C color' + ('' if camera else '  +/- speed')
                    screen = [*art.split('\n'), status[:limit], bar[:limit], keys[:limit]]
                    print('\033[H' + '\033[K\n'.join(screen) + '\033[J', end='', flush=True)
                else:
                    print(to_ascii(frame, width, invert))

                while True:
                    key = read_key()
                    if key == 'q':
                        return
                    if key == ' ':
                        paused = not paused
                    elif key == 'c':
                        color = PRESETS[(PRESETS.index(color) + 1) % len(PRESETS)]
                    elif key in ('+', '=', '-') and not camera:
                        speed = max(0.25, min(4, speed + (-0.25 if key == '-' else 0.25)))
                    if paused and key:
                        break  # redraw the same frame with the new settings
                    remaining = 1 / (fps * speed) - (time.perf_counter() - start)
                    if not paused and (camera or remaining <= 0):
                        ok, frame = video.read()
                        number += 1
                        break
                    time.sleep(0.02 if paused else min(remaining, 0.02))
    except KeyboardInterrupt:
        pass
    finally:
        video.release()
        if terminal:
            print('\033[0m\033[?25h')  # restore color and cursor


def image_file(source):
    if not Path(source).is_file():
        raise ValueError(f'File not found: {source}')
    image = cv2.imread(source)
    if image is None:
        raise ValueError('Could not read this image.')
    return image


def menu(width, invert, color):
    while True:
        print('\033[2J\033[H' + COLORS['matrix'] + '''
  ▄▀▀▄ █▀▀ ▄▀█ █▀▄ █▀█ █ ▀▄▀ █▀▀ █
  █▄▄▀ ██▄ █▀█ █▄▀ █▀▀ █ █░█ ██▄ █▄▄''' + RESET)
        print(f'  deadpixel   /   {color.upper()}   /   {width} columns')
        print('  -----------------------------------')
        print('  [1] Render image     [4] Export text')
        print('  [2] Play video       [5] Settings')
        print('  [3] Live webcam      [0] Exit')
        choice = input('\n  > ').strip()
        try:
            if choice == '0':
                return
            if choice == '5':
                print('  ' + '   '.join(f'{i} {name}' for i, name in enumerate(PRESETS, 1)))
                preset = input('  Color number [Enter to keep] > ').strip()
                if preset:
                    if not preset.isdecimal() or not 1 <= int(preset) <= len(PRESETS):
                        raise ValueError(f'Choose a color from 1 to {len(PRESETS)}.')
                    color = PRESETS[int(preset) - 1]
                value = input('  Width [Enter to keep] > ').strip()
                if value:
                    if not value.isdecimal() or not 1 <= int(value) <= 1000:
                        raise ValueError('Choose a width from 1 to 1000.')
                    width = int(value)
                if input(f'  Invert is {invert}. Toggle? [y/N] > ').lower() == 'y':
                    invert = not invert
                continue
            if choice == '3':
                play('cam', width, invert, color)
                continue
            if choice not in ('1', '2', '4'):
                continue
            demo = 'skull.mp4' if choice == '2' else 'skull.png'
            path = input(f'  File [Enter for {demo}] > ').strip().strip('"')
            source = path or str(ASSETS / demo)
            if choice == '2':
                if not Path(source).is_file():
                    raise ValueError(f'File not found: {source}')
                play(source, width, invert, color)
                continue
            image = image_file(source)
            if choice == '1':
                print('\033[2J\033[H' + to_ascii(image, fit(image, width), invert, color))
            else:
                name = input('  Save image as [art.txt] > ').strip().strip('"') or 'art.txt'
                with open(name, 'x', encoding='utf-8') as output:
                    output.write(to_ascii(image, width, invert) + '\n')
                print('  Saved', Path(name).resolve())
        except (OSError, ValueError, cv2.error) as error:
            print(' ', error)
        input('  Press Enter to return ')


def main():
    parser = argparse.ArgumentParser(description='Turn images and video into ASCII art.')
    parser.add_argument('source', nargs='?', help='image, video, or cam')
    parser.add_argument('--color', choices=PRESETS)
    parser.add_argument('-w', '--width', type=int, help='number of characters per row')
    parser.add_argument('--invert', action='store_true', help='for light backgrounds')
    parser.add_argument('--green', action='store_true', help='use green terminal text')
    args = parser.parse_args()

    if args.width is not None and args.width < 1:
        parser.error('width must be positive')
    width = args.width or min(120, max(1, shutil.get_terminal_size().columns - 1))
    if os.name == 'nt' and sys.stdout.isatty():
        os.system('')  # enable terminal escape codes on Windows

    color = 'matrix' if args.green else args.color
    if not args.source and sys.stdin.isatty() and sys.stdout.isatty():
        menu(width, args.invert, color or 'matrix')
        return
    args.source = args.source or str(ASSETS / 'skull.mp4')
    if args.source != 'cam':
        if not Path(args.source).is_file():
            parser.error(f'file not found: {args.source}')
        if Path(args.source).suffix.lower() not in ('.gif', '.webp'):
            image = cv2.imread(args.source)
            if image is not None:
                print(to_ascii(image, width, args.invert, color if sys.stdout.isatty() else None))
                return
    play(args.source, width, args.invert, color or 'classic')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
    except (ValueError, cv2.error) as error:
        sys.exit(str(error))
