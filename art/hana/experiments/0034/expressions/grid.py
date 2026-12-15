"""Read-only Cycles master check. Run in Blender as documented in README.md."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "src"))
from audit import EXPECTED_KEYS, LIMIT, require, surface

src = Path(bpy.data.filepath)
scene = bpy.context.scene
graph = bpy.context.evaluated_depsgraph_get()
model_hash = sha256(src.read_bytes()).hexdigest()
previous = json.loads((HERE.parent / "mechanic_0034.json").read_text())
require(previous["sha256"] == model_hash, "Expected the unmodified D master")
name = "Hana • expression contours"
obj = scene.objects[name]
shape = obj.data.shape_keys
blocks = list(shape.key_blocks)
basis, slots = blocks[0], blocks[1:]
require([b.name for b in blocks] == EXPECTED_KEYS, "Unexpected key layout")
require(not obj.modifiers and shape.use_relative, "Nonlinear modifier or absolute keys")
require(all(b.relative_key == basis and not b.vertex_group and not b.mute and b.value == 0
            for b in slots), "Basis-relative neutral controls required")


def check_split():
    # Prove independence of the two sets of triangles on the normalised domain.
    # The first four weights define convex combinations with the Basis.
    # Mouth adds a separate signed offset in [0,1] times its Basis delta.
    bands = []
    for idx, v in enumerate(basis.data):
        z = v.co.z
        zs = [z] + [k.data[idx].co.z for k in slots[:4]]
        mouth_dz = slots[4].data[idx].co.z - z
        low = min(zs) + min(0, mouth_dz)
        high = max(zs) + max(0, mouth_dz)
        bands.append((low, high))
    # Bound by triangle (not just vertex) so no face can bridge the gap.
    lower, upper = set(), set()
    for p in obj.data.polygons:
        if max(bands[i][1] for i in p.vertices) < 152:
            lower.update(p.vertices)
        else:
            require(min(bands[i][0] for i in p.vertices) > 152, "Triangle crosses split")
            upper.update(p.vertices)
    require(not lower & upper and len(lower | upper) == len(bands), "Ambiguous split")
    for i in upper:
        require(tuple(slots[4].data[i].co) == tuple(basis.data[i].co), "Mouth affects eyes")
    for i in lower:
        require(all(tuple(slots[j].data[i].co) == tuple(basis.data[i].co) for j in (0, 3)),
                "Blink or Focused affects lips")
    return dict(lower_vertices=len(lower), upper_vertices=len(upper),
                lower_ceiling_cm=max(bands[i][1] for i in lower),
                upper_floor_cm=min(bands[i][0] for i in upper))


def other_trees():
    trees = {}
    for o in sorted(scene.objects, key=lambda ob: ob.name):
        if o == obj or o.type not in ('MESH', 'CURVE') or 'origin_mesh' in o:
            continue
        require(not o.data.shape_keys, "Unexpected moving target")
        ev = o.evaluated_get(graph)
        m = ev.to_mesh()
        try:
            trees[o.name] = surface(ev, m)[0]
        finally:
            ev.to_mesh_clear()
    return trees


def evaluate(weights, targets):
    for key, w in zip(slots, weights, strict=True):
        key.value = w
    bpy.context.view_layer.update()
    ev = obj.evaluated_get(graph)
    m = ev.to_mesh()
    try:
        tree, pairs, _ = surface(ev, m)
        triangles = m.loop_triangles
        require(len(triangles) == 6440, "Changed tessellation count")
        hits = {n: len(h) for n, other in targets.items() if (h := tree.overlap(other))}
        minimum = min(t.area for t in triangles)
        tiny = sum(t.area < LIMIT for t in triangles)
        details = Counter()
        if pairs:
            for a, b in tree.overlap(tree):
                if a < b and set(triangles[a].vertices).isdisjoint(triangles[b].vertices):
                    materials = sorted(m.materials[triangles[i].material_index].name for i in (a, b))
                    details[' / '.join(materials)] += 1
            require(sum(details.values()) == pairs, "Incomplete pair attribution")
        return dict(self_overlap=pairs, contacts=hits, tiny=tiny, min_area_cm2=minimum,
                    material_pairs=dict(sorted(details.items())), passed=not (pairs or hits or tiny))
    finally:
        ev.to_mesh_clear()


def all_weights(n):
    for f, d, c, b in product(range(n + 1), repeat=4):
        if f + d + c + b <= n:
            for m in range(n + 1):
                yield tuple(i / n for i in (f, d, c, b, m))


def run():
    partition = check_split()
    targets = other_trees()
    report = dict(model=src.name, sha256=model_hash, blender=bpy.app.version_string,
                  keys=[k.name for k in slots], threshold_cm2=LIMIT, partition=partition,
                  other_meshes_and_curves=len(targets), excludes_render_hulls=True)
    cache = {}

    def sample(weights):
        if weights not in cache:
            cache[weights] = evaluate(weights, targets)
        return cache[weights]

    previous_cases = {}
    for pair, earlier in previous['paired_states'].items():
        values = {k: float(v) for k, v in (item.split('@') for item in pair.split('+'))}
        weights = tuple(values.get(slot.name, 0.) for slot in slots)
        state = sample(weights)
        require(all(state[k] == earlier[k] for k in ('self_overlap', 'contacts', 'tiny', 'passed')),
                'D discrepancy ' + pair)
        previous_cases[pair] = dict(in_range=earlier['in_range'], **state)
    report['repeat_pairs'] = previous_cases

    # Explicit quarter grid including simultaneous activation of all five controls.
    # For the finer grid sample representatives of every distinct deformation of
    # each half. If any representative fails, directly check every affected pose.
    for n in (4, 10):
        levels = Counter()
        failures = []
        direct = 0
        smallest = float('inf')
        for values in all_weights(n):
            f, d, c, b, m = values
            levels[sum(v > 0 for v in values)] += 1
            if n == 10:
                eye = sample((f, d, c, b, 0))
                lip = sample((0, d, c, 0, m))
                smallest = min(smallest, eye["min_area_cm2"], lip["min_area_cm2"])
                if eye['passed'] and lip['passed'] and values not in cache:
                    continue
            direct += 1
            data = sample(values)
            smallest = min(smallest, data["min_area_cm2"])
            if not data['passed']:
                failures.append(dict(weights=values, **data))
        report[f'grid_{n}'] = dict(step=1/n, total=sum(levels.values()),
                                   by_active_control_count=dict(sorted(levels.items())),
                                   direct_states=direct, min_area_cm2=smallest, failures=failures)
        print('Grid', n, sum(levels.values()), 'states;', len(failures), 'failures', flush=True)
    report['unique_blender_states'] = len(cache)
    (HERE / 'results.json').write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n')
    require(not any(report[k]['failures'] for k in ('grid_4', 'grid_10')), "Supported blend failed")


try:
    run()
finally:
    for slot in slots:
        slot.value = 0.
    bpy.context.view_layer.update()
