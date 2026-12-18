shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform vec4 tint : source_color;
void fragment(){
	vec2 p = UV*2.-1.;
	float d = dot(p,p);
	float f = max(0.,1.-d);
	ALBEDO = tint.rgb;
	ALPHA = f*f*tint.a;
}
