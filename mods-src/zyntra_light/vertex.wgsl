// Wind: plants bend from the root (1 a low plant, 2 and 3 the halves of a tall one), leaves (4) tremble as a whole.
override waving: bool = true;

fn vertex(input: VertexInput) -> vec3<f32> {
    if (!waving || input.material == 0u) {
        return input.position;
    }
    let w = input.position + frame.camera_position;
    let t = frame.time;
    let gust = 0.5 + 0.5 * sin(t * 0.55 + (w.x + w.z) * 0.06);
    let outside = smoothstep(0.35, 0.9, input.light.y) * (1.0 + frame.rain * 0.7);
    let sway = vec2<f32>(sin(t * 1.9 + w.x * 0.9 + w.z * 0.6), cos(t * 1.5 + w.z * 1.1 - w.x * 0.4));
    if (input.material == 4u) {
        let a = (0.012 + 0.026 * gust) * outside;
        return input.position + vec3<f32>(sway.x, 0.6 * sin(t * 1.3 + w.x + w.y * 0.8 + w.z), sway.y) * a;
    }
    let height = 1.0 - input.uv.y + select(0.0, 1.0, input.material == 3u);
    let a = (0.03 + 0.09 * gust) * outside * height;
    return input.position + vec3<f32>(sway.x * a, 0.0, sway.y * a);
}
