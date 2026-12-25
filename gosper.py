"""
The Gosper curve, also known as Peano-Gosper Curve, named after Bill
Gosper, also known as the flowsnake (a spoonerism of snowflake), is
a space-filling curve.

It is a fractal object similar in its construction to the dragon curve
and the Hilbert curve.


Examples of use:

python gosper.py --help
python gosper.py 6
python gosper.py 6 -o gosper_6.svg
python gosper.py 6 -o gosper_6.gif
"""

from argparse import ArgumentParser, ArgumentTypeError
from io import BytesIO
from math import atan, cos, sin


def create_gosper_fractal(max_level=6):
    '''
    Return the description of all recursion levels, from 0 to max_level
    '''
    if max_level < 0:
        raise ValueError('max_level must be zero or positive')

    # Segment type and directions for pattern 1
    t1 = 'abbaaab'
    d1 = [0, 5, 3, 4, 0, 0, 1]

    # Segment type and directions for pattern 2
    t2 = 'abbbaab'
    d2 = [1, 0, 0, 4, 3, 5, 0]

    res = {0: {'s': 7.0**0.5, 't': ['a'], 'd': [0]}}
    # Iterate on all level, creating each new level with the previous one
    for level in range(1, max_level + 1):
        res[level] = {'s': res[level - 1]['s'] * (1.0/(7.0**.5)),
                      't': [],
                      'd': []}
        for e, d in zip(res[level - 1]['t'], res[level - 1]['d']):
            res[level]['t'].extend(t1 if e == 'a' else t2)
            # New directions are relative to the parent segment direction
            res[level]['d'].extend((d + i) % 6 for i in (d1 if e == 'a' else d2))
    return res


def generate_level(level):
    '''
    convert the formal description of a level to a x, y curve
    '''
    # k1, k2 = cos(pi/3), sin(pi/3)
    k1, k2 = +0.5, +3.0**0.5 / 2.0
    d_cos = {0: +1.0, 1: +k1, 2: -k1, 3: -1.0, 4: -k1, 5: +k1}
    d_sin = {0: +0.0, 1: +k2, 2: +k2, 3: +0.0, 4: -k2, 5: -k2}
    scale = level['s']
    n = len(level['d']) + 1
    x, y = [0] * n, [0] * n
    for i, d in enumerate(level['d']):
        x[i + 1] = x[i] + scale * d_cos[d]
        y[i + 1] = y[i] + scale * d_sin[d]
    return x, y


def _draw_level(max_level=6, showAllLevel=False, grid=False, tile=False):
    '''
    create a matplotlib figure of the curve
    '''
    import matplotlib.pyplot as plt

    def shift(offset, values):
        return [offset + v for v in values]

    def rotated_level(level):
        x, y = generate_level(res[level])
        c, s = cos(level * alpha), sin(level * alpha)
        return ([c * xx - s * yy for xx, yy in zip(x, y)],
                [s * xx + c * yy for xx, yy in zip(x, y)])

    alpha = atan((3**0.5) / 5.0)
    res = create_gosper_fractal(max_level)
    fig, ax = plt.subplots()
    width = 7.0**0.5
    if showAllLevel:
        x_offset = 0.5
        for i in range(max_level, -1, -1):
            xr, yr = rotated_level(i)
            ax.plot(shift((width + x_offset) * i, xr), yr,
                    linewidth=0.5, color='C' + str(i))
        ax.axis([-0.5, (width + x_offset) * (max_level + 1), -2.5, 1])
    else:
        xr, yr = rotated_level(max_level)
        if tile:
            for i in range(-2, 3):
                ax.plot(shift(i * width, xr), yr,
                        linewidth=0.5, color='C' + str(i + 2))
            height = width * 3**0.5 * 0.5
            for i in range(-2, 2):
                for dy in (height, -height):
                    ax.plot(shift(width * (i + 0.5), xr), shift(dy, yr),
                            linewidth=0.5, color='C' + str(i + 5))
            ax.axis([-0.5 - 2 * width, 3 * width + 0.5, -5.0, 3.0])
        else:
            ax.plot(xr, yr, linewidth=0.5, color='k')
            ax.axis([-0.5, width + 0.5, -2.5, 1])
    ax.set_aspect(1)
    if grid:
        ax.grid(True)
    else:
        ax.axis('off')
    return fig


def plot_level(max_level=6, showAllLevel=False, filename=None,
               grid=False, tile=False):
    '''
    display the curve on screen, or save it if a filename is provided
    '''
    import matplotlib.pyplot as plt

    fig = _draw_level(max_level, showAllLevel=showAllLevel,
                      grid=grid, tile=tile)
    if filename:
        fig.savefig(filename)
        plt.close(fig)
    else:
        plt.show()


def create_animated_gif(maxRecursionLevel=6, filename='gosper_curve.gif',
                        grid=False, tile=False):
    '''
    create an animation going from level 0 to maxRecursionLevel and back
    '''
    import matplotlib.pyplot as plt
    from PIL import Image

    frames = []
    for level in range(maxRecursionLevel + 1):
        fig = _draw_level(level, grid=grid, tile=tile)
        buffer = BytesIO()
        fig.savefig(buffer, format='png')
        plt.close(fig)
        frames.append(Image.open(buffer).convert('RGB'))
    frames += frames[-2::-1]
    frames[0].save(filename, format='GIF', save_all=True,
                   append_images=frames[1:], duration=1200, loop=0)


def _recursion_level(value):
    level = int(value)
    if level < 0:
        raise ArgumentTypeError('level must be zero or positive')
    return level


def main(argv=None):
    parser = ArgumentParser(description='Generate a gosper fractal curve')
    pa = parser.add_argument
    pa('level', type=_recursion_level,
       help='number of recursion levels. A reasonable value is 6')
    pa('-t', '--tile', action='store_true',
       help='create a tiling of the generated curve')
    pa('-a', '--all', action='store_true',
       help='display all levels (disables tiling)')
    pa('-o', '--output', default=None,
       help='name of the generated file (a .gif name creates an animation). '
            'If not provided, the result is displayed on screen')
    pa('-g', '--grid', action='store_true',
       help='display a grid')
    args = parser.parse_args(argv)
    if args.output and args.output.lower().endswith('.gif'):
        create_animated_gif(maxRecursionLevel=args.level,
                            filename=args.output,
                            grid=args.grid,
                            tile=args.tile)
    else:
        plot_level(args.level,
                   showAllLevel=args.all,
                   filename=args.output,
                   grid=args.grid,
                   tile=args.tile)


if __name__ == '__main__':
    main()
