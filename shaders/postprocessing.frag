#version 330 core

uniform sampler2D Texture;
uniform vec2 position;
uniform float time;
uniform int warping;

layout (location = 0) out vec4 out_color;

void main() {
    vec2 at = gl_FragCoord.xy + 40.0;
    if (warping > 0) {
        vec2 direction = (position + 40.0) - at;
        float distance = length(direction);
        at += normalize(direction) * sin(time * 10.0) * 50.0 * exp(-4.0 * (time));
        // at += normalize(direction) * sin(distance * 0.1 - time * 10.0) * 100.0 * exp(-4.0 * time) * (1.0 - smoothstep(0.0, 100.0, distance));
    }
    out_color = texelFetch(Texture, ivec2(at), 0);
}
