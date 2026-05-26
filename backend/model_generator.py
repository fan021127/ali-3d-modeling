import numpy as np
import math

class ModelGenerator:
    def __init__(self):
        self.model_generators = {
            'vase': self._gen_vase,
            'cup': self._gen_cup,
            'bowl': self._gen_bowl,
            'table': self._gen_table,
            'chair': self._gen_chair,
            'house': self._gen_house,
            'tower': self._gen_tower,
            'lamp': self._gen_lamp,
            'phone': self._gen_phone,
            'laptop': self._gen_laptop,
            'car': self._gen_car,
            'airplane': self._gen_airplane,
            'hat': self._gen_hat,
            'ball': self._gen_ball,
            'clock': self._gen_clock,
            'guitar': self._gen_guitar
        }
    
    def generate_model(self, design):
        model_name = design.get('model', 'vase')
        variant = design.get('variant', 0)
        
        gen = self.model_generators.get(model_name, self._gen_vase)
        vertices, faces = gen(variant)
        
        vertices, faces = self._repair_mesh(vertices, faces)
        vertices, faces = self._subdivide(vertices, faces)
        vertices, faces = self._repair_mesh(vertices, faces)
        vertices = self._laplacian_smooth(vertices, faces, iterations=1)
        
        normals = self._calc_normals(vertices, faces)
        
        return {
            'vertices': vertices.tolist(),
            'faces': faces.tolist(),
            'normals': normals.tolist(),
            'vertex_count': len(vertices),
            'face_count': len(faces)
        }
    
    def _repair_mesh(self, vertices, faces):
        v_map = {}
        new_verts = []
        v_remap = {}
        
        for i, v in enumerate(vertices):
            key = (round(float(v[0]), 6), round(float(v[1]), 6), round(float(v[2]), 6))
            if key not in v_map:
                v_map[key] = len(new_verts)
                new_verts.append(list(v))
            v_remap[i] = v_map[key]
        
        new_verts = np.array(new_verts, dtype=float)
        
        seen = set()
        new_faces = []
        for f in faces:
            a, b, c = v_remap[int(f[0])], v_remap[int(f[1])], v_remap[int(f[2])]
            if a == b or b == c or a == c:
                continue
            key = tuple(sorted([a, b, c]))
            if key in seen:
                continue
            seen.add(key)
            new_faces.append([a, b, c])
        
        return new_verts, np.array(new_faces, dtype=int)
    
    def _subdivide(self, vertices, faces):
        edge_midpoints = {}
        new_verts = list(vertices.tolist())
        
        def get_edge_key(a, b):
            return (min(a, b), max(a, b))
        
        def get_midpoint(a, b):
            key = get_edge_key(a, b)
            if key in edge_midpoints:
                return edge_midpoints[key]
            mid = (vertices[a] + vertices[b]) / 2.0
            idx = len(new_verts)
            new_verts.append(mid.tolist())
            edge_midpoints[key] = idx
            return idx
        
        new_faces = []
        for f in faces:
            a, b, c = int(f[0]), int(f[1]), int(f[2])
            ab = get_midpoint(a, b)
            bc = get_midpoint(b, c)
            ca = get_midpoint(c, a)
            new_faces.append([a, ab, ca])
            new_faces.append([b, bc, ab])
            new_faces.append([c, ca, bc])
            new_faces.append([ab, bc, ca])
        
        return np.array(new_verts), np.array(new_faces, dtype=int)
    
    def _laplacian_smooth(self, vertices, faces, iterations=1, factor=0.5):
        adj = {}
        for i in range(len(vertices)):
            adj[i] = set()
        for f in faces:
            a, b, c = int(f[0]), int(f[1]), int(f[2])
            adj[a].add(b); adj[a].add(c)
            adj[b].add(a); adj[b].add(c)
            adj[c].add(a); adj[c].add(b)
        
        verts = vertices.copy()
        for _ in range(iterations):
            new_verts = verts.copy()
            for i in range(len(verts)):
                if not adj[i]:
                    continue
                neighbors = list(adj[i])
                avg = np.mean(verts[neighbors], axis=0)
                new_verts[i] = verts[i] + factor * (avg - verts[i])
            verts = new_verts
        
        return verts
    
    def _lathe(self, profile, segments=48):
        verts = []
        for i, (rx, y) in enumerate(profile):
            for j in range(segments):
                a = 2 * math.pi * j / segments
                verts.append([rx * math.cos(a), y, rx * math.sin(a)])
        
        faces = []
        for i in range(len(profile) - 1):
            for j in range(segments):
                nj = (j + 1) % segments
                v0 = i * segments + j
                v1 = i * segments + nj
                v2 = (i + 1) * segments + j
                v3 = (i + 1) * segments + nj
                faces.append([v0, v2, v1])
                faces.append([v1, v2, v3])
        
        return np.array(verts), np.array(faces)
    
    def _cap(self, verts, faces, segs, ring_idx, is_top):
        center = len(verts)
        verts_list = verts.tolist()
        faces_list = faces.tolist()
        
        cx, cy, cz = 0, verts[ring_idx * segs][1], 0
        verts_list.append([cx, cy, cz])
        
        for j in range(segs):
            nj = (j + 1) % segs
            if is_top:
                faces_list.append([center, ring_idx * segs + nj, ring_idx * segs + j])
            else:
                faces_list.append([center, ring_idx * segs + j, ring_idx * segs + nj])
        
        return np.array(verts_list), np.array(faces_list)
    
    def _box(self, x, y, z, w, h, d):
        hw, hh, hd = w / 2, h / 2, d / 2
        v = np.array([
            [x - hw, y - hh, z - hd], [x + hw, y - hh, z - hd],
            [x + hw, y + hh, z - hd], [x - hw, y + hh, z - hd],
            [x - hw, y - hh, z + hd], [x + hw, y - hh, z + hd],
            [x + hw, y + hh, z + hd], [x - hw, y + hh, z + hd]
        ])
        f = np.array([
            [0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7],
            [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6],
            [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]
        ])
        return v, f
    
    def _merge(self, meshes):
        all_v = []
        all_f = []
        offset = 0
        for v, f in meshes:
            all_v.extend(v.tolist())
            all_f.extend((f + offset).tolist())
            offset += len(v)
        return np.array(all_v), np.array(all_f)
    
    def _gen_vase(self, variant=0):
        profiles = [
            [(0.0, -1.0), (0.3, -0.95), (0.55, -0.7), (0.7, -0.3), (0.65, 0.0),
             (0.55, 0.3), (0.5, 0.6), (0.55, 0.8), (0.6, 0.9), (0.45, 0.95), (0.42, 1.0)],
            [(0.0, -1.0), (0.25, -0.95), (0.5, -0.6), (0.65, -0.2), (0.6, 0.2),
             (0.45, 0.5), (0.35, 0.7), (0.4, 0.85), (0.5, 0.95), (0.35, 1.0)],
            [(0.0, -1.0), (0.35, -0.95), (0.6, -0.7), (0.75, -0.4), (0.7, 0.0),
             (0.6, 0.3), (0.5, 0.5), (0.45, 0.7), (0.5, 0.85), (0.55, 0.95), (0.4, 1.0)],
            [(0.0, -1.0), (0.3, -0.95), (0.5, -0.5), (0.8, -0.1), (0.75, 0.3),
             (0.55, 0.6), (0.4, 0.8), (0.35, 0.9), (0.4, 1.0)]
        ]
        segs = 36
        v, f = self._lathe(profiles[variant % len(profiles)], segs)
        v, f = self._cap(v, f, segs, 0, False)
        v, f = self._cap(v, f, segs, len(profiles[variant % len(profiles)]) - 1, True)
        return v, f
    
    def _gen_cup(self, variant=0):
        outer = [
            (0.0, -0.8), (0.35, -0.78), (0.5, -0.75), (0.55, -0.5),
            (0.52, -0.2), (0.5, 0.1), (0.48, 0.4), (0.47, 0.7),
            (0.5, 0.8), (0.52, 0.85)
        ]
        inner = [
            (0.42, 0.85), (0.4, 0.8), (0.38, 0.7), (0.37, 0.4),
            (0.38, 0.1), (0.4, -0.2), (0.42, -0.45), (0.0, -0.45)
        ]
        segs = 32
        v_outer, f_outer = self._lathe(outer, segs)
        v_outer, f_outer = self._cap(v_outer, f_outer, segs, 0, False)
        
        v_inner, f_inner = self._lathe(inner, segs)
        f_inner = np.array([[f[0], f[2], f[1]] for f in f_inner.tolist()])
        v_inner, f_inner = self._cap(v_inner, f_inner, segs, len(inner) - 1, False)
        
        rim_v = []
        rim_f = []
        base_v = len(v_outer) + len(v_inner)
        
        for j in range(segs):
            nj = (j + 1) % segs
            vo = len(outer) - 1
            vi = len(inner) - 1
            rim_v.append(v_outer[vo * segs + j].tolist())
            rim_v.append(v_inner[0 * segs + j].tolist())
        
        for j in range(segs):
            nj = (j + 1) % segs
            a = base_v + j * 2
            b = base_v + nj * 2
            rim_f.append([a, b, a + 1])
            rim_f.append([a + 1, b, b + 1])
        
        all_v = np.vstack([v_outer, v_inner, np.array(rim_v)])
        all_f = np.vstack([f_outer, f_inner, np.array(rim_f)])
        
        handle_v, handle_f = self._gen_handle()
        handle_v[:, 0] += 0.6
        handle_v[:, 1] += 0.0
        
        return self._merge([(all_v, all_f), (handle_v, handle_f)])
    
    def _gen_handle(self):
        pts = 12
        segs = 8
        verts = []
        for i in range(pts):
            t = i / (pts - 1)
            angle = -math.pi * 0.3 + t * math.pi * 0.6
            cx = 0.3 * math.cos(angle)
            cy = t * 1.2 - 0.6
            r = 0.06
            for j in range(segs):
                a = 2 * math.pi * j / segs
                verts.append([cx + r * math.cos(a), cy, r * math.sin(a)])
        
        faces = []
        for i in range(pts - 1):
            for j in range(segs):
                nj = (j + 1) % segs
                v0 = i * segs + j
                v1 = i * segs + nj
                v2 = (i + 1) * segs + j
                v3 = (i + 1) * segs + nj
                faces.append([v0, v2, v1])
                faces.append([v1, v2, v3])
        
        return np.array(verts), np.array(faces)
    
    def _gen_bowl(self, variant=0):
        profiles = [
            [(0.0, -0.3), (0.25, -0.28), (0.5, -0.2), (0.65, -0.05),
             (0.7, 0.15), (0.68, 0.35), (0.62, 0.45), (0.58, 0.5)],
            [(0.0, -0.5), (0.2, -0.48), (0.4, -0.4), (0.55, -0.25),
             (0.6, -0.05), (0.58, 0.15), (0.5, 0.3), (0.45, 0.35)],
            [(0.0, -0.2), (0.3, -0.18), (0.55, -0.1), (0.65, 0.05),
             (0.7, 0.2), (0.68, 0.35), (0.65, 0.5), (0.6, 0.6)]
        ]
        segs = 32
        v, f = self._lathe(profiles[variant % len(profiles)], segs)
        v, f = self._cap(v, f, segs, 0, False)
        return v, f
    
    def _gen_table(self, variant=0):
        top_w = [1.6, 1.2, 1.4, 1.0][variant % 4]
        top_d = [0.9, 1.2, 1.0, 1.0][variant % 4]
        top_h = 0.06
        top_y = 0.0
        leg_h = [0.8, 0.7, 0.75, 0.6][variant % 4]
        leg_w = 0.06
        
        meshes = []
        
        tv, tf = self._box(0, top_y, 0, top_w, top_h, top_d)
        meshes.append((tv, tf))
        
        lx = top_w / 2 - 0.1
        lz = top_d / 2 - 0.1
        for dx, dz in [(-lx, -lz), (lx, -lz), (lx, lz), (-lx, lz)]:
            ly = top_y - top_h / 2 - leg_h / 2
            lv, lf = self._box(dx, ly, dz, leg_w, leg_h, leg_w)
            meshes.append((lv, lf))
        
        return self._merge(meshes)
    
    def _gen_chair(self, variant=0):
        meshes = []
        
        seat_w, seat_d, seat_h = 0.5, 0.5, 0.05
        seat_y = 0.45
        sv, sf = self._box(0, seat_y, 0, seat_w, seat_h, seat_d)
        meshes.append((sv, sf))
        
        back_h = [0.5, 0.6, 0.55, 0.45][variant % 4]
        back_w = 0.05
        back_y = seat_y + seat_h / 2 + back_h / 2
        bv, bf = self._box(0, back_y, -seat_d / 2 + back_w / 2, seat_w, back_h, back_w)
        meshes.append((bv, bf))
        
        leg_h = seat_y - seat_h / 2
        leg_w = 0.05
        lx = seat_w / 2 - 0.06
        lz = seat_d / 2 - 0.06
        for dx, dz in [(-lx, -lz), (lx, -lz), (lx, lz), (-lx, lz)]:
            lv, lf = self._box(dx, leg_h / 2, dz, leg_w, leg_h, leg_w)
            meshes.append((lv, lf))
        
        return self._merge(meshes)
    
    def _gen_house(self, variant=0):
        meshes = []
        
        wall_w = [1.6, 1.4, 1.8, 1.2][variant % 4]
        wall_h = [1.0, 1.2, 0.8, 1.1][variant % 4]
        wall_d = [1.2, 1.0, 1.4, 1.0][variant % 4]
        wv, wf = self._box(0, wall_h / 2, 0, wall_w, wall_h, wall_d)
        meshes.append((wv, wf))
        
        roof_h = 0.6
        roof_verts = []
        peak_y = wall_h + roof_h
        eave_y = wall_h
        
        corners = [
            (-wall_w / 2, eave_y, -wall_d / 2),
            (wall_w / 2, eave_y, -wall_d / 2),
            (wall_w / 2, eave_y, wall_d / 2),
            (-wall_w / 2, eave_y, wall_d / 2)
        ]
        roof_verts = [
            [0, peak_y, 0],
            [0, peak_y, 0],
            [corners[0][0], corners[0][1], corners[0][2]],
            [corners[1][0], corners[1][1], corners[1][2]],
            [corners[2][0], corners[2][1], corners[2][2]],
            [corners[3][0], corners[3][1], corners[3][2]]
        ]
        roof_faces = [
            [0, 2, 3], [0, 3, 4],
            [1, 5, 2], [1, 4, 5],
            [0, 4, 5], [0, 5, 1],
            [0, 3, 2], [1, 2, 5]
        ]
        meshes.append((np.array(roof_verts), np.array(roof_faces)))
        
        door_w, door_h = 0.25, 0.5
        door_y = door_h / 2
        dv, df = self._box(0, door_y, wall_d / 2 + 0.01, door_w, door_h, 0.02)
        meshes.append((dv, df))
        
        return self._merge(meshes)
    
    def _gen_tower(self, variant=0):
        meshes = []
        segments = 24
        
        levels = [3, 4, 3, 5][variant % 4]
        base_r = 0.6
        level_h = 0.4
        
        for i in range(levels):
            r = base_r * (1 - i * 0.12)
            y = i * level_h
            
            profile = [(0, y), (r, y), (r, y + level_h * 0.9), (r * 0.85, y + level_h)]
            v, f = self._lathe(profile, segments)
            v, f = self._cap(v, f, segments, 0, False)
            meshes.append((v, f))
        
        top_y = levels * level_h
        spire_h = 0.5
        spire_profile = [(0, top_y), (0.15, top_y), (0.02, top_y + spire_h)]
        sv, sf = self._lathe(spire_profile, segments)
        sv, sf = self._cap(sv, sf, segments, 0, False)
        meshes.append((sv, sf))
        
        return self._merge(meshes)
    
    def _gen_lamp(self, variant=0):
        meshes = []
        
        base_profile = [(0, -0.8), (0.4, -0.78), (0.45, -0.72), (0.4, -0.65), (0, -0.65)]
        bv, bf = self._lathe(base_profile, 24)
        bv, bf = self._cap(bv, bf, 24, 0, False)
        meshes.append((bv, bf))
        
        pole_v, pole_f = self._box(0, -0.1, 0, 0.06, 1.0, 0.06)
        meshes.append((pole_v, pole_f))
        
        shade_profiles = [
            [(0.05, 0.45), (0.3, 0.48), (0.5, 0.6), (0.6, 0.8), (0.55, 0.85)],
            [(0.05, 0.45), (0.4, 0.48), (0.45, 0.65), (0.35, 0.85), (0.3, 0.88)],
            [(0.05, 0.45), (0.25, 0.48), (0.4, 0.55), (0.55, 0.7), (0.5, 0.85)],
            [(0.05, 0.45), (0.2, 0.48), (0.5, 0.55), (0.5, 0.8), (0.45, 0.85)]
        ]
        sv, sf = self._lathe(shade_profiles[variant % 4], 24)
        sv, sf = self._cap(sv, sf, 24, 0, False)
        sv, sf = self._cap(sv, sf, 24, len(shade_profiles[variant % 4]) - 1, True)
        meshes.append((sv, sf))
        
        return self._merge(meshes)
    
    def _gen_phone(self, variant=0):
        meshes = []
        w, h, d = 0.38, 0.75, 0.04
        
        body_v, body_f = self._box(0, 0, 0, w, h, d)
        meshes.append((body_v, body_f))
        
        screen_w, screen_h = w * 0.88, h * 0.82
        sv, sf = self._box(0, 0.02, d / 2 + 0.005, screen_w, screen_h, 0.005)
        meshes.append((sv, sf))
        
        cam_v, cam_f = self._box(0, h / 2 - 0.06, -d / 2 - 0.01, 0.06, 0.06, 0.015)
        meshes.append((cam_v, cam_f))
        
        return self._merge(meshes)
    
    def _gen_laptop(self, variant=0):
        meshes = []
        
        base_w, base_d, base_h = 0.7, 0.5, 0.03
        bv, bf = self._box(0, 0, 0, base_w, base_h, base_d)
        meshes.append((bv, bf))
        
        screen_w, screen_h, screen_d = 0.66, 0.46, 0.02
        angle = [110, 100, 120, 105][variant % 4] * math.pi / 180
        
        sx = 0
        sy = base_h / 2 + screen_h / 2 * math.sin(angle - math.pi / 2)
        sz = -base_d / 2 + screen_h / 2 * math.cos(angle - math.pi / 2)
        
        sv, sf = self._box(sx, sy, -base_d / 2, screen_w, screen_d, 0.005)
        
        rot_v = []
        for v in sv:
            x, y, z = v
            dy = y - base_h / 2
            dz = z - (-base_d / 2)
            ry = dy * math.cos(angle) - dz * math.sin(angle)
            rz = dy * math.sin(angle) + dz * math.cos(angle)
            rot_v.append([x, base_h / 2 + ry, -base_d / 2 + rz])
        
        meshes.append((np.array(rot_v), sf))
        
        return self._merge(meshes)
    
    def _gen_car(self, variant=0):
        meshes = []
        
        body_w, body_h, body_d = 1.6, 0.35, 0.7
        bv, bf = self._box(0, 0.25, 0, body_w, body_h, body_d)
        meshes.append((bv, bf))
        
        cabin_w = body_w * 0.5
        cabin_h = 0.3
        cabin_d = body_d * 0.85
        cv, cf = self._box(0.05, 0.25 + body_h / 2 + cabin_h / 2, 0, cabin_w, cabin_h, cabin_d)
        meshes.append((cv, cf))
        
        hood_w = body_w * 0.25
        hv, hf = self._box(body_w * 0.3, 0.25 + body_h / 2 + 0.05, 0, hood_w, 0.1, body_d * 0.9)
        meshes.append((hv, hf))
        
        trunk_w = body_w * 0.2
        tv, tf = self._box(-body_w * 0.3, 0.25 + body_h / 2 + 0.03, 0, trunk_w, 0.06, body_d * 0.85)
        meshes.append((tv, tf))
        
        for dx, dz in [(0.5, 0.35), (0.5, -0.35), (-0.5, 0.35), (-0.5, -0.35)]:
            wv, wf = self._gen_wheel()
            wv[:, 0] += dx
            wv[:, 2] += dz
            meshes.append((wv, wf))
        
        return self._merge(meshes)
    
    def _gen_wheel(self):
        r = 0.12
        w = 0.06
        segs = 16
        verts = []
        for s in [-1, 1]:
            for i in range(segs):
                a = 2 * math.pi * i / segs
                verts.append([r * math.cos(a), s * w / 2, r * math.sin(a)])
        
        faces = []
        for i in range(segs):
            ni = (i + 1) % segs
            faces.append([i, i + segs, ni])
            faces.append([ni, i + segs, ni + segs])
            faces.append([i, ni, segs])
            faces.append([i + segs, 2 * segs, ni + segs])
        
        return np.array(verts), np.array(faces)
    
    def _gen_airplane(self, variant=0):
        meshes = []
        
        fuselage_r = 0.12
        fuselage_l = 2.0
        segs = 16
        nose_profile = [(0, -fuselage_l / 2), (fuselage_r * 0.3, -fuselage_l / 2 + 0.1),
                        (fuselage_r, -fuselage_l / 2 + 0.3), (fuselage_r, 0)]
        nose_v, nose_f = self._lathe(nose_profile, segs)
        nose_v, nose_f = self._cap(nose_v, nose_f, segs, 0, False)
        meshes.append((nose_v, nose_f))
        
        body_profile = [(fuselage_r, 0), (fuselage_r, fuselage_l / 2 - 0.3),
                        (fuselage_r * 0.8, fuselage_l / 2), (0, fuselage_l / 2)]
        bv, bf = self._lathe(body_profile, segs)
        bv, bf = self._cap(bv, bf, segs, len(body_profile) - 1, True)
        meshes.append((bv, bf))
        
        wing_v, wing_f = self._gen_wing(0.8, 0.3, 0.02)
        meshes.append((wing_v, wing_f))
        
        tail_v, tail_f = self._gen_wing(0.3, 0.2, 0.02)
        tail_v[:, 0] *= 1.5
        tail_v[:, 1] -= fuselage_l / 2 - 0.15
        meshes.append((tail_v, tail_f))
        
        stab_v, stab_f = self._gen_fin(0.15, 0.2, 0.02)
        stab_v[:, 1] -= fuselage_l / 2 - 0.1
        meshes.append((stab_v, stab_f))
        
        return self._merge(meshes)
    
    def _gen_wing(self, span, chord, thick):
        verts = [
            [0, 0, 0], [0, 0, span], [chord, 0, span * 0.6],
            [chord, 0, 0], [0, thick, 0], [0, thick, span],
            [chord, thick, span * 0.6], [chord, thick, 0]
        ]
        faces = [
            [0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6],
            [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]
        ]
        return np.array(verts), np.array(faces)
    
    def _gen_fin(self, height, chord, thick):
        verts = [
            [0, 0, 0], [0, height, 0], [0, height, chord * 0.3],
            [0, 0, chord], [thick, 0, 0], [thick, height, 0],
            [thick, height, chord * 0.3], [thick, 0, chord]
        ]
        faces = [
            [0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6],
            [0, 4, 5], [0, 5, 1], [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]
        ]
        return np.array(verts), np.array(faces)
    
    def _gen_hat(self, variant=0):
        meshes = []
        
        brim_profile = [(0, -0.5), (0.65, -0.48), (0.75, -0.42), (0.7, -0.38), (0, -0.38)]
        bv, bf = self._lathe(brim_profile, 24)
        bv, bf = self._cap(bv, bf, 24, 0, False)
        meshes.append((bv, bf))
        
        crown_profiles = [
            [(0.45, -0.38), (0.5, -0.35), (0.52, 0.0), (0.48, 0.2), (0.35, 0.3), (0, 0.32)],
            [(0.45, -0.38), (0.55, -0.35), (0.55, 0.0), (0.5, 0.15), (0.4, 0.22), (0, 0.25)],
            [(0.45, -0.38), (0.48, -0.3), (0.5, 0.05), (0.45, 0.25), (0.3, 0.35), (0, 0.38)],
            [(0.45, -0.38), (0.52, -0.32), (0.5, 0.1), (0.42, 0.28), (0.3, 0.32), (0, 0.35)]
        ]
        cv, cf = self._lathe(crown_profiles[variant % 4], 24)
        cv, cf = self._cap(cv, cf, 24, len(crown_profiles[variant % 4]) - 1, True)
        meshes.append((cv, cf))
        
        return self._merge(meshes)
    
    def _gen_ball(self, variant=0):
        r = [0.5, 0.6, 0.45, 0.55][variant % 4]
        segs = 24
        rings = 12
        verts = []
        for i in range(rings + 1):
            phi = math.pi * i / rings
            for j in range(segs):
                theta = 2 * math.pi * j / segs
                verts.append([r * math.sin(phi) * math.cos(theta),
                             r * math.cos(phi),
                             r * math.sin(phi) * math.sin(theta)])
        
        faces = []
        for i in range(rings):
            for j in range(segs):
                nj = (j + 1) % segs
                v0 = i * segs + j
                v1 = i * segs + nj
                v2 = (i + 1) * segs + j
                v3 = (i + 1) * segs + nj
                if i > 0:
                    faces.append([v0, v2, v1])
                if i < rings - 1:
                    faces.append([v1, v2, v3])
        
        return np.array(verts), np.array(faces)
    
    def _gen_clock(self, variant=0):
        meshes = []
        
        face_r = [0.6, 0.55, 0.5, 0.65][variant % 4]
        face_d = 0.08
        
        segs = 36
        rim_profile = [(0, -face_d / 2), (face_r, -face_d / 2), (face_r, face_d / 2), (0, face_d / 2)]
        rv, rf = self._lathe(rim_profile, segs)
        rv, rf = self._cap(rv, rf, segs, 0, False)
        rv, rf = self._cap(rv, rf, segs, len(rim_profile) - 1, True)
        meshes.append((rv, rf))
        
        for i in range(12):
            angle = 2 * math.pi * i / 12
            mx = face_r * 0.8 * math.cos(angle)
            my = face_r * 0.8 * math.sin(angle)
            mv, mf = self._box(mx, face_d / 2 + 0.005, my, 0.04, 0.01, 0.015)
            meshes.append((mv, mf))
        
        hour_len = face_r * 0.5
        hv, hf = self._box(0, face_d / 2 + 0.015, 0, 0.03, 0.02, hour_len)
        meshes.append((hv, hf))
        
        min_len = face_r * 0.7
        mv, mf = self._box(0, face_d / 2 + 0.02, 0, 0.02, 0.02, min_len)
        meshes.append((mv, mf))
        
        return self._merge(meshes)
    
    def _gen_guitar(self, variant=0):
        meshes = []
        
        body_r = 0.35
        body_y = -0.3
        segs = 24
        body_profile = [(0, body_y - 0.4), (body_r * 0.8, body_y - 0.35),
                        (body_r, body_y - 0.1), (body_r, body_y + 0.1),
                        (body_r * 0.9, body_y + 0.3), (body_r * 0.7, body_y + 0.4),
                        (0, body_y + 0.42)]
        bv, bf = self._lathe(body_profile, segs)
        bv, bf = self._cap(bv, bf, segs, 0, False)
        bv, bf = self._cap(bv, bf, segs, len(body_profile) - 1, True)
        meshes.append((bv, bf))
        
        neck_w, neck_d, neck_h = 0.1, 0.06, 0.8
        nv, nf = self._box(0, body_y + 0.42 + neck_h / 2, 0, neck_w, neck_h, neck_d)
        meshes.append((nv, nf))
        
        head_w, head_h = 0.14, 0.25
        hv, hf = self._box(0, body_y + 0.42 + neck_h + head_h / 2, 0, head_w, head_h, 0.04)
        meshes.append((hv, hf))
        
        return self._merge(meshes)
    
    def _calc_normals(self, vertices, faces):
        normals = np.zeros_like(vertices, dtype=float)
        for face in faces:
            v0, v1, v2 = vertices[face[0]], vertices[face[1]], vertices[face[2]]
            n = np.cross(v1 - v0, v2 - v0)
            l = np.linalg.norm(n)
            if l > 0:
                n /= l
            normals[face[0]] += n
            normals[face[1]] += n
            normals[face[2]] += n
        
        lens = np.linalg.norm(normals, axis=1, keepdims=True)
        lens[lens == 0] = 1
        return normals / lens
    
    def export_obj(self, vertices, faces):
        lines = ["# 3D Model - Design3D\n"]
        for v in vertices:
            lines.append(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        lines.append("\n")
        for f in faces:
            lines.append(f"f {f[0]+1} {f[1]+1} {f[2]+1}\n")
        return ''.join(lines)