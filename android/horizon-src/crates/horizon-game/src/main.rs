//! Horizon: native Rust client for Minecraft Java Edition 26.3 gameplay.
#![forbid(unsafe_code)]

/// Identifies this executable as the game for launcher imports. `main` reads it so the
/// linker keeps it; it carries neither an API version nor a per-build id.
static GAME_IDENTITY: [u8; horizon_mod_package::game_identity::MARK.len()] =
    horizon_mod_package::game_identity::MARK;

fn main() {
    // Zyntra: on Android the main thread's stack is the system's 8 MiB (no link setting or rlimit
    // re-exec there), so the friends' server engine runs on a thread with the guest stack.
    #[cfg(target_os = "android")]
    {
        let game = horizon_guest_stack::builder().name("main".into()).spawn(run).expect("main thread");
        std::process::exit(if game.join().is_ok() { 0 } else { 101 });
    }
    #[cfg(not(target_os = "android"))]
    run();
}

fn run() {
    horizon_guest_stack::prepare_main();
    std::hint::black_box(&GAME_IDENTITY);
    horizon_game::main();
}
