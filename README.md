# pyweek-37

Motion Sickness: The Game

This is [my entry](https://pyweek.org/e/motion-sickness/) for [PyWeek 37](https://pyweek.org/37/).

Ported to the web with [pygame-ce](https://github.com/pygame-community/pygame-ce), [moderngl](https://github.com/moderngl/moderngl) and [pgweb](https://github.com/szabolcsdombi/pgweb), the same code runs on desktop and in the browser.
The original source of the entry is at [44bbd9f](https://github.com/szabolcsdombi/pyweek-37/tree/44bbd9fff00bf9b14f926563a3d32d8175b28f92).

- [Play on Itch.io](https://szabolcsdombi.itch.io/motion-sickness)

The physics is [Bullet](https://github.com/bulletphysics/bullet3) built as a C++ extension, so a desktop install needs a C++ compiler.

```
pip install -r requirements.txt
python desktop.py
```

Play in the browser:

```
podman build . -t pyweek-37 && podman run --rm -p 8000:80 pyweek-37
```

## Controls

Explode: click the cubes
Continue: <kbd>ENTER</kbd>
Menu: <kbd>ESCAPE</kbd>

## Modules

- [pygame-ce](https://github.com/pygame-community/pygame-ce)
- [pgweb](https://github.com/szabolcsdombi/pgweb)
- [moderngl](https://github.com/moderngl/moderngl)
- [bullet](https://github.com/bulletphysics/bullet3)

![](https://t.dombi.dev/t.svg?for=pyweek-37-readme)
