//! X-ray for Horizon on the X key, without rebuilding the game. Two add-ons of ours do it
//! (mods-src/zyntra_xray): a resource pack whose ores keep the faces that touch rock, and a shader
//! that draws nothing but ores. X picks that shader through Horizon's control endpoint and X again
//! brings back what the player had: both take effect at once, with nothing to load.

use crate::zoom::{alive, game_focused, key_down, Control};
use anyhow::Result;
use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};
use std::time::Duration;

/// The shader's folder in shaderpacks/, which is also what Horizon calls it.
pub const SHADER: &str = "Zyntra X-Ray";
/// Picked in place of no shader while the X-ray is installed. No pack has this name, so nothing is
/// drawn with it, but Horizon starts with its textures ready for shaders: the first X would
/// otherwise load them all anew. The control endpoint also takes no empty value.
const NO_SHADER: &str = "zyntra-none";
pub const KEY: &str = "X";
#[cfg(windows)]
const KEY_CODE: i32 = 0x58;
#[cfg(target_os = "macos")]
const KEY_CODE: i32 = 7;

const PICKED: &str = "pickedShaderPack";
/// Horizon's settings that X changes, with their values while the X-ray shows: rock no longer
/// hides the parts of the world behind it, and no far terrain is drawn.
const CHANGES: [(&str, &str); 3] = [("caveCulling", "false"), ("lodDistance", "0"), (PICKED, SHADER)];

/// Horizon's table of what each block state is like, in its prepared resources.
const FACTS: &str = "gameplay-facts.json";
/// Beside it: the length and time of the table this module has changed.
const FACTS_STAMP: &str = "zyntra-xray.stamp";

/// The player's own settings while the X-ray shows, kept in a file: a game closed with it on
/// starts without it.
pub fn state_file(home: &Path) -> PathBuf {
    home.join("zyntra-xray.json")
}

fn saved(state: &Path) -> Option<BTreeMap<String, String>> {
    serde_json::from_str(&fs::read_to_string(state).ok()?).ok()
}

/// Puts back the settings of a game that was closed while the X-ray was showing.
pub fn restore(game: &Path, home: &Path) -> Result<()> {
    let state = state_file(home);
    if let Some(own) = saved(&state) {
        let pairs: Vec<(&str, &str)> = own.iter().map(|(key, value)| (key.as_str(), value.as_str())).collect();
        crate::horizon::set_keys(&game.join("horizon-graphics.txt"), &pairs)?;
    }
    fs::remove_file(&state).ok();
    Ok(())
}

/// Readies the game for the X key (`on`: the X-ray is installed), or takes that back. Gives true
/// when Horizon will prepare its mods anew, which makes the next start longer.
pub fn prepare(game: &Path, resources: &Path, on: bool) -> Result<bool> {
    let file = game.join("horizon-graphics.txt");
    let text = fs::read_to_string(&file).unwrap_or_default();
    let picked = text.lines().find_map(|l| l.strip_prefix(PICKED)?.strip_prefix(':')).unwrap_or_default().trim();
    // The X-ray itself may have been picked by hand in the game's list: X is what shows it.
    let none = ["", NO_SHADER, SHADER, "horizon:zyntra_xray"].contains(&picked);
    let want = if on { NO_SHADER } else { "" };
    if none && picked != want {
        crate::horizon::set_keys(&file, &[(PICKED, want)])?;
    }
    mark_ores(resources, on)
}

/// Horizon leaves out a block with solid ones on all sides before it looks at the block's model, so
/// an ore deep in rock would not show. With the X-ray installed its table says that ores are not
/// solid, which changes nothing else a player sees; without it the table is as Minecraft has it.
fn mark_ores(resources: &Path, on: bool) -> Result<bool> {
    let (table, stamp) = (resources.join(FACTS), resources.join(FACTS_STAMP));
    let stamp_of = |path: &Path| -> Result<String> {
        let meta = fs::metadata(path)?;
        Ok(format!("{} {}", meta.len(), meta.modified()?.duration_since(std::time::UNIX_EPOCH)?.as_nanos()))
    };
    let marked = fs::read_to_string(&stamp).ok();
    // Horizon's own update writes the table anew: the stamp then no longer fits.
    if !table.exists() || if on { marked.is_some_and(|m| stamp_of(&table).is_ok_and(|now| now == m)) } else { marked.is_none() } {
        return Ok(false);
    }
    let changed = with_ores(&fs::read_to_string(&table)?, &crate::hz_mods::xray_blocks(), !on);
    if let Some(text) = &changed {
        // As a new file: other folders of the game may share this one through links.
        let new = table.with_extension("json.zyntra");
        fs::write(&new, text)?;
        fs::rename(&new, &table)?;
    }
    if on {
        fs::write(&stamp, stamp_of(&table)?)?;
    } else {
        fs::remove_file(&stamp)?;
    }
    Ok(changed.is_some())
}

/// The table with all states of `blocks` solid or not; None when they are so already.
fn with_ores(table: &str, blocks: &[String], solid: bool) -> Option<String> {
    const ROW: &str = "{\"id\":";
    const ITEM: &str = "\"item\":\"minecraft:";
    let (old, new) = (format!("\"solid_render\":{}", !solid), format!("\"solid_render\":{solid}"));
    let mut out = String::with_capacity(table.len() + 64);
    let mut changed = false;
    for (i, row) in table.split(ROW).enumerate() {
        if i > 0 {
            out.push_str(ROW);
        }
        let block = row.find(ITEM).and_then(|at| row[at + ITEM.len()..].split('"').next());
        if block.is_some_and(|b| blocks.iter().any(|ore| ore == b)) && row.contains(&old) {
            out.push_str(&row.replacen(&old, &new, 1));
            changed = true;
        } else {
            out.push_str(row);
        }
    }
    changed.then_some(out)
}

fn ask(control: &mut Control, line: &str) -> Option<serde_json::Value> {
    serde_json::from_str(&control.send(line)?).ok()
}

fn set(control: &mut Control, key: &str, value: &str) -> Option<()> {
    ask(control, &format!("graphics-set {key} {}", if value.is_empty() { NO_SHADER } else { value })).map(drop)
}

/// X was pressed: shows the X-ray, keeping the player's settings in `state`, or puts them back.
/// Does nothing while a chat, a menu or an inventory is open. None: the game does not answer.
fn press(control: &mut Control, state: &Path) -> Option<()> {
    if ask(control, "status")?["screen"] != "playing" {
        return Some(());
    }
    if let Some(own) = saved(state) {
        for (key, value) in &own {
            set(control, key, value)?;
        }
        fs::remove_file(state).ok();
        return Some(());
    }
    let now = ask(control, &format!("graphics-get {}", CHANGES.map(|(key, _)| key).join(" ")))?;
    let own: BTreeMap<&str, &str> = CHANGES.iter().filter_map(|(key, _)| Some((*key, now["graphics"][key].as_str()?))).collect();
    fs::write(state, serde_json::to_string(&own).ok()?).ok()?;
    for (key, value) in CHANGES {
        set(control, key, value)?;
    }
    Some(())
}

/// Watches X until the game process exits. Runs on its own thread.
pub fn run(pid: u32, endpoint: PathBuf, state: PathBuf) {
    watch(&endpoint, &state, || alive(pid), || key_down(KEY_CODE) && game_focused(pid));
}

fn watch(endpoint: &Path, state: &Path, mut alive: impl FnMut() -> bool, mut down: impl FnMut() -> bool) {
    let mut control: Option<Control> = None;
    let mut held = false;
    while alive() {
        let now = down();
        if now && !held {
            if control.is_none() {
                control = Control::connect(endpoint);
            }
            if control.as_mut().is_some_and(|c| press(c, state).is_none()) {
                control = None; // reconnect next time
            }
        }
        held = now;
        std::thread::sleep(Duration::from_millis(15));
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{BufRead, BufReader, Write};
    use std::sync::{Arc, Mutex};

    fn folder(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("zyntra-xray-{name}-{}", std::process::id()));
        fs::remove_dir_all(&dir).ok();
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    /// Horizon's control endpoint with its graphics settings, as docs/agent-control.md has it.
    fn game(dir: &Path, screen: &'static str) -> (PathBuf, Arc<Mutex<BTreeMap<String, String>>>) {
        let own = [("caveCulling", "true"), ("lodDistance", "32"), (PICKED, "BSL v10.zip")];
        let settings = Arc::new(Mutex::new(own.map(|(k, v)| (k.to_owned(), v.to_owned())).into_iter().collect::<BTreeMap<_, _>>()));
        let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let endpoint = dir.join("control.json");
        fs::write(&endpoint, format!("{{\"port\":{},\"token\":\"t\"}}", listener.local_addr().unwrap().port())).unwrap();
        let shared = settings.clone();
        std::thread::spawn(move || {
            let (stream, _) = listener.accept().unwrap();
            let mut writer = stream.try_clone().unwrap();
            for line in BufReader::new(stream).lines().map_while(std::result::Result::ok) {
                let words: Vec<&str> = line.split_whitespace().collect();
                let mut settings = shared.lock().unwrap();
                let reply = match words[0] {
                    "status" => serde_json::json!({ "screen": screen }),
                    "graphics-get" => serde_json::json!({ "graphics": *settings }),
                    "graphics-set" if words.len() > 2 => {
                        settings.insert(words[1].to_owned(), words[2..].join(" "));
                        serde_json::json!({ "ok": true })
                    }
                    "auth" => serde_json::json!({ "ok": true }),
                    _ => serde_json::json!({ "error": line }),
                };
                writeln!(writer, "{reply}").unwrap();
            }
        });
        (endpoint, settings)
    }

    /// The settings after each of `keys` (whether X is down) has been seen by the watcher.
    fn played(endpoint: &Path, state: &Path, settings: &Mutex<BTreeMap<String, String>>, keys: &[bool]) -> Vec<String> {
        let (seen, at) = (std::cell::RefCell::new(Vec::new()), std::cell::Cell::new(0));
        watch(
            endpoint,
            state,
            || {
                if at.get() > 0 {
                    seen.borrow_mut().push(settings.lock().unwrap().values().cloned().collect::<Vec<_>>().join(","));
                }
                at.get() < keys.len()
            },
            || {
                at.set(at.get() + 1);
                keys[at.get() - 1]
            },
        );
        seen.into_inner()
    }

    #[test]
    fn x_shows_the_xray_and_brings_back_the_players_settings() {
        let dir = folder("press");
        let state = dir.join("state.json");
        let (endpoint, settings) = game(&dir, "playing");
        let (own, xray) = ("true,32,BSL v10.zip", "false,0,Zyntra X-Ray");
        // Held down it switches once.
        assert_eq!(played(&endpoint, &state, &settings, &[false, true, true, false, true, false]), [own, xray, xray, xray, own, own]);
        assert!(!state.exists());
        let (endpoint, settings) = game(&dir, "chat");
        assert_eq!(played(&endpoint, &state, &settings, &[true]), [own]);
        fs::remove_dir_all(dir).ok();
    }

    #[test]
    fn a_game_closed_under_the_xray_starts_without_it() {
        let dir = folder("closed");
        let (state, file) = (state_file(&dir), dir.join("horizon-graphics.txt"));
        let (endpoint, settings) = game(&dir, "playing");
        settings.lock().unwrap().insert(PICKED.into(), NO_SHADER.into());
        played(&endpoint, &state, &settings, &[true]);
        fs::write(&file, "preset:custom\ncaveCulling:false\nlodDistance:0\npickedShaderPack:Zyntra X-Ray\n").unwrap();
        let read = || fs::read_to_string(&file).unwrap();
        restore(&dir, &dir).unwrap();
        assert_eq!(read(), "preset:custom\ncaveCulling:true\nlodDistance:32\npickedShaderPack:zyntra-none\n");
        assert!(!state.exists());
        // Taken out of the game, it leaves nothing; another shader is never touched.
        prepare(&dir, &dir, false).unwrap();
        assert!(read().ends_with("pickedShaderPack:\n"));
        prepare(&dir, &dir, true).unwrap();
        assert!(read().ends_with("pickedShaderPack:zyntra-none\n"));
        fs::write(&file, "pickedShaderPack:BSL.zip\n").unwrap();
        prepare(&dir, &dir, true).unwrap();
        prepare(&dir, &dir, false).unwrap();
        assert_eq!(read(), "pickedShaderPack:BSL.zip\n");
        fs::remove_dir_all(dir).ok();
    }

    #[test]
    fn ores_are_marked_and_put_back_as_they_were() {
        let dir = folder("facts");
        let table = dir.join(FACTS);
        let row = |id: u32, solid: bool, item: &str| format!("{{\"id\":{id},\"can_occlude\":true,\"solid_render\":{solid},\"item\":\"minecraft:{item}\",\"sound\":{{\"break\":{{\"id\":\"minecraft:block.stone.break\"}}}}}}");
        let facts = |ore: bool| format!("{{\"states\":[{},{},{}]}}", row(1, true, "stone"), row(2, ore, "coal_ore"), row(3, ore, "redstone_ore"));
        fs::write(&table, facts(true)).unwrap();
        assert!(!prepare(&dir, &dir, false).unwrap());
        assert!(prepare(&dir, &dir, true).unwrap());
        assert_eq!(fs::read_to_string(&table).unwrap(), facts(false));
        assert!(!prepare(&dir, &dir, true).unwrap());
        // An update of Horizon brings its own table.
        fs::write(&table, facts(true) + "\n").unwrap();
        assert!(prepare(&dir, &dir, true).unwrap());
        assert!(prepare(&dir, &dir, false).unwrap());
        assert_eq!(fs::read_to_string(&table).unwrap(), facts(true) + "\n");
        assert!(!dir.join(FACTS_STAMP).exists());
        fs::remove_dir_all(dir).ok();
    }
}
