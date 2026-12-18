shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
varying vec2 pos;

void vertex() {
	pos = VERTEX.xz;
}

void fragment(){
	vec2 p = pos;
	vec2 t = vec2(0.,TIME*0.049);
	float bed = texture(grain,p*0.082).r;
	float rip = texture(grain,p*vec2(.22,.115)-t).r;
	float wave = texture(grain,p.yx*vec2(.27,.08)-t.yx*0.41+rip*0.093).r;
	float d = UV.x + (rip-0.5)*.32;
	vec3 deep = vec3(.046,.295,.38);
	vec3 shallows = vec3(.31,.78,.695);
	vec3 water = mix(deep,shallows,1.-smoothstep(.03,3.32,d+1.2*(bed-.52)));
	water += vec3(.05,.13,.16)*(rip+wave-1.);
	float fold = abs(rip-wave*.45-.23);
	float caustic = (1.-smoothstep(0.,.04,fold))*smoothstep(.38,.64,bed);
	float foam = 1.-smoothstep(.04,.16,abs(d-.115));
	foam += (1.-smoothstep(.012,.052,abs(d-.36)))*smoothstep(.3,.68,wave);
	float sun = smoothstep(.747,.811,wave) + 0.6*smoothstep(.73,.91,rip);
	water += vec3(.165,.20,.15)*caustic;
	water = mix(water,vec3(.79,1.,.918),clamp(.81*foam+sun,0.,1.));
	ALBEDO = water * (.36+.64*COLOR.r);
}
