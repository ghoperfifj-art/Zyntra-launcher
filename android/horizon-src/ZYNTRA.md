# Horizon for Zyntra (Android)

The game Zyntra for Android runs (`libhorizon_android.so`) and the phone's server engine
(`libhorizon_engine.so`), kept here so Zyntra can build them even if the upstream projects go away.

## Where it comes from

- Starling 0.9.0, tag `v0.9.0` of https://github.com/starling-client/starling (commit `ff30350`),
  MIT licence (see `LICENSE`, `THIRD_PARTY_NOTICES.md`). Starling is a fork of Horizon, from before
  Horizon became Sunrise; this code is MIT, not Sunrise's PolyForm Shield.

## Zyntra's changes

- `crates/horizon-client/src/game/starling/setup/mod.rs`: with `ZYNTRA_NICK` set (horizon-args.txt), the setup makes
  the offline profile with that name and fetches the files: no «Set up Starling» screen, offline only.
- `crates/horizon-client/src/game/starling/own_skin.rs`: with no skin chosen in the game, the launcher's skin
  (`HORIZON_OFFLINE_SKIN`) is the title screen's too.
- `crates/horizon-client/src/android.rs` `args()`: run as a program of its own (the friends' server,
  `--dedicated`), it takes the process's own command line.

- `crates/horizon-game/src/lib.rs`: the mod holder line is desktop only, so the server engine builds for
  Android.

- `crates/horizon-client/src/game/starling/update_offer.rs`: no «Starling is out» offer when Zyntra starts the
  game: the app is Zyntra's and Zyntra updates it.

- `crates/horizon-game/src/main.rs`: on Android the server engine runs on a thread with the guest stack
  (the main thread's 8 MiB fails «calling thread needs 136 MiB of stack»).

- `crates/horizon-client/src/android.rs`, `ha_launcher/mod.rs`: started by Zyntra, the game plays in the app's
  own folder (no shared folder, no profiles) and never opens Starling's launcher: «Back» returns to Zyntra.

- `crates/horizon-client-render/src/skins.rs`, `game/network/remote/mod.rs`: friends' skins from
  `ZYNTRA_FRIEND_SKINS` (`<name>.png`, `<name>.slim`) on players an offline server sends no skin for.

- `crates/horizon-client/src/game/runtime/window_handler.rs`: with `ZYNTRA_LAUNCHER` set, a control socket
  (Zyntra's zoom) does not make the window an agent's: the game grabs and hides the pointer as usual.

## Build (Windows, drive D)

Needs the `aarch64-linux-android` Rust target, cargo-ndk, NDK 28.2.13676358.

```
set CARGO_HOME=D:\cargo-home
set CARGO_TARGET_DIR=D:\ZyntraHorizon-target
set ANDROID_NDK_HOME=D:\AndroidSdk\ndk\28.2.13676358
set RUSTFLAGS=-C link-arg=-Wl,-z,max-page-size=16384
rem The game, for the APK:
cargo ndk -t arm64-v8a --platform 26 build --profile fast -p horizon-android
rem The server engine (no audio, no controllers):
cargo ndk -t arm64-v8a --platform 26 build --profile fast -p horizon-game --bin horizon-client --no-default-features --features horizon-extras
```

Then copy `aarch64-linux-android/fast/libhorizon_android.so` and `.../fast/horizon-client` (as
`libhorizon_engine.so`) into `starling/src/main/jniLibs/arm64-v8a/`.

