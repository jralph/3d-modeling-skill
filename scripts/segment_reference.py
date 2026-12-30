"""Prepare a single-component mask from an existing alpha, mask or colour difference."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from detail import need


def read_mask(path, size):
    with Image.open(path) as im:
        need(im.size == size and im.mode in ('1', 'L'), 'Supply a native-size greyscale mask')
        return np.asarray(im.convert('L')) >= 128


def segment(image, source, mask=None, cutoff=None, threshold=5, seed=None, fill=False):
    """Do not infer a semantic mask. Component isolation and filling are explicit."""
    if source == 'external':
        region = read_mask(mask, image.size)
    elif source == 'alpha':
        need('A' in image.getbands(), 'Missing source alpha')
        region = np.asarray(image.getchannel('A')) >= 128
    else:
        need(source == 'red-minus-blue', 'Unknown segmentation rule')
        rgb = np.asarray(image.convert('RGB'), np.int16)
        region = rgb[..., 0]-rgb[..., 2] > threshold
    if cutoff is not None:
        need(type(cutoff) is int and 0 < cutoff <= image.height, 'Invalid bottom cut')
        region[cutoff:] = False
    if seed is not None:
        x,y = seed
        need(type(x) is int and type(y) is int and 0 <= x < image.width and
             0 <= y < image.height and region[y,x], 'Seed must be inside component')
        labels, _ = ndi.label(region)
        region = labels == labels[y,x]
    if fill:
        region = ndi.binary_fill_holes(region)
    need(region.any() and not region.all(), 'Empty or full mask')
    return region


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('image', type=Path)
    p.add_argument('output', type=Path)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--alpha', action='store_true')
    g.add_argument('--mask', type=Path)
    g.add_argument('--red-minus-blue', type=int)
    p.add_argument('--cutoff', type=int, help='Exclude rows from this y coordinate')
    p.add_argument('--seed', nargs=2, type=int, metavar=('X','Y'))
    p.add_argument('--fill', action='store_true', help='Fill enclosed holes only if solid')
    a = p.parse_args()
    with Image.open(a.image) as im:
        source = 'external' if a.mask else 'alpha' if a.alpha else 'red-minus-blue'
        m = segment(im,source,a.mask,a.cutoff,a.red_minus_blue,a.seed,a.fill)
    with a.output.open('xb') as out:
        Image.fromarray(m.astype(np.uint8)*255).save(out, format='PNG')
