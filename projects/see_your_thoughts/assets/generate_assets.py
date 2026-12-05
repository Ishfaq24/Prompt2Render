import trimesh
import numpy as np
import os

ASSETS_DIR = r"c:\projects\Prompt2Render\projects\see_your_thoughts\assets"
os.makedirs(ASSETS_DIR, exist_ok=True)

def generate_human_bust():
    """Generates an aesthetic stylized anatomical 3D human bust."""
    # 1. Cranium (stretched sphere)
    cranium = trimesh.creation.icosphere(subdivisions=4, radius=0.95)
    cranium.apply_scale([0.85, 1.05, 1.15])
    cranium.apply_translation([0, 0, 0.4])
    
    # 2. Face / Jaw (tapered ellipsoid)
    jaw = trimesh.creation.icosphere(subdivisions=3, radius=0.7)
    jaw.apply_scale([0.75, 0.85, 0.9])
    jaw.apply_translation([0, -0.25, 0.0])
    
    # 3. Neck (cylinder)
    neck = trimesh.creation.cylinder(radius=0.45, height=1.1, sections=32)
    neck.apply_translation([0, -0.05, -0.7])
    
    # 4. Shoulders / Chest (horizontal curved box)
    shoulders = trimesh.creation.box(extents=[2.4, 0.9, 0.6])
    shoulders.apply_translation([0, 0, -1.2])
    
    # Combine
    bust = trimesh.util.concatenate([cranium, jaw, neck, shoulders])
    bust = bust.convex_hull
    # Smooth vertices
    trimesh.smoothing.filter_laplacian(bust, lamb=0.5, iterations=4)
    
    path = os.path.join(ASSETS_DIR, "human_bust.obj")
    bust.export(path)
    print(f"Generated human bust: {path} ({len(bust.vertices)} vertices)")
    return bust

def generate_floating_island():
    """Generates a miniature floating mountain terrain island."""
    # Base disc / cone
    nx, ny = 40, 40
    x = np.linspace(-1.5, 1.5, nx)
    y = np.linspace(-1.5, 1.5, ny)
    xv, yv = np.meshgrid(x, y)
    r = np.sqrt(xv**2 + yv**2)
    
    # Procedural mountain height using multi-frequency octaves
    mask = np.clip(1.0 - r / 1.5, 0, 1) ** 1.5
    z = (
        0.7 * np.sin(2.5 * xv) * np.cos(2.5 * yv) +
        0.35 * np.cos(5.0 * xv + 1.2) * np.sin(5.0 * yv) +
        0.18 * np.sin(9.0 * xv) * np.cos(9.0 * yv)
    ) * mask
    
    # Create triangle mesh
    vertices = []
    faces = []
    v_idx = {}
    for i in range(nx):
        for j in range(ny):
            idx = len(vertices)
            v_idx[(i, j)] = idx
            vertices.append([xv[i, j], yv[i, j], z[i, j]])
            
    for i in range(nx - 1):
        for j in range(ny - 1):
            if r[i, j] < 1.45:
                v1 = v_idx[(i, j)]
                v2 = v_idx[(i+1, j)]
                v3 = v_idx[(i, j+1)]
                v4 = v_idx[(i+1, j+1)]
                faces.append([v1, v2, v3])
                faces.append([v2, v4, v3])
                
    # Add bottom cone / stalactite root
    bottom_tip = [0, 0, -1.2]
    tip_idx = len(vertices)
    vertices.append(bottom_tip)
    
    # Connect edge vertices to tip
    edge_indices = []
    for i in range(nx):
        for j in range(ny):
            if 1.3 < r[i, j] < 1.5:
                edge_indices.append(v_idx[(i, j)])
                
    for k in range(len(edge_indices) - 1):
        faces.append([edge_indices[k], edge_indices[k+1], tip_idx])
        
    terrain = trimesh.Trimesh(vertices=vertices, faces=faces)
    terrain.fix_normals()
    path = os.path.join(ASSETS_DIR, "floating_island.obj")
    terrain.export(path)
    print(f"Generated floating island: {path} ({len(terrain.vertices)} vertices)")
    return terrain

def generate_memory_crystals():
    """Generates faceted geometric memory crystal shards."""
    crystals = []
    for i in range(5):
        # Create dual-pyramid or faceted prism
        crystal = trimesh.creation.cone(radius=0.35 + 0.05 * i, height=1.2 + 0.2 * i, sections=6 + i)
        crystal.apply_scale([1.0, 0.7, 1.2])
        # Add slight random bevel / twist
        matrix = trimesh.transformations.random_rotation_matrix()
        crystal.apply_transform(matrix)
        path = os.path.join(ASSETS_DIR, f"crystal_shard_{i+1}.obj")
        crystal.export(path)
        crystals.append(path)
    print(f"Generated {len(crystals)} crystal memory shards.")
    return crystals

def main():
    generate_human_bust()
    generate_floating_island()
    generate_memory_crystals()
    print("All 3D assets generated successfully.")

if __name__ == "__main__":
    main()
