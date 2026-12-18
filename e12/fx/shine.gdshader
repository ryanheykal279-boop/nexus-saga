shader_type spatial;
render_mode blend_add,unshaded,cull_disabled,depth_draw_never;
void fragment(){
	float d=dot(UV,UV);
	float falloff=max(0.0,1.0-d);
	ALBEDO=COLOR.rgb;
	ALPHA=falloff*falloff/(1.0+5.0*d)*COLOR.a;
}
