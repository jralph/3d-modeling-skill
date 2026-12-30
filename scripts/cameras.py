"""Sheet yaw is negative on the subject's left. Blender world azimuth has the opposite sign."""
# Each row turns towards the same side. Pair corresponding obliques in columns.
HORIZONTAL = dict(front=0, left35=-35, left54=-54, left72=-72, left=-90,
                  back=180, right35=35, right54=54, right72=72, right=90)
VERTICAL = dict(top=(0, 90), down54=(0, 54), up54=(0, -54))
ANGLES = {key: (yaw, 0) for key, yaw in HORIZONTAL.items()}
ANGLES.update(VERTICAL)
REGIONS = ('full', 'shins-feet', 'legs', 'torso', 'head')
VIEWS = [region + '-' + view for region in REGIONS
         for view in (ANGLES if region == 'full' else HORIZONTAL)]


def label(key):
    for value in ('35', '54', '72'):
        if key.endswith(value):
            return key[:-2] + ' ' + value + '°'
    return key
