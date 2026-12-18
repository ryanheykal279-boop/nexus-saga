shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec2 pos;
void vertex() {
	pos = VERTEX.xz;
}
void fragment(){
	float broad = texture(grain,pos*.034).r;
	float chips = texture(grain,pos*vec2(.22,.16)+broad*.13).r;
	float fine = texture(grain,pos*.88).r;
	float vein = 1.-smoothstep(0.,.018,abs(chips-.43));
	float fleck = smoothstep(.7,.78,fine);
	float patina = .77 + .28*broad+.17*(chips-.18)+.135*(fine-.44);
	vec3 col = COLOR.rgb*(patina-.048*vein+.094*fleck);
	col *= mix(vec3(.69,.74,.87),vec3(1.05,1.04,1.),smoothstep(.21,.53,broad+chips*.25));
	ALBEDO = col;
}
