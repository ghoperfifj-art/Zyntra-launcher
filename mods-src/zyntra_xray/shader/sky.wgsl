// A dark room, day and night, for the ores to stand out in.
fn sky(input: SkyInput) -> vec4<f32> {
    let up = input.direction.y * 0.5 + 0.5;
    return vec4<f32>(mix(vec3<f32>(0.018, 0.022, 0.036), vec3<f32>(0.050, 0.066, 0.108), up * up), 1.0);
}
