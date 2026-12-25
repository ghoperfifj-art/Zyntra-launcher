// What is neither ore nor lava is drawn nowhere: all its corners meet in one point far below.
fn vertex(input: VertexInput) -> vec3<f32> {
    if (input.material == 0u) {
        return vec3<f32>(0.0, -10000.0, 0.0);
    }
    return input.position;
}
