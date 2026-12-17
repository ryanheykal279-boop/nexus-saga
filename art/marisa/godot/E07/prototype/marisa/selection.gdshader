shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

void fragment() {
    vec2 q=UV*2.0-1.0;
    float r=length(q);
    float aa=max(fwidth(r),0.002);
    float band=1.0-smoothstep(0.018,0.018+aa,abs(r-0.865));
    float trim=1.0-smoothstep(0.005,0.005+aa,abs(r-0.935));
    float shadow=1.0-smoothstep(0.12,0.88,r);
    float point=1.0-smoothstep(0.05,0.05+aa,abs(max(abs(q.x),abs(q.y))-0.885)+min(abs(q.x),abs(q.y)));
    vec3 color=mix(vec3(0.075,0.035,0.15),vec3(0.17,1.0,0.91),max(trim,band));
    ALBEDO=mix(color,vec3(1.0,0.86,0.52),point);
    ALPHA=max(max(shadow*0.62,max(band,trim*0.65)),point);
}
