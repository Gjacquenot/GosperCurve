from math import atan, cos, hypot, sin

import matplotlib
import pytest
from PIL import Image

import gosper

matplotlib.use('Agg')


@pytest.mark.parametrize('level', range(6))
def test_curve_is_self_avoiding(level):
    description = gosper.create_gosper_fractal(level)[level]
    x, y = gosper.generate_level(description)
    points = {(round(xx, 6), round(yy, 6)) for xx, yy in zip(x, y)}
    assert len(x) == len(points) == 7**level + 1


@pytest.mark.parametrize('level', range(6))
def test_curve_end_point(level):
    description = gosper.create_gosper_fractal(level)[level]
    x, y = gosper.generate_level(description)
    angle = level * atan(3**0.5 / 5)
    c, s = cos(angle), sin(angle)
    assert hypot(c * x[-1] - s * y[-1] - 7**0.5,
                 s * x[-1] + c * y[-1]) < 1e-9


def test_negative_level_is_rejected(capsys):
    with pytest.raises(ValueError):
        gosper.create_gosper_fractal(-1)
    with pytest.raises(SystemExit):
        gosper.main(['-1'])
    assert 'zero or positive' in capsys.readouterr().err


@pytest.mark.parametrize('options', [[], ['-a'], ['-t'], ['-g']])
def test_image_output(tmp_path, options):
    output = tmp_path / 'curve.png'
    gosper.main(['2', '-o', str(output)] + options)
    with Image.open(output) as image:
        assert image.format == 'PNG'


def test_animated_gif(tmp_path):
    folder = tmp_path / 'with space'
    folder.mkdir()
    output = folder / 'curve.gif'
    gosper.main(['2', '-o', str(output)])
    with Image.open(output) as image:
        assert image.n_frames == 5
        assert image.info['duration'] == 1200
        assert image.info['loop'] == 0
    # No intermediate file is left behind
    assert list(folder.iterdir()) == [output]
