extends RefCounted
## Compact, indexed static geometry. Colour is hand-baked in display space
## for GL Compatibility. UV is available for material-specific masks.

const Terrain = preload("res://e12/terrain.gd")
var points := PackedVector3Array()
var colors := PackedColorArray()
var masks := PackedVector2Array()
var indices := PackedInt32Array()

func vertex(p: Vector2, y: float, color: Color, uv := Vector2.ZERO) -> void:
	points.append(Vector3(p.x,y,p.y))
	colors.append(color)
	masks.append(uv)

func face(i: int, j: int, k: int) -> void:
	indices.append(i)
	indices.append(j)
	indices.append(k)

func join(i: int, j: int, k: int, l: int) -> void:
	face(i,j,k)
	face(k,l,i)

func polygon(outline: PackedVector2Array, y: float, c: Color) -> void:
	var start := points.size()
	for p in outline:
		vertex(p,Terrain.height(p)+y,c)
	for i in range(2,outline.size()):
		face(start,start+i-1,start+i)

func band(p: Vector2, inner: float, outer: float, y: float, c: Color, count := 32,
		start := 0.0, span := TAU) -> void:
	for i in count+1:
		var d := Vector2.from_angle(start+span*i/count)
		var a := p+d*inner
		var b := p+d*outer
		vertex(a,Terrain.height(a)+y,c)
		vertex(b,Terrain.height(b)+y,c)
		var n := points.size()
		if i:
			join(n-4,n-3,n-1,n-2)

# Bin whole triangles rather than clipping and reprojecting seam vertices.
# This is a one-time build. Only the per-cell meshes and material survive.
class Cell:
	var point_ids := {}
	var vertices := PackedVector3Array()
	var tint := PackedColorArray()
	var uv := PackedVector2Array()
	var faces := PackedInt32Array()

	func submit(parent: Node3D, label: String, material: ShaderMaterial) -> void:
		var buffers := []
		buffers.resize(Mesh.ARRAY_MAX)
		buffers[Mesh.ARRAY_VERTEX] = vertices
		buffers[Mesh.ARRAY_COLOR] = tint
		buffers[Mesh.ARRAY_TEX_UV] = uv
		buffers[Mesh.ARRAY_INDEX] = faces
		var geometry := ArrayMesh.new()
		geometry.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,buffers)
		var part := MeshInstance3D.new()
		part.name = label
		part.mesh = geometry
		part.material_override = material
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(part)

func bake(parent: Node3D, label: String, program: Shader, grain: Texture2D) -> void:
	var material := ShaderMaterial.new()
	material.shader = program
	material.set_shader_parameter("grain",grain)
	# Tight tiles around the densely tessellated river, broader batches
	# for the analytically placed lane trim and sparse outer backdrop.
	var tile := 18.0 if label=="Starford causeways" else 12.0
	var cells := {}
	for i in range(0,indices.size(),3):
		var v := points[indices[i]]
		var key := Vector2i(clampi(roundi(v.x/tile),-5,5),clampi(roundi(v.z/tile),-3,3))
		if not cells.has(key):
			cells[key] = Cell.new()
		var dest: Cell = cells[key]
		for j in 3:
			var index := indices[i+j]
			if not dest.point_ids.has(index):
				dest.point_ids[index] = dest.vertices.size()
				dest.vertices.append(points[index])
				dest.tint.append(colors[index])
				dest.uv.append(masks[index])
			dest.faces.append(dest.point_ids[index])
	for key in cells:
		cells[key].submit(parent,label+" "+str(key),material)
