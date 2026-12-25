# Gosper Curve

This repository contains elements to create
[Gosper curves](https://en.wikipedia.org/wiki/Gosper_curve),
that are recursive space filling curves.

Install the dependencies with

    pip install -r requirements.txt

Here are some command line examples that can be used to
create the images presented below

    python gosper.py --help
    python gosper.py 6
    python gosper.py 6 -o gosper_6.svg
    python gosper.py 6 -o gosper_6.gif

An output name ending in `.gif` creates an animation going from level 0
to the requested level and back. The `-t` option tiles the curve, `-a`
displays all levels side by side and `-g` displays a grid.

![Alt text](https://upload.wikimedia.org/wikipedia/commons/c/c1/Gosper_6.gif)

![Alt text](https://upload.wikimedia.org/wikipedia/commons/4/48/Gosper_6_tile.gif)

## Tests

    pip install pytest
    python -m pytest
