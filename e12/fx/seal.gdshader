shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never;
// Projected mesh UVs are in units of the actual blast radius.
uniform int style = 0; // 0 shock wave, 1 crown, 2 carnival, 3 echo
uniform float age = 0.0;
uniform float strength = 1.0;
uniform vec3 tint : source_color = vec3(1.0,0.17,0.71);
const vec3 plum = vec3(0.25,0.01,0.52);
const vec3 gold = vec3(1.0,0.82,0.32);
const vec3 pearl = vec3(1.0,0.93,1.0);

float stroke(float d,float w,float aa){
	return 1.0-smoothstep(w,w+aa,abs(d));
}

// Symmetric lacquered half-mask, with a carved crescent and brow.
vec4 mask(vec2 p,float aa){
	p.x=abs(p.x);
	float edge=max(max(-p.y-0.18-0.38*p.x,p.y-0.63+0.58*p.x*p.x),p.x+0.32*p.y-0.67);
	float wing=abs(p.y-0.06+0.62*p.x)+0.68*abs(p.x-0.284)-0.134;
	float grin=abs(p.y-0.365+1.17*p.x*p.x)+0.43*p.x*p.x-0.079;
	float eye=min(wing,grin);
	float gem=abs(p.y+0.258)+1.59*p.x-0.17;
	vec3 ink=mix(pearl,tint,0.52+p.y*0.43);
	ink=mix(ink,vec3(0.16,0.0,0.22),1.0-smoothstep(0.0,aa,eye));
	ink=mix(ink,gold,max(stroke(edge,0.022,aa),step(gem,0.0)));
	return vec4(ink,1.0-smoothstep(0.0,aa,min(gem,edge-0.022)));
}

void fragment(){
	vec2 p=UV;
	float r=length(p);
	float aa=clamp(fwidth(r),0.003,0.035);
	float a=atan(p.y,p.x+0.00001);
	float speed=age*1.8;
	float beat=0.5+0.5*cos(age*6.5);
	float ring=stroke(r-1.0,0.007,aa);
	float halo=exp(-abs(r-0.99)*16.0);
	vec3 rgb=mix(plum,tint,halo);
	float alpha=(1.0-smoothstep(0.94,1.01,r))*0.21+halo*0.6;
	float hot=ring;
	float gilt=0.0;
	if(style==0){
		float front=1.0-pow(max(0.0,1.0-age),3.0);
		float d=r-front;
		float head=stroke(d,0.015,aa);
		alpha=0.32*step(d,0.0)+exp(-abs(d)*10.0)*0.67;
		rgb=mix(tint,pearl,head);
		hot=head+0.44*stroke(d+0.14,0.007,aa);
		gilt=stroke(d+0.045,0.01,aa)*smoothstep(-0.36,0.15,cos(5.0*a+speed));
	}else if(style==1){
		hot*=smoothstep(-0.86,-0.7,cos(a*8.0-speed));
		gilt=stroke(r-0.62,0.025,aa)+stroke(r-0.82,0.009,aa)*step(0.4,cos(a*6.0+speed));
		hot+=stroke(r-0.46-0.134*cos(a*6.0+speed),0.02,aa);
		gilt+=stroke(abs(r-0.85)+0.42*abs(sin(a*3.0-speed*0.4)),0.135,aa);
	}else if(style==2){
		float t=max(0.0,age);
		float flash=exp(-t*4.2);
		float inner=cos(a*12.0+speed);
		float check=cos(a*24.0+speed*2.0);
		float fill=1.0-smoothstep(0.97,1.0,r);
		alpha+=(0.12+0.12*flash+0.09*beat)*fill;
		rgb=mix(rgb,tint,0.25*beat+0.18*inner+0.32*flash);
		hot+=stroke(r-0.897,0.004,aa);
		hot+=stroke(r-(0.76+0.1*inner),0.003,aa)*0.58;
		hot+=stroke(r-0.61,0.002,aa)*smoothstep(-0.4,0.2,check)*0.5;
		hot+=stroke(r-0.95,0.01,aa)*(0.42+check*0.5);
		gilt=stroke(r-0.975,0.003,aa);
		gilt+=stroke(abs(r-0.95)+0.17*abs(sin(a*12.0+speed)),0.04,aa);
		float star=sqrt(abs(r-0.93))+sqrt(abs(0.12*sin(a*4.0-speed*0.25)));
		gilt+=1.0-smoothstep(0.32,0.335,star);
		if(age<0.0){
			hot+=stroke(r-0.92+fract(-age*4.0)*0.64,0.011,aa);
		}
		vec4 face=mask(p*1.57,aa*1.57);
		rgb=mix(rgb,face.rgb,face.a);
		alpha+=face.a*(0.18+0.22*flash);
	}else{
		hot*=step(0.0,cos(a*4.0+speed));
		hot+=stroke(r-0.76,0.022,aa);
		gilt=stroke(abs(r-0.9)+0.22*abs(sin(a*2.0+speed*0.5)),0.14,aa);
	}
	ALBEDO=mix(mix(rgb,pearl,clamp(hot,0.0,1.0)),gold,clamp(gilt,0.0,1.0));
	ALPHA=clamp(alpha+hot+gilt,0.0,1.0)*strength;
}
