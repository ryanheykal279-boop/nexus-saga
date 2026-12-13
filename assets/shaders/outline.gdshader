shader_type spatial;
render_mode unshaded, cull_front;

uniform float width = 0.022;
uniform vec4 ink : source_color = vec4(0.06, 0.09, 0.19, 1.0);
void vertex() {
	VERTEX += NORMAL * width;
}
void fragment() {
	ALBEDO = ink.rgb;
}
