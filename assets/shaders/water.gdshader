shader_type spatial;
render_mode unshaded;

varying vec2 plane;
void vertex() {
	plane = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}
void fragment() {
	vec2 p = plane;
	float t = TIME * 0.64;
	float wave = sin(3.0 * p.y + sin(p.x * 1.8 + t) + t);
	float caustic = sin(5.4 * p.y - t) * sin(p.x * 3.8 + t);
	float edge = max(abs(p.y) - 8.0, abs(p.x) - 16.0);
	vec3 deep = vec3(0.10, 0.31, 0.48);
	vec3 shore = vec3(0.16, 0.74, 0.75);
	ALBEDO = mix(shore, deep, smoothstep(0.0, 6.8, edge + 0.3 * wave));
	ALBEDO += 0.07 * step(0.45, wave) + 0.22 * step(0.87, caustic);
}
