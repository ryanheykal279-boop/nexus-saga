shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
const vec3 plum=vec3(0.21,0.02,0.33);
const vec3 gold=vec3(1.0,0.83,0.33);
void fragment(){
	vec2 p=abs(UV);
	float kind=UV2.x;
	vec3 c=COLOR.rgb;
	float a=COLOR.a;
	float aa=clamp(fwidth(UV.x),0.025,0.22);
	if(kind<0.5){
		// Laminated card, foil rule and ivory corner pips.
		float d=max(p.x,p.y);
		float gem=p.x+p.y*1.4;
		float pip=length((p-vec2(0.61,0.72))*vec2(0.75,1.2));
		c=mix(plum,c,smoothstep(0.74,0.91,d));
		c=mix(c,gold,1.0-smoothstep(0.01,aa+0.01,abs(d-0.905)));
		c=mix(c,COLOR.rgb,1.0-smoothstep(0.52,0.52+aa,gem));
		c=mix(c,vec3(1.0),1.0-smoothstep(0.08,aa+0.08,pip));
		a*=1.0-smoothstep(0.92,1.0,d);
	}else if(kind<1.5){
		float star=sqrt(p.x)+sqrt(p.y);
		a*=1.0-smoothstep(0.91,1.0+aa,star);
		c=mix(c,vec3(1.0),1.0-smoothstep(0.6,0.86,star));
	}else if(kind<2.5){
		float d=p.x+p.y;
		c=mix(c*0.52,c,step(0.0,UV.x));
		c=mix(c,vec3(1.0),step(0.86,d)+0.35*step(0.0,UV.y));
		a*=1.0-smoothstep(0.88,1.0,d);
	}else if(kind<3.5){
		float d=2.0*p.x-UV.y;
		c=mix(c,gold,step(0.54,d));
		c=mix(c,plum,step(0.92,UV.y));
		a*=1.0-smoothstep(0.94,1.0,d);
	}
	ALBEDO=c;
	ALPHA=a;
}
