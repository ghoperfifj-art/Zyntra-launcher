//! Add-ons for Horizon: its own registry (horizon-rust.github.io/horizon-mods), the mods
//! bundled with Zyntra, and Zyntra Optimizer — Horizon's built-in OptiFine-style extras.

use crate::net::{self, Job};
use crate::task::Task;
use crate::xray::SHADER;
use anyhow::{bail, Context, Result};
use serde::Deserialize;
use sha2::{Digest, Sha256};
use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};

const INDEX_URL: &str = "https://horizon-rust.github.io/horizon-mods/index.json";
const SWITCHES: &str = "horizon-mods.txt";
pub const CRYSTALS_ID: &str = "zyntra_crystals";
pub const BEASTS_ID: &str = "zyntra_beasts";
pub const OPTIMIZER_ID: &str = "zyntra_optimizer";

/// Zyntra's own content mods (mods-src/<id>), packed by build.rs.
const OWN: [(&str, &[u8]); 2] = [
    (CRYSTALS_ID, include_bytes!(concat!(env!("OUT_DIR"), "/zyntra_crystals.zip"))),
    (BEASTS_ID, include_bytes!(concat!(env!("OUT_DIR"), "/zyntra_beasts.zip"))),
];
/// Zyntra Light, our shader pack for Horizon (mods-src/zyntra_light), packed by build.rs. Its
/// folder in shaderpacks/ is also the name Horizon saves as the picked pack.
const LIGHT_ZIP: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/zyntra_light.zip"));
pub const LIGHT: &str = "Zyntra Light";
/// Zyntra X-Ray (mods-src/zyntra_xray), packed by build.rs: a resource pack that keeps all faces
/// of the ores, and the shader that shows nothing else, which xray.rs switches by a key.
const XRAY_ZIP: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/zyntra_xray.zip"));
const XRAY_SHADER_ZIP: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/zyntra_xray_shader.zip"));
pub const XRAY_ID: &str = "zyntra_xray";
pub const XRAY_FILE: &str = "ZyntraXray.zip";

/// Horizon's built-in extras Zyntra Fine switches (key in horizon-extras.txt, title, what it does,
/// default: dynamic lights are on, as in OptiFine).
pub const EXTRAS: [(&str, &str, &str, bool); 7] = [
    ("fullbright", "Полная яркость", "Всё видно даже в тёмных пещерах", false),
    ("dynamicLights", "Динамический свет", "Факел в любой руке, брошенный факел и горящие мобы освещают всё вокруг", true),
    ("hideBlockParticles", "Без частиц ломания", "Меньше нагрузки при копании", false),
    ("mouseTweaks", "Удобный инвентарь", "Перетаскивание и колесо мыши, как в Mouse Tweaks", false),
    ("sort", "Сортировка инвентаря", "Кнопка сортировки в сундуках и инвентаре", false),
    ("chatAnimation", "Плавный чат", "Сообщения появляются плавно", false),
    ("autoReconnect", "Автопереподключение", "Сам заходит обратно, если сервер отключил", false),
];

#[derive(Deserialize, Clone)]
pub struct Project {
    pub id: String,
    pub kind: String,
    pub name: String,
    #[serde(default)]
    pub summary: String,
    pub icon: Option<String>,
    #[serde(default)]
    pub downloads: u64,
    pub versions: Vec<ProjectVersion>,
}

#[derive(Deserialize, Clone)]
pub struct ProjectVersion {
    pub version: String,
    pub file: ProjectFile,
}

#[derive(Deserialize, Clone)]
pub struct ProjectFile {
    pub name: String,
    pub url: String,
    pub size: u64,
    pub sha256: String,
}

#[derive(Deserialize)]
struct Index {
    projects: Vec<Project>,
}

impl Project {
    /// Kinds that install as files, without building Horizon from source.
    pub fn installable(&self) -> bool {
        matches!(self.kind.as_str(), "mod" | "resourcepack" | "shader")
    }

    pub fn kind_ru(&self) -> &'static str {
        match self.kind.as_str() {
            "mod" => "Контентный мод",
            "native-mod" => "Нативный мод",
            "resourcepack" => "Ресурс-пак",
            "shader" => "Шейдеры",
            "modpack" => "Сборка",
            _ => "Дополнение",
        }
    }

    fn folder(&self) -> &'static str {
        match self.kind.as_str() {
            "resourcepack" => "resourcepacks",
            "shader" => "shaderpacks",
            _ => "horizon-mods",
        }
    }
}

/// Projects in Horizon's registry, most downloaded first.
pub fn fetch_index() -> Result<Vec<Project>> {
    let mut index: Index = net::get_json(INDEX_URL)?;
    index.projects.retain(|p| !p.versions.is_empty());
    index.projects.sort_by(|a, b| b.downloads.cmp(&a.downloads));
    Ok(index.projects)
}

pub fn sha256_of(path: &Path) -> Result<String> {
    let mut file = fs::File::open(path)?;
    let mut hasher = Sha256::new();
    let mut buf = vec![0u8; 64 * 1024];
    loop {
        let n = file.read(&mut buf)?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
    }
    Ok(format!("{:x}", hasher.finalize()))
}

/// Switches mod `id` on or off in horizon-mods.txt (`mod.<id>:true`).
pub fn set_enabled(game: &Path, id: &str, on: bool) -> Result<()> {
    let path = game.join(SWITCHES);
    let prefix = format!("mod.{id}:");
    let mut lines: Vec<String> = fs::read_to_string(&path).unwrap_or_default().lines().filter(|l| !l.starts_with(&prefix)).map(str::to_owned).collect();
    lines.push(format!("{prefix}{on}"));
    fs::write(path, lines.join("\n") + "\n")?;
    Ok(())
}

fn switches(game: &Path) -> BTreeMap<String, bool> {
    fs::read_to_string(game.join(SWITCHES))
        .unwrap_or_default()
        .lines()
        .filter_map(|l| {
            let (key, value) = l.strip_prefix("mod.")?.split_once(':')?;
            Some((key.to_owned(), value.trim() == "true"))
        })
        .collect()
}

/// Downloads a registry project into the Horizon game folder, checks its SHA-256 and turns
/// a mod on (a resource pack is also added to the selected packs).
pub fn install(project: &Project, game: &Path, task: &Task) -> Result<()> {
    if !project.installable() {
        bail!("{} — нативный мод: его нужно собирать вместе с Horizon из исходников", project.name);
    }
    let version = &project.versions[0];
    let dir = game.join(project.folder());
    fs::create_dir_all(&dir)?;
    let path = dir.join(&version.file.name);
    task.stage(format!("Horizon: {} {}", project.name, version.version));
    net::download(&Job { url: version.file.url.clone(), path: path.clone(), sha1: None, size: Some(version.file.size) }, task)?;
    if !sha256_of(&path)?.eq_ignore_ascii_case(&version.file.sha256) {
        fs::remove_file(&path).ok();
        bail!("{}: контрольная сумма не совпала с каталогом Horizon — файл удалён", version.file.name);
    }
    match project.kind.as_str() {
        "mod" => set_enabled(game, &project.id, true)?,
        "resourcepack" => crate::skin::enable_pack(&game.join("options.txt"), &format!("file/{}", version.file.name))?,
        _ => {}
    }
    Ok(())
}

/// A file of a zip bundled with Zyntra.
fn file_in(zip: &[u8], name: &str) -> Option<Vec<u8>> {
    let mut bytes = Vec::new();
    zip::ZipArchive::new(std::io::Cursor::new(zip)).ok()?.by_name(name).ok()?.read_to_end(&mut bytes).ok()?;
    Some(bytes)
}

/// A file of a bundled mod: its manifest, its picture.
pub fn own_file(id: &str, name: &str) -> Option<Vec<u8>> {
    file_in(OWN.iter().find(|(own, _)| *own == id)?.1, name)
}

pub fn is_own(id: &str) -> bool {
    OWN.iter().any(|(own, _)| *own == id)
}

fn unpack_own(game: &Path, id: &str) -> Result<()> {
    let (_, zip) = OWN.iter().find(|(own, _)| *own == id).with_context(|| format!("в лаунчере нет мода {id}"))?;
    unpack_over(zip, &game.join("horizon-mods").join(id))
}

/// Unpacks a bundled zip in place of what was in `dir`.
fn unpack_over(zip: &'static [u8], dir: &Path) -> Result<()> {
    if dir.exists() {
        fs::remove_dir_all(dir).context("файлы заняты: закрой Horizon и попробуй ещё раз")?;
    }
    zip::ZipArchive::new(std::io::Cursor::new(zip))?.extract(dir).with_context(|| format!("распаковка в {}", dir.display()))
}

/// Puts Zyntra Light into shaderpacks/ and picks it in Horizon's own settings, or unpicks it.
/// «Horizon OptiFine» gets its pick from the launcher's settings at every start.
pub fn set_light(game: &Path, on: bool) -> Result<()> {
    if on && shader_versions(game, LIGHT, LIGHT_ZIP).is_none_or(|(old, new)| old != new) {
        unpack_over(LIGHT_ZIP, &game.join("shaderpacks").join(LIGHT))?;
    }
    let settings = game.join("horizon-graphics.txt");
    let line = format!("pickedShaderPack:{LIGHT}");
    let picked = fs::read_to_string(&settings).unwrap_or_default().lines().any(|l| l == line);
    if on != picked {
        crate::horizon::set_keys(&settings, &[("pickedShaderPack", if on { LIGHT } else { "" })])?;
    }
    Ok(())
}

/// The version of our shader pack `name` in shaderpacks/ (None: it isn't there) and the one this launcher carries.
fn shader_versions(game: &Path, name: &str, zip: &'static [u8]) -> Option<(Option<String>, Option<String>)> {
    let manifest = "horizon-shaders.toml";
    let old = fs::read_to_string(game.join("shaderpacks").join(name).join(manifest)).ok()?;
    let new = String::from_utf8(file_in(zip, manifest)?).ok()?;
    Some((manifest_value(&old, "version"), manifest_value(&new, "version")))
}

/// Unpacks a mod bundled with Zyntra into horizon-mods/ and turns it on.
pub fn install_own(game: &Path, id: &str) -> Result<()> {
    unpack_own(game, id)?;
    set_enabled(game, id, true)
}

/// Brings the installed mods of Zyntra, its shader pack and X-ray to the versions this launcher carries;
/// whether they are on stays as it is. Gives the names of those it changed.
pub fn update_own(game: &Path) -> Result<Vec<String>> {
    let mut updated = Vec::new();
    for (id, _) in OWN {
        let Ok(old) = fs::read_to_string(game.join("horizon-mods").join(id).join("horizon-mod.toml")) else { continue };
        let Some(new) = own_file(id, "horizon-mod.toml").and_then(|b| String::from_utf8(b).ok()) else { continue };
        let version = manifest_value(&new, "version");
        if manifest_value(&old, "version") != version {
            unpack_own(game, id)?;
            updated.push(format!("{} {}", manifest_value(&new, "name").unwrap_or_else(|| id.to_owned()), version.unwrap_or_default()));
        }
    }
    if let Some((old, new)) = shader_versions(game, LIGHT, LIGHT_ZIP) {
        if old != new {
            unpack_over(LIGHT_ZIP, &game.join("shaderpacks").join(LIGHT))?;
            updated.push(format!("{LIGHT} {}", new.unwrap_or_default()));
        }
    }
    // Up to Zyntra 0.1.4 the X-ray was the resource pack alone.
    if game.join("resourcepacks").join(XRAY_FILE).exists() && shader_versions(game, SHADER, XRAY_SHADER_ZIP).is_none_or(|(old, new)| old != new) {
        unpack_xray(game)?;
        updated.push(SHADER.to_owned());
    }
    Ok(updated)
}

/// The content mods a world plays with: Horizon writes them into the world when it is made and
/// from then on opens it with these, whatever the switches say.
const WORLD_MODS: &str = "horizon-content.json";

/// The mods world `folder` keeps; None when it keeps none yet (Horizon takes the switched on ones
/// when it opens it).
fn world_mods(game: &Path, folder: &str) -> Option<Vec<String>> {
    listed(&fs::read_to_string(game.join("saves").join(folder).join(WORLD_MODS)).ok()?)
}

fn listed(text: &str) -> Option<Vec<String>> {
    let value: serde_json::Value = serde_json::from_str(text).ok()?;
    Some(value["mods"].as_array()?.iter().filter_map(|m| m.as_str().map(str::to_owned)).collect())
}

/// Horizon's worlds, the last played first, and whether each plays with mod `id`.
pub fn worlds_with(game: &Path, id: &str) -> Vec<(String, bool)> {
    let on = switches(game).get(id).copied().unwrap_or(false);
    let mut worlds: Vec<(std::time::SystemTime, String)> = fs::read_dir(game.join("saves"))
        .into_iter()
        .flatten()
        .flatten()
        .filter_map(|e| {
            let played = fs::metadata(e.path().join("level.dat")).and_then(|m| m.modified()).ok()?;
            Some((played, e.file_name().to_string_lossy().into_owned()))
        })
        .collect();
    worlds.sort_by(|a, b| b.cmp(a));
    worlds.into_iter().map(|(_, world)| (world.clone(), world_mods(game, &world).map_or(on, |mods| mods.iter().any(|m| m == id)))).collect()
}

/// Whether the mod in `path` adds blocks or items. Such mods belong to worlds, and a Horizon
/// server takes only players with the same ones in the same versions.
fn adds_content(path: &Path, id: &str) -> bool {
    let folders = ["block", "item"].map(|kind| format!("data/{id}/horizon/{kind}/"));
    if path.is_dir() {
        return folders.iter().any(|f| path.join(f).is_dir());
    }
    let zip = fs::File::open(path).ok().and_then(|f| zip::ZipArchive::new(f).ok());
    zip.is_some_and(|zip| zip.file_names().any(|name| folders.iter().any(|f| name.starts_with(f.as_str()))))
}

fn content_mods(game: &Path) -> Vec<Installed> {
    installed(game).into_iter().filter(|m| m.enabled.is_some() && adds_content(&m.path, &m.id)).collect()
}

/// The mods a server needs to play `world`: those the world keeps, else (a new or an older one)
/// those switched on.
pub fn mods_for_server(game: &Path, world: &Path) -> Result<Vec<Installed>> {
    let kept = fs::read_to_string(world.join(WORLD_MODS)).ok().and_then(|t| listed(&t));
    if let Some(missing) = kept.iter().flatten().find(|id| !content_mods(game).iter().any(|m| m.id == **id)) {
        unpack_own(game, missing).with_context(|| format!("Этому миру нужен мод {missing}"))?;
    }
    let mods = content_mods(game);
    Ok(match kept {
        Some(kept) => mods.into_iter().filter(|m| kept.contains(&m.id)).collect(),
        None => mods.into_iter().filter(|m| m.enabled == Some(true)).collect(),
    })
}

/// Puts exactly `mods` into a server's folder. A copy that is there already stays: Horizon
/// prepares the files of its mods anew after every change.
pub fn give_to_server(mods: &[Installed], server: &Path) -> Result<()> {
    let dir = server.join("horizon-mods");
    fs::create_dir_all(&dir)?;
    let place = |m: &Installed| dir.join(m.path.file_name().unwrap_or_default());
    for old in fs::read_dir(&dir)?.flatten().map(|e| e.path()) {
        if !mods.iter().any(|m| place(m) == old && size(&m.path) == size(&old)) {
            if old.is_dir() { fs::remove_dir_all(&old)? } else { fs::remove_file(&old)? }
        }
    }
    for m in mods.iter().filter(|m| !place(m).exists()) {
        copy(&m.path, &place(m)).with_context(|| format!("Мод {} не скопирован на сервер", m.name))?;
    }
    fs::write(server.join(SWITCHES), mods.iter().map(|m| format!("mod.{}:true\n", m.id)).collect::<String>())?;
    Ok(())
}

/// How many files and bytes a file or folder holds.
fn size(path: &Path) -> (u64, u64) {
    if !path.is_dir() {
        return (1, fs::metadata(path).map_or(0, |m| m.len()));
    }
    let inside = fs::read_dir(path).into_iter().flatten().flatten().map(|e| size(&e.path()));
    inside.fold((0, 0), |a, b| (a.0 + b.0, a.1 + b.1))
}

fn copy(from: &Path, to: &Path) -> Result<()> {
    if !from.is_dir() {
        fs::copy(from, to)?;
        return Ok(());
    }
    fs::create_dir_all(to)?;
    for entry in fs::read_dir(from)?.flatten() {
        copy(&entry.path(), &to.join(entry.file_name()))?;
    }
    Ok(())
}

/// The server has made or opened `world` with `mods`: the world keeps them, as single-player's do.
pub fn keep_world_mods(world: &Path, mods: &[String]) -> Result<()> {
    if !mods.is_empty() && !world.join(WORLD_MODS).exists() {
        fs::write(world.join(WORLD_MODS), serde_json::to_string_pretty(&serde_json::json!({ "mods": mods }))?)?;
    }
    Ok(())
}

/// Installs a server's mod this launcher carries, without switching it on.
pub fn have_own(game: &Path, id: &str) -> Result<()> {
    if installed(game).iter().any(|m| m.id == id && m.enabled.is_some()) { Ok(()) } else { unpack_own(game, id) }
}

/// The content mods Horizon's next start plays with: `Some` to join a server that has these,
/// `None` for the player's own choice. The switches stay as they are: Horizon starts with the
/// mods of the last world (this file) as long as the switches are the same as then.
pub fn start_with(game: &Path, home: &Path, mods: Option<&[String]>) -> Result<()> {
    let path = home.join("last-content.json");
    let Some(mods) = mods else {
        if fs::read_to_string(&path).is_ok_and(|t| t.contains("for_server")) {
            fs::remove_file(&path)?;
        }
        return Ok(());
    };
    let content = content_mods(game);
    let ids = |keep: &dyn Fn(&Installed) -> bool| content.iter().filter(|m| keep(m)).map(|m| m.id.clone()).collect::<Vec<_>>();
    let start = serde_json::json!({ "mods": ids(&|m| mods.contains(&m.id)), "enabled": ids(&|m| m.enabled == Some(true)), "for_server": true });
    fs::write(&path, start.to_string())?;
    Ok(())
}

/// Adds mod `id` to a world made without it, or takes it out.
pub fn set_world_mod(game: &Path, folder: &str, id: &str, on: bool) -> Result<()> {
    let mut mods = world_mods(game, folder).unwrap_or_else(|| switches(game).into_iter().filter(|(_, on)| *on).map(|(id, _)| id).collect());
    mods.retain(|m| m != id);
    if on {
        mods.push(id.to_owned());
        mods.sort();
    }
    let text = serde_json::to_string_pretty(&serde_json::json!({ "mods": mods }))?;
    fs::write(game.join("saves").join(folder).join(WORLD_MODS), &text)?;
    // The friends' server has its own copy of the world.
    let on_server = game.with_file_name("friend-server").join(folder);
    if on_server.join("level.dat").exists() {
        fs::write(on_server.join(WORLD_MODS), &text)?;
    }
    Ok(())
}

/// Puts the X-ray into the game and turns it on, or turns it off: its files then stay, unused.
pub fn set_xray(game: &Path, on: bool) -> Result<()> {
    let (options, entry) = (game.join("options.txt"), format!("file/{XRAY_FILE}"));
    if !on {
        return disable_pack(&options, &entry);
    }
    unpack_xray(game)?;
    crate::skin::enable_pack(&options, &entry)
}

/// Whether the X-ray is in the game and on.
pub fn xray_on(game: &Path) -> bool {
    let options = fs::read_to_string(game.join("options.txt")).unwrap_or_default();
    let packs: Vec<String> = options.lines().find_map(|l| serde_json::from_str(l.strip_prefix("resourcePacks:")?).ok()).unwrap_or_default();
    packs.contains(&format!("file/{XRAY_FILE}")) && game.join("resourcepacks").join(XRAY_FILE).exists() && game.join("shaderpacks").join(SHADER).exists()
}

fn unpack_xray(game: &Path) -> Result<()> {
    let dir = game.join("resourcepacks");
    fs::create_dir_all(&dir)?;
    fs::write(dir.join(XRAY_FILE), XRAY_ZIP)?;
    unpack_over(XRAY_SHADER_ZIP, &game.join("shaderpacks").join(SHADER))
}

/// The game's own blocks the X-ray shows: those its resource pack has models for.
pub fn xray_blocks() -> Vec<String> {
    let zip = zip::ZipArchive::new(std::io::Cursor::new(XRAY_ZIP)).expect("bundled zip");
    let blocks = zip.file_names().filter_map(|n| n.strip_prefix("assets/minecraft/blockstates/")?.strip_suffix(".json"));
    blocks.map(str::to_owned).collect()
}

/// One installed add-on in the Horizon game folder.
pub struct Installed {
    pub id: String,
    pub name: String,
    pub path: PathBuf,
    /// Some for mods (they have an on/off switch), None for packs.
    pub enabled: Option<bool>,
    pub kind: &'static str,
}

/// Mods (folders with horizon-mod.toml, or .hmod files), resource packs and shader packs.
pub fn installed(game: &Path) -> Vec<Installed> {
    let switches = switches(game);
    let mut out = Vec::new();
    let entries = |folder: &str| -> Vec<PathBuf> {
        let mut list: Vec<PathBuf> = fs::read_dir(game.join(folder)).into_iter().flatten().flatten().map(|e| e.path()).collect();
        list.sort();
        list
    };
    for path in entries("horizon-mods") {
        let file_name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
        let id = if path.is_dir() {
            match fs::read_to_string(path.join("horizon-mod.toml")).ok().and_then(|t| manifest_value(&t, "id")) {
                Some(id) => id,
                None => continue,
            }
        } else if file_name.ends_with(".hmod") {
            // <id>-<version>.hmod
            file_name.trim_end_matches(".hmod").split('-').next().unwrap_or_default().to_owned()
        } else {
            continue;
        };
        let name = fs::read_to_string(path.join("horizon-mod.toml")).ok().and_then(|t| manifest_value(&t, "name")).unwrap_or_else(|| id.clone());
        out.push(Installed { enabled: Some(*switches.get(&id).unwrap_or(&false)), id, name, path, kind: "Мод" });
    }
    for (folder, kind) in [("resourcepacks", "Ресурс-пак"), ("shaderpacks", "Шейдеры")] {
        for path in entries(folder) {
            let name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
            if name.ends_with(".txt") || name.ends_with(".version") {
                continue; // a shader pack's saved options, ZyntraGlass' stamp
            }
            out.push(Installed { id: name.clone(), name, path, enabled: None, kind });
        }
    }
    // Native mods in the build (horizon-native-mods/*.hnmod); ✖ takes one out of the build.
    for path in entries(crate::native::MODS_DIR) {
        let name = path.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
        if name.ends_with(".hnmod") {
            out.push(Installed { id: name.clone(), name, path, enabled: None, kind: "Нативный" });
        }
    }
    out
}

fn manifest_value(toml: &str, key: &str) -> Option<String> {
    toml.lines().find_map(|l| {
        let (k, v) = l.split_once('=')?;
        (k.trim() == key).then(|| v.trim().trim_matches('"').to_owned())
    })
}

pub fn remove(item: &Installed) -> Result<()> {
    if item.path.is_dir() {
        fs::remove_dir_all(&item.path)?;
    } else {
        fs::remove_file(&item.path)?;
    }
    Ok(())
}

/// Connected glass for Horizon OptiFine, as in OptiFine: the frame between neighbouring glass
/// blocks disappears. The pack holds OptiFine CTM rules (`ctm_compact`) with tiles cut from
/// the game's own glass textures on this computer, so no Mojang texture ships with Zyntra.
pub const GLASS_FILE: &str = "ZyntraGlass.zip";
/// Raised when the tiles change, so an old pack is made again.
const GLASS_VERSION: &str = "4";
const GLASS_COLORS: [&str; 16] = [
    "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black",
];

/// Connected glass for Horizon OptiFine as a resource pack (Horizon reads `optifine/ctm`
/// rules only from packs), switched off for plain Horizon. `resources` is the folder holding
/// `assets/`: files an earlier launcher version put straight in there are taken out again.
pub fn apply_own_packs(game: &Path, resources: &Path, glass: bool) -> Result<()> {
    restore_own_packs(resources)?;
    fs::remove_file(game.join(".zyntra-glass.zip")).ok();
    fs::remove_file(game.join(".zyntra-glass.version")).ok();
    let options = game.join("options.txt");
    let entry = format!("file/{GLASS_FILE}");
    if !glass {
        return disable_pack(&options, &entry);
    }
    let dir = game.join("resourcepacks");
    let pack = dir.join(GLASS_FILE);
    let stamp = dir.join("ZyntraGlass.version");
    if !pack.exists() || fs::read_to_string(&stamp).ok().as_deref() != Some(GLASS_VERSION) {
        fs::create_dir_all(&dir)?;
        fs::write(&pack, glass_pack(&resources.join("assets/minecraft/textures/block"))?)?;
        fs::write(&stamp, GLASS_VERSION)?;
    }
    crate::skin::enable_pack(&options, &entry)
}

const OWN_RECORD: &str = "zyntra-own-packs.json";

fn orig_path(path: &Path) -> PathBuf {
    let mut name = path.file_name().unwrap_or_default().to_os_string();
    name.push(".zyntra-orig");
    path.with_file_name(name)
}

/// Takes out what the last launch put in and brings back the files it replaced.
fn restore_own_packs(resources: &Path) -> Result<()> {
    let path = resources.join(OWN_RECORD);
    let Ok(text) = fs::read_to_string(&path) else { return Ok(()) };
    let record: Vec<(String, bool)> = serde_json::from_str(&text).unwrap_or_default();
    for (name, had) in record {
        let target = resources.join(&name);
        fs::remove_file(&target).ok();
        if had {
            fs::rename(orig_path(&target), &target)?;
        }
    }
    fs::remove_file(path)?;
    Ok(())
}

fn glass_pack(blocks: &Path) -> Result<Vec<u8>> {
    use std::io::Write;
    use zip::write::SimpleFileOptions;
    let mut out = zip::ZipWriter::new(std::io::Cursor::new(Vec::new()));
    let opts = SimpleFileOptions::default();
    out.start_file("pack.mcmeta", opts)?;
    out.write_all(br#"{"pack":{"description":"Zyntra: connected glass","pack_format":15,"supported_formats":[15,999],"min_format":15,"max_format":999}}"#)?;
    let mut kinds = vec![("glass".to_owned(), "glass_pane".to_owned())];
    kinds.extend(GLASS_COLORS.iter().map(|c| (format!("{c}_stained_glass"), format!("{c}_stained_glass_pane"))));
    let mut made = 0;
    for (block, pane) in kinds {
        let Ok(texture) = image::open(blocks.join(format!("{block}.png"))) else { continue };
        let texture = texture.to_rgba8();
        let folder = format!("assets/minecraft/optifine/ctm/{block}");
        for (i, tile) in glass_tiles(&texture).iter().enumerate() {
            let mut png = std::io::Cursor::new(Vec::new());
            tile.write_to(&mut png, image::ImageFormat::Png)?;
            out.start_file(format!("{folder}/{i}.png"), opts)?;
            out.write_all(png.get_ref())?;
        }
        out.start_file(format!("{folder}/{block}.properties"), opts)?;
        write!(out, "matchBlocks={block} {pane}\nmethod=ctm_compact\ntiles=0-4\nconnect=block\n")?;
        made += 1;
    }
    if made == 0 {
        bail!("не найдены текстуры стекла в {}", blocks.display());
    }
    Ok(out.finish()?.into_inner())
}

/// The five `ctm_compact` tiles, in Horizon's order (each face is drawn from their quarters):
/// every border, none, left and right borders (joined above and below), top and bottom
/// borders (joined left and right), only the corner dots.
fn glass_tiles(texture: &image::RgbaImage) -> [image::RgbaImage; 5] {
    let (w, h) = texture.dimensions();
    // The frame is one texel of a 16 px texture; wider for larger packs.
    let edge = (w / 16).max(1);
    // A removed frame takes the glass's own fill: the commonest colour inside it, see-through
    // for clear glass, the tint for stained glass (a clear seam would show through otherwise).
    let mut counts: HashMap<[u8; 4], u32> = HashMap::new();
    for (x, y, px) in texture.enumerate_pixels() {
        if x >= edge && x < w - edge && y >= edge && y < h - edge {
            *counts.entry(px.0).or_default() += 1;
        }
    }
    let fill = image::Rgba(counts.into_iter().max_by_key(|(_, n)| *n).map_or([0; 4], |(c, _)| c));
    let clear = |keep: &dyn Fn(u32, u32) -> bool| {
        let mut tile = texture.clone();
        for (x, y, px) in tile.enumerate_pixels_mut() {
            let (left, right, top, bottom) = (x < edge, x >= w - edge, y < edge, y >= h - edge);
            if (left || right || top || bottom) && !keep(x, y) {
                *px = fill;
            }
        }
        tile
    };
    let side_x = |x: u32| x < edge || x >= w - edge;
    let side_y = |y: u32| y < edge || y >= h - edge;
    [
        texture.clone(),
        clear(&|_, _| false),
        // Joined above and below: the left and right lines stay.
        clear(&|x, _| side_x(x)),
        // Joined left and right: the top and bottom lines stay.
        clear(&|_, y| side_y(y)),
        // All four neighbours: only the corner dots stay.
        clear(&|x, y| side_x(x) && side_y(y)),
    ]
}

/// Takes a pack out of `resourcePacks` in options.txt.
fn disable_pack(options: &Path, entry: &str) -> Result<()> {
    let Ok(text) = fs::read_to_string(options) else { return Ok(()) };
    let prefix = "resourcePacks:";
    let mut changed = false;
    let lines: Vec<String> = text
        .lines()
        .map(|line| match line.strip_prefix(prefix).and_then(|l| serde_json::from_str::<Vec<String>>(l).ok()) {
            Some(mut list) if list.iter().any(|e| e == entry) => {
                list.retain(|e| e != entry);
                changed = true;
                format!("{prefix}{}", serde_json::to_string(&list).unwrap_or_default())
            }
            _ => line.to_owned(),
        })
        .collect();
    if changed {
        fs::write(options, lines.join("\n") + "\n")?;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A game folder of this test alone.
    fn game(name: &str) -> PathBuf {
        let root = std::env::temp_dir().join(format!("zyntra-test-{name}-{}", std::process::id()));
        fs::remove_dir_all(&root).ok();
        fs::create_dir_all(root.join("game/saves")).unwrap();
        fs::create_dir_all(root.join("home")).unwrap();
        root.join("game")
    }

    fn world(game: &Path, name: &str, mods: Option<&str>) {
        let dir = game.join("saves").join(name);
        fs::create_dir_all(&dir).unwrap();
        fs::write(dir.join("level.dat"), "").unwrap();
        if let Some(mods) = mods {
            fs::write(dir.join(WORLD_MODS), mods).unwrap();
        }
    }

    fn on(game: &Path) -> Option<bool> {
        installed(game).iter().find(|m| m.id == BEASTS_ID).and_then(|m| m.enabled)
    }

    #[test]
    fn a_bundled_mod_installs_switches_and_updates() {
        let game = game("own");
        assert!(is_own(BEASTS_ID) && !is_own("minimap"));
        assert_eq!(on(&game), None);
        install_own(&game, BEASTS_ID).unwrap();
        assert_eq!(on(&game), Some(true));
        assert!(adds_content(&game.join("horizon-mods").join(BEASTS_ID), BEASTS_ID));
        set_enabled(&game, BEASTS_ID, false).unwrap();
        assert_eq!(update_own(&game).unwrap(), Vec::<String>::new());
        // An older version is replaced as a whole, and stays off.
        let dir = game.join("horizon-mods").join(BEASTS_ID);
        fs::write(dir.join("horizon-mod.toml"), "id = \"zyntra_beasts\"\nversion = \"0.0.1\"\n").unwrap();
        fs::write(dir.join("old.json"), "").unwrap();
        assert_eq!(update_own(&game).unwrap().len(), 1);
        assert!(!dir.join("old.json").exists());
        assert_eq!(on(&game), Some(false));
        fs::remove_dir_all(game.parent().unwrap()).ok();
    }

    #[test]
    fn the_shader_pack_is_picked_dropped_and_updated() {
        let game = game("light");
        let settings = game.join("horizon-graphics.txt");
        fs::create_dir_all(&game).unwrap();
        fs::write(&settings, "preset:custom\npickedShaderPack:BSL.zip\n").unwrap();
        // Turning it off leaves another pack picked.
        set_light(&game, false).unwrap();
        assert!(fs::read_to_string(&settings).unwrap().contains("pickedShaderPack:BSL.zip"));
        set_light(&game, true).unwrap();
        assert_eq!(fs::read_to_string(&settings).unwrap(), "preset:custom\npickedShaderPack:Zyntra Light\n");
        assert!(crate::horizon::is_shader_pack(&game.join("shaderpacks").join(LIGHT)));
        assert_eq!(update_own(&game).unwrap(), Vec::<String>::new());
        let manifest = game.join("shaderpacks").join(LIGHT).join("horizon-shaders.toml");
        fs::write(&manifest, "version = \"0.0.1\"\n").unwrap();
        assert_eq!(update_own(&game).unwrap().len(), 1);
        assert!(fs::read_to_string(&manifest).unwrap().contains("[material]"));
        set_light(&game, false).unwrap();
        assert_eq!(fs::read_to_string(&settings).unwrap(), "preset:custom\npickedShaderPack:\n");
        fs::remove_dir_all(game.parent().unwrap()).ok();
    }

    #[test]
    fn the_xray_is_put_in_switched_and_updated() {
        let game = game("xray");
        let options = game.join("options.txt");
        fs::write(&options, "fov:0.0\nresourcePacks:[\"vanilla\",\"file/own.zip\"]\n").unwrap();
        assert!(!xray_on(&game));
        set_xray(&game, true).unwrap();
        assert!(xray_on(&game));
        assert!(crate::horizon::is_shader_pack(&game.join("shaderpacks").join(SHADER)));
        assert_eq!(update_own(&game).unwrap(), Vec::<String>::new());
        set_xray(&game, false).unwrap();
        assert!(!xray_on(&game));
        assert_eq!(fs::read_to_string(&options).unwrap(), "fov:0.0\nresourcePacks:[\"vanilla\",\"file/own.zip\"]\n");
        // The X-ray of an older Zyntra was the resource pack alone: it becomes the new one, on or off as it was.
        set_xray(&game, true).unwrap();
        fs::remove_dir_all(game.join("shaderpacks").join(SHADER)).unwrap();
        fs::write(game.join("resourcepacks").join(XRAY_FILE), "old").unwrap();
        assert_eq!(update_own(&game).unwrap(), [SHADER]);
        assert!(xray_on(&game));
        assert_eq!(fs::read(game.join("resourcepacks").join(XRAY_FILE)).unwrap(), XRAY_ZIP);
        let blocks = xray_blocks();
        assert!(["coal_ore", "deepslate_diamond_ore", "ancient_debris"].iter().all(|b| blocks.iter().any(|x| x == b)));
        assert!(!blocks.iter().any(|b| b == "stone"));
        fs::remove_dir_all(game.parent().unwrap()).ok();
    }

    #[test]
    fn worlds_keep_their_mods() {
        let game = game("worlds");
        install_own(&game, BEASTS_ID).unwrap();
        world(&game, "with", Some("{\"mods\": [\"zyntra_beasts\", \"other\"]}"));
        world(&game, "without", Some("{\"mods\": []}"));
        world(&game, "older", None);
        let with = |name: &str| worlds_with(&game, BEASTS_ID).into_iter().find(|(w, _)| w == name).unwrap().1;
        assert!(with("with") && !with("without") && with("older"));
        set_enabled(&game, BEASTS_ID, false).unwrap();
        assert!(with("with") && !with("older"));
        set_world_mod(&game, "without", BEASTS_ID, true).unwrap();
        set_world_mod(&game, "with", BEASTS_ID, false).unwrap();
        assert!(with("without") && !with("with"));
        assert_eq!(world_mods(&game, "with").unwrap(), ["other"]);
        fs::remove_dir_all(game.parent().unwrap()).ok();
    }

    #[test]
    fn a_server_gets_the_mods_of_its_world_and_a_guest_starts_with_them() {
        let game = game("server");
        let (home, server) = (game.with_file_name("home"), game.with_file_name("friend-server"));
        install_own(&game, CRYSTALS_ID).unwrap();
        world(&game, "beasts", Some("{\"mods\": [\"zyntra_beasts\"]}"));
        world(&game, "new", None);
        let given = |world: &str| {
            let mods = mods_for_server(&game, &game.join("saves").join(world)).unwrap();
            give_to_server(&mods, &server).unwrap();
            let mut there: Vec<String> = fs::read_dir(server.join("horizon-mods")).unwrap().flatten().map(|e| e.file_name().to_string_lossy().into_owned()).collect();
            there.sort();
            (there, fs::read_to_string(server.join(SWITCHES)).unwrap())
        };
        // The world's own mod, installed for it when missing; then the switched on one of a world without a list.
        assert_eq!(given("beasts"), (vec![BEASTS_ID.to_owned()], "mod.zyntra_beasts:true\n".to_owned()));
        assert_eq!(on(&game), Some(false));
        let made = fs::metadata(server.join("horizon-mods/zyntra_beasts/horizon-mod.toml")).unwrap().modified().unwrap();
        given("beasts");
        assert_eq!(made, fs::metadata(server.join("horizon-mods/zyntra_beasts/horizon-mod.toml")).unwrap().modified().unwrap());
        assert_eq!(given("new"), (vec![CRYSTALS_ID.to_owned()], "mod.zyntra_crystals:true\n".to_owned()));

        start_with(&game, &home, Some(&[BEASTS_ID.to_owned()])).unwrap();
        let start: serde_json::Value = serde_json::from_str(&fs::read_to_string(home.join("last-content.json")).unwrap()).unwrap();
        assert_eq!((&start["mods"][0], start["mods"].as_array().unwrap().len()), (&serde_json::json!(BEASTS_ID), 1));
        assert_eq!(start["enabled"], serde_json::json!([CRYSTALS_ID]));
        start_with(&game, &home, None).unwrap();
        assert!(!home.join("last-content.json").exists());
        // Horizon's own record of the last world is left alone.
        fs::write(home.join("last-content.json"), "{\"enabled\":[],\"mods\":[]}").unwrap();
        start_with(&game, &home, None).unwrap();
        assert!(home.join("last-content.json").exists());
        fs::remove_dir_all(game.parent().unwrap()).ok();
    }
}
