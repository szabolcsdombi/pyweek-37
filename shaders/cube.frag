#version 330 core

in vec3 v_vertex;
in vec3 v_normal;
flat in int v_id;

layout (location = 0) out vec4 out_color;
layout (location = 1) out int out_id;

vec3 hsv2rgb(vec3 c) {
    vec4 K = vec4(1.0, 2.0 / 3.0, 1.0 / 3.0, 3.0);
    vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
    return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

void main() {
    vec3 camera_position = vec3(0.0, 0.0, 0.0);
    vec3 light_position = vec3(20.0, 0.0, 1.0);
    vec3 light_direction = light_position - v_vertex;

    float ambient = 0.01;
    float facing = 0.01;
    float shininess = 16.0;
    float light_power = 10.0;

    float light_distance = length(light_direction);
    light_distance = light_distance * light_distance;
    light_direction = normalize(light_direction);

    float lambertian = max(dot(light_direction, v_normal), 0.0);
    float specular = 0.0;

    vec3 view_direction = normalize(camera_position - v_vertex);

    if (lambertian > 0.0) {
        vec3 half_direction = normalize(light_direction + view_direction);
        float spec_angle = max(dot(half_direction, v_normal), 0.0);
        specular = pow(spec_angle, shininess);
    }

    float facing_view_dot = max(dot(view_direction, v_normal), 0.0);

    vec3 v_color = hsv2rgb(vec3(float(v_id) / 64.0, 1.0, 1.0));
    vec3 light_color = vec3(1.0, 1.0, 1.0);
    vec3 color_linear = v_color * ambient + v_color * facing_view_dot * facing +
        v_color * lambertian * light_color * light_power / light_distance +
        specular * light_color * light_power / light_distance;

    out_color = vec4(pow(color_linear, vec3(1.0 / 2.2)), 1.0);
    out_id = v_id;
}
