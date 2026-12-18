#version 330 core

layout (std140) uniform Common {
    mat4 camera_matrix;
    float offset;
    float rotate;
};

layout (location = 0) in vec3 in_vertex;
layout (location = 1) in vec3 in_normal;

layout (location = 2) in vec3 in_position;
layout (location = 3) in vec4 in_rotation;
layout (location = 4) in vec3 in_scale;

out vec3 v_vertex;
out vec3 v_normal;
flat out int v_id;

vec3 qtransform(vec4 q, vec3 v) {
    return v + 2.0 * cross(cross(v, q.xyz) - q.w * v, q.xyz);
}

void main() {
    v_vertex = in_position + qtransform(in_rotation, in_vertex * in_scale);
    v_normal = qtransform(in_rotation, in_normal);

    float angle = (v_vertex.x * 0.01 - offset * 0.0) * 1.2;
    vec4 rotation = vec4(0.0, 0.0, sin(angle * 0.5), cos(angle * 0.5));
    v_vertex = vec3(0.0, v_vertex.yz);
    v_vertex = qtransform(rotation, v_vertex) + vec3(sin(angle), 1.0 - cos(angle), 0.0) * 100.0;
    v_normal = qtransform(rotation, v_normal);
    v_id = gl_InstanceID + 256;

    gl_Position = camera_matrix * vec4(v_vertex, 1.0);
}
