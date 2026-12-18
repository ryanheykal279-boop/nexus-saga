shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec2 pos;

void vertex() {
	pos = VERTEX.xz;
}

void fragment(){
	vec2 p = pos;
	float broad = texture(grain,p*0.025).r;
	float tuft = texture(grain,p*vec2(0.145,0.197)+vec2(broad*0.12)).r;
	float grit = texture(grain,p*0.78).r;
	float m = broad + 0.31*(tuft-0.5)+0.14*(grit-0.5);
	float light = smoothstep(0.08,0.97,m);
	vec3 base = mix(vec3(0.085,0.258,0.275),vec3(0.386,0.614,0.324),light);
	base = mix(base,vec3(0.16,0.46,0.306),0.42*(1.-abs(2.*light-1.)));
	// Ochre worn tracks and sandy silt with an irregular tide line.
	float wear = smoothstep(0.25,0.94,COLOR.g+(tuft-.48)*0.68+0.2*(broad-.5));
	base = mix(base, vec3(0.56,0.5,0.344)*(.69+0.52*m),wear*.72);
	float shoal = 1.-smoothstep(.08,1.08,UV.x+0.79*(tuft-.42));
	base = mix(base, vec3(.29,.47,.39)+m*.233,shoal);
	// Broad leaves and flecks of diffuse light, dark grime under the paving.
	base += (smoothstep(.64,.68,tuft)*.051 + smoothstep(.73,.84,grit)*.060)*vec3(1.,1.,.62);
	base *= 1.0-0.46*smoothstep(0.,1.25,COLOR.r+(0.5-tuft)*0.34);
	ALBEDO = base * (0.42+0.58*COLOR.b);
}
