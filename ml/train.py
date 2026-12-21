"""Small nearest-centroid fault classifier. Each run is an independent synthetic machine."""

import json
import math
import random
from pathlib import Path

rng = random.Random(72)
centres = {
    "Normal": [0, 0, 0],
    "Thermal overload": [3, 0, 0],
    "Bearing wear": [0, 3, 0],
    "Cooling loss": [3, 0, 3],
    "Pressure surge": [0, 0, 3],
}


def sample(n):
    return [
        (k, [rng.gauss(x, 0.8) for x in v])
        for k, v in centres.items()
        for _ in range(n)
    ]


train = sample(120)
model = {
    k: [round(sum(x[i] for y, x in train if y == k) / 120, 4) for i in range(3)]
    for k in centres
}
test = sample(50)
correct = sum(min(model, key=lambda k: math.dist(model[k], x)) == y for y, x in test)
Path("ml/model.json").write_text(json.dumps(model, indent=2))
print(f"{correct}/{len(test)} held-out synthetic snapshots classified correctly")
