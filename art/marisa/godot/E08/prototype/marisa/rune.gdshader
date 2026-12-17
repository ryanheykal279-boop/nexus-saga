shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
uniform float age = 0.0;
uniform float fade = 1.0;
uniform int mode = 0;
const vec3 violet=vec3(0.31,0.02,0.7);
const vec3 pink=vec3(1.0,0.12,0.81);
const vec3 gold=vec3(1.0,0.84,0.43);
float line(float d, float w, float aa) {
	return 1.0-smoothstep(w,w+aa,abs(d));
}
void fragment() {
	vec2 p=(UV-0.5)*2.18;
	float r=length(p);
	float a=atan(p.y,p.x+0.000001);
	float aa=clamp(fwidth(r),0.002,0.04);
	float t=age*1.75;
	float pulse=0.5+0.5*sin(t*3.0);
	float teeth=cos(a*12.0+t);
	float border=line(r-1.0,0.005,aa);
	float glow=exp(-abs(r-0.986)*25.0);
	float ring=line(r-0.91,0.004,aa)*smoothstep(-0.55,-0.35,teeth);
	float rays=line(r-0.94,0.045,aa)*step(0.989,cos(a*72.0+t*6.0));
	float gems=line(abs(r-0.95)+abs(sin(a*6.0+t*0.5))*0.16-0.056,0.009,aa);
	vec3 col=violet;
	float alpha=0.19*(1.0-smoothstep(0.9,1.0,r));
	if (mode==0) { // targeting
		ring+=line(r-fract(age*1.7),0.007,aa)*0.58;
		col=mix(violet,pink,0.48);
	} else if (mode==1) { // private trap hint
		border*=step(0.05,cos(a*14.0));
		ring=0.0; gems=0.0; rays=0.0; glow*=0.24;
		alpha*=0.45;
	} else if (mode==2) { // Carnival Zone
		float inner=line(r-0.55-0.165*cos(a*5.0-t*0.45),0.003,aa);
		float petals=line(r-0.55-0.165*cos(a*5.0+t*0.45),0.003,aa);
		ring+=0.48*(petals+inner)+line(r-0.78,0.003,aa)*0.5;
		alpha+=0.16*(1.0-smoothstep(0.82,1.0,r));
		col=mix(violet,pink,0.12+0.22*pulse+0.1*teeth);
	} else if (mode==3) { // shock front
		ring+=line(r-0.76,0.03,aa);
		col=mix(pink,gold,0.25);
		alpha*=2.0;
	} else { // marks, debuffs and clone
		col=mode==4 ? vec3(0.43,0.16,0.85) : pink;
		ring*=0.5;
	}
	float hot=max(border,max(ring,rays));
	col=mix(col,pink,glow);
	col=mix(col,vec3(1.0,0.81,1.0),hot);
	col=mix(col,gold,gems);
	ALBEDO=col;
	ALPHA=clamp(alpha+hot+0.7*glow+gems,0.0,1.0)*fade;
}
