shader_type spatial;
render_mode unshaded;

uniform vec3 key_direction = vec3(-0.45, 0.82, 0.36);
uniform vec4 shadow_tint : source_color = vec4(0.59, 0.64, 0.82, 1.0);
uniform vec4 team_color : source_color = vec4(0.05, 0.95, 0.9, 1.0);
uniform bool team_mask = false;
uniform float rim_power = 0.12;
varying vec3 world_normal;

void vertex() {
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
}

void fragment() {
	// Compatibility renders unshaded ALBEDO directly to an sRGB target.
	vec3 paint = OUTPUT_IS_SRGB ? pow(COLOR.rgb, vec3(1.0 / 2.2)) : COLOR.rgb;
	if (team_mask && paint.g > 0.6 && paint.g > paint.r * 1.7 && paint.b > paint.r * 1.7) {
		paint = team_color.rgb;
	}
	float diffuse = dot(normalize(world_normal), normalize(key_direction));
	float bands = 0.52 * step(0.02, diffuse) + 0.48 * step(0.58, diffuse);
	vec3 shading = mix(shadow_tint.rgb, vec3(1.0), bands);
	float rim = smoothstep(0.71, 0.85, 1.0 - max(dot(NORMAL, VIEW), 0.0));
	ALBEDO = paint * shading + vec3(1.0, 0.92, 0.77) * rim * rim_power;
}
