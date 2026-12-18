#version 330 core

layout (std140) uniform Common {
    mat4 camera_matrix;
    float offset;
    float rotate;
};

layout (location = 0) in vec3 in_vertex;
layout (location = 1) in vec3 in_normal;

out vec3 v_vertex;
out vec3 v_normal;

vec3 qtransform(vec4 q, vec3 v) {
    return v + 2.0 * cross(cross(v, q.xyz) - q.w * v, q.xyz);
}

void main() {
    float angle = (in_vertex.x * 0.01 + float(gl_InstanceID) - offset) * 1.2;
    vec4 turn = vec4(sin(rotate * 0.5), 0.0, 0.0, cos(rotate * 0.5));
    vec4 rotation = vec4(0.0, 0.0, sin(angle * 0.5), cos(angle * 0.5));
    v_vertex = vec3(0.0, in_vertex.yz);
    v_vertex = qtransform(turn, v_vertex);
    v_vertex = qtransform(rotation, v_vertex) + vec3(sin(angle), 1.0 - cos(angle), 0.0) * 100.0;
    v_normal = in_normal;
    v_normal = qtransform(turn, v_normal);
    v_normal = qtransform(rotation, v_normal);
    gl_Position = camera_matrix * vec4(v_vertex, 1.0);
}
