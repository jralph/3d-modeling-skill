"""Registered image evidence. These heuristics do not recover metric 3D shape."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image

PALETTE = np.array([[0,0,0], [35,234,124], [255,48,48], [42,132,255],
                    [255,209,28], [255,255,255]], dtype='f')


def classify(ref, model, valid, uncertain, radius):
    """Bidirectional local matching, with undirected angles and local run support."""
    result = np.zeros(valid.shape, 'uint8')
    power = np.zeros(valid.shape, 'f')
    for a, b, code in ((ref, model, 3), (model, ref, 2)):
        ia = tuple(np.nonzero((a['straight'] >= .21) & valid))
        ib = tuple(np.nonzero((b['straight'] >= .21) & valid))
        if not ia[0].size:
            continue
        weight = a['straight'][ia]
        labels = np.full(weight.shape, code, dtype='uint8')
        if ib[0].size:
            dist, idx = cKDTree(np.column_stack(ib)).query(np.column_stack(ia), k=[1,2,3,4,5,6,7,8])
            j = idx.clip(0, ib[0].size-1)
            delta = np.abs((a['direction'][ia][:,None] - b['direction'][ib][j]+90)%180-90)
            length = np.abs(a['span'][ia][:,None]-b['span'][ib][j])
            strength = np.abs(weight[:,None]-b['straight'][ib][j])
            near = dist <= 3*radius
            good = (dist <= radius) & (delta <= 18) & (length <= .48) & (strength <= .40)
            labels[near.any(1)] = 4
            labels[good.any(1)] = 1
            # Adjacent unrelated features are not evidence of correspondence.
            labels[(~((delta <= 55) & near).any(1)) & (dist[:,0] > radius)] = code
        labels[uncertain[ia] | (weight < .255)] = 5
        take = weight >= power[ia]
        dst = tuple(i[take] for i in ia)
        result[dst], power[dst] = labels[take], weight[take]
    return result, power


def relief(rgb, scale):
    """Two-scale shape-from-shading proxy under the same frontal light assumption."""
    luma = rgb @ np.array([.2126,.7152,.0722],dtype='f')
    fields = []
    for width in (2.5, 5.0):
        sigma = width*scale
        height = nd.gaussian_filter(luma, sigma)
        slope = np.stack(np.gradient(height),axis=-1)*sigma/32
        n = np.dstack((-slope,np.ones_like(height)))
        n /= np.linalg.norm(n,axis=2,keepdims=True)
        fields.append(sigma*np.sqrt(sum((np.gradient(n,axis=i)**2).sum(2) for i in (0,1))))
    return fields


def compare(images, masks, maps, size, folder):
    rgb = {k: np.array(images[k].resize(size),dtype='f') for k in ('reference','grey')}
    scale = max(.55, min(size)/540)
    common = masks['reference'] & masks['grey']
    valid = nd.binary_erosion(common,iterations=max(3, round(5*scale)))
    # Colour changes and unsupported interior edges may be paint or lighting.
    colour = np.ptp(rgb['reference'], axis=2)
    pigment = nd.gaussian_gradient_magnitude(colour, max(.85,scale)) > 5
    normal = nd.maximum_filter(maps['normals']['straight'],size=5)
    uncertain = nd.maximum_filter(pigment,size=3) | ((normal < .11) & (maps['grey']['straight']>.21))
    labels, weight = classify(maps['reference'],maps['grey'],valid,uncertain, max(2,round(3*scale)))
    border = (masks['reference'] | masks['grey']) & ~valid
    ambiguous = border & (np.maximum(maps['reference']['straight'],maps['grey']['straight'])>.21)
    labels[ambiguous] = 5
    lines = PALETTE[labels]*(.45+.55*np.minimum(1,weight/.68))[...,None]
    lines[labels==5] = 255
    Image.fromarray(lines.astype('uint8')).save(folder/'relative-lines.png')
    r, g = (relief(rgb[k],scale) for k in ('reference','grey'))
    delta = np.array(g)-np.array(r)
    diff = delta.mean(0)
    inside = nd.binary_erosion(common,iterations=round(10*scale))
    active = inside & (np.max(r+g,axis=0)>.06)
    weak = (~inside | nd.maximum_filter(pigment,size=5) |
            (np.abs(delta[0]-delta[1])>.21) | (delta[0]*delta[1]<-.002))
    c = np.zeros_like(labels)
    c[active] = 1
    c[active & (diff>.085)] = 2
    c[active & (diff<-.085)] = 3
    colour = PALETTE[c]*(.55+.45*np.minimum(1,np.abs(diff)/.33))[...,None]
    colour[(weak | ~active) & (masks['reference'] | masks['grey'])] = 123
    Image.fromarray(colour.astype('uint8')).save(folder/'relative-form.png')
    return dict(line_pixels=dict(zip(('none','matched','extra','missing','shifted','uncertain'),
                                      np.bincount(labels.ravel(),minlength=6).tolist())),
                form_method='two-scale apparent relief only, unknown light and albedo',
                form_supported_pixels=int((active & ~weak).sum()))
