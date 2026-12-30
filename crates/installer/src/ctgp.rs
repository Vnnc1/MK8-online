//! CTGP Deluxe as an optional course pack (toolchain/ctgp_pack.py, import_ctgp.py).
//!
//! The pack is an overlay in `<data>/ctgp/pack` built from the player's own copy. The launcher switches it on or
//! off (`ctgp.json`); with it on, the game gets `MK8_ROMFS_OVERLAY` and its own saves (`save-ctgp`, seeded once
//! from the regular saves), so records and ghosts made on CTGP courses never mix with the base game's. The base
//! game and the DLC are never changed: base only, base + DLC, base + CTGP and base + DLC + CTGP all work.
use mk8_manifest::{save, Installation, Result};
use serde::{Deserialize, Serialize};
use serde_json::Value;
use sha2::{Digest, Sha256};
use std::{
    fs,
    path::{Path, PathBuf},
};

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
struct Preference {
    enabled: bool,
}

#[derive(Serialize)]
pub struct Status {
    pub state: &'static str,
    pub installed: bool,
    pub enabled: bool,
    pub detail: String,
    pub courses: u64,
    pub base_courses: u64,
    pub names_verified: bool,
    pub private_rooms: bool,
    pub online: bool,
    /// "base": in place of the base game's cups (+4 DLC cups); "dlc" / "dlc-late": CTGP cups 1-12 / 5-16 in place
    /// of the DLC's cups only; "added": all 16 as cups of their own after the game's (a third and a fourth page).
    pub layout: String,
}

fn pack(local: &Path) -> PathBuf {
    local.join("ctgp/pack")
}

pub fn enabled(local: &Path) -> Result<bool> {
    match fs::read(local.join("ctgp.json")) {
        Ok(bytes) => serde_json::from_slice::<Preference>(&bytes)
            .map(|value| value.enabled)
            .map_err(|_| "Preferência do CTGP inválida.".into()),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => Ok(false),
        Err(error) => Err(error.to_string()),
    }
}

/// The manifest, or None without a pack. `full` also checks every recorded file (size) and that nothing extra
/// was added. Status, enabling and launch check the overlay itself.
fn manifest(local: &Path, full: bool) -> Result<Option<Value>> {
    let root = pack(local);
    let path = root.join("manifest.json");
    let bytes = match fs::read(&path) {
        Ok(bytes) => bytes,
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            return if root.try_exists().map_err(|e| e.to_string())? {
                Err("CTGP: importação incompleta; importe novamente.".into())
            } else {
                Ok(None)
            };
        }
        Err(error) => return Err(error.to_string()),
    };
    let value: Value =
        serde_json::from_slice(&bytes).map_err(|_| "CTGP: manifesto inválido.".to_string())?;
    let files = value["files"]
        .as_object()
        .filter(|_| value["kind"] == "ctgp-deluxe" && value["schema"] == 1)
        .ok_or("CTGP: manifesto inválido.")?;
    if files.is_empty() {
        return Err("CTGP: manifesto sem arquivos.".into());
    }
    if full {
        let romfs = root.join("romfs");
        for (rel, entry) in files {
            if rel.contains([':', '\\'])
                || rel.split('/').any(|part| matches!(part, "" | "." | ".."))
            {
                return Err("CTGP: caminho inválido no manifesto.".into());
            }
            let size = fs::metadata(romfs.join(rel))
                .ok()
                .filter(|m| m.is_file())
                .map(|m| m.len());
            if size != entry["bytes"].as_u64() {
                return Err(format!(
                    "CTGP: arquivo ausente ou alterado: {rel}. Importe novamente."
                ));
            }
        }
        if count_files(&romfs)? != files.len() {
            return Err("CTGP: arquivos inesperados na sobreposição. Importe novamente.".into());
        }
    }
    Ok(Some(value))
}

fn count_files(dir: &Path) -> Result<usize> {
    let meta = fs::symlink_metadata(dir).map_err(|e| e.to_string())?;
    #[cfg(windows)]
    let link = std::os::windows::fs::MetadataExt::file_attributes(&meta) & 0x400 != 0;
    #[cfg(not(windows))]
    let link = meta.is_symlink();
    if !meta.is_dir() || link {
        return Err("CTGP: link na sobreposição recusado.".into());
    }
    let mut total = 0;
    for entry in fs::read_dir(dir).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let kind = entry.file_type().map_err(|e| e.to_string())?;
        if !kind.is_dir() && !kind.is_file() {
            return Err("CTGP: link na sobreposição recusado.".into());
        }
        total += if kind.is_dir() {
            count_files(&entry.path())?
        } else {
            1
        };
    }
    Ok(total)
}

pub fn status(local: &Path, install: Option<&Installation>) -> Status {
    let mut value = Status {
        state: "unprepared",
        installed: false,
        enabled: false,
        detail: String::new(),
        courses: 0,
        base_courses: 0,
        names_verified: false,
        private_rooms: false,
        online: false,
        layout: String::new(),
    };
    let Some(install) = install else {
        return value;
    };
    if !install.pack_supported {
        value.state = "unsupported";
        value.detail = "Atualize a build para usar o CTGP.".into();
        return value;
    }
    match manifest(local, true).and_then(|m| Ok((m, enabled(local)?))) {
        Ok((Some(m), preference)) => {
            value.installed = true;
            value.enabled = preference;
            value.state = "ready";
            value.courses = m["courses"].as_u64().unwrap_or(0);
            value.base_courses = m["base_courses"].as_u64().unwrap_or(0);
            value.names_verified = m["names_verified"].as_bool().unwrap_or(false);
            value.private_rooms = room_layout(&m, install);
            value.online = online_layout(&m, install);
            value.layout = m["layout"].as_str().unwrap_or("base").to_string();
        }
        Ok((None, _)) => value.state = "missing",
        Err(error) => {
            value.state = "invalid";
            value.detail = error;
        }
    }
    value
}

pub fn set_enabled(local: &Path, install: &Installation, value: bool) -> Result<()> {
    if !install.pack_supported {
        return Err("Atualize a build para usar o CTGP.".into());
    }
    if manifest(local, value)?.is_none() {
        return Err("Importe o CTGP antes de ativar ou desativar.".into());
    }
    save(&local.join("ctgp.json"), &Preference { enabled: value })
}

/// The overlay folder to serve, verified, or None with the pack off (or absent).
pub fn launch_overlay(local: &Path, install: &Installation) -> Result<Option<PathBuf>> {
    if !enabled(local)? {
        return Ok(None);
    }
    if !install.pack_supported {
        return Err(
            "Atualize a build para usar o CTGP ou desative-o em Jogar → Conteúdo adicional.".into(),
        );
    }
    match manifest(local, true)? {
        Some(_) => Ok(Some(pack(local).join("romfs"))),
        None => Err("CTGP ativado sem pacote importado. Importe-o ou desative-o.".into()),
    }
}

/// The added cups the game gets at launch (`MK8_CUPS_EXTRA`): the "added" layout's, recorded in its manifest;
/// empty with the pack off or another layout. A game library without them is refused rather than launched with
/// the pack's cups missing.
pub fn launch_cups(local: &Path, install: &Installation) -> Result<String> {
    if launch_overlay(local, install)?.is_none() {
        return Ok(String::new());
    }
    let value = manifest(local, false)?.ok_or("CTGP: pacote ausente.")?;
    if value["layout"].as_str() != Some("added") {
        return Ok(String::new());
    }
    if !install.cups_supported {
        return Err(
            "Atualize a build para usar as copas novas do CTGP ou importe-o em outra disposição."
                .into(),
        );
    }
    value["cups_extra"]
        .as_str()
        .filter(|cups| {
            !cups.is_empty()
                && cups.len() <= 4096
                && cups
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b"_:,;=".contains(&b))
        })
        .map(str::to_string)
        .ok_or_else(|| "CTGP: copas do pacote inválidas. Importe novamente.".into())
}

// toolchain/ctgp_pack.py, revision 5 of the 1.1.1 mapping.
const PLUGIN_111: &str = "66771c3c609330649e95c30226528880e060ad649eadaf37db0356044d351345";
// SHA-256 of ctgp_pack.cups_extra(). A slot is meaningful only with the same donor and folder.
const ADDED_111: &str = "c8992cef1cca952aec4c7788020f840a8972e6ae8a4016c4d1a67fdf7ed45ab3";
pub const PRIVATE_ROOM_REQUIRED: &str = "O CTGP Deluxe exige uma sala privada com o mesmo pacote.";
pub const ONLINE_REQUIRED: &str =
    "Para jogar online com o CTGP, atualize a build e importe o CTGP Deluxe 1.1.1 em copas novas.";

fn room_layout(pack: &Value, install: &Installation) -> bool {
    (pack["layout"] == "base"
        || (pack["layout"] == "added"
            && install.cups_supported
            && install.ctgp_votes_supported
            && pack["cups_extra"].as_str().is_some_and(|s| {
                s.len() <= 4096 && format!("{:x}", Sha256::digest(s.as_bytes())) == ADDED_111
            })))
        && pack["revision"] == 5
        && pack["names_verified"] == true
        && pack["plugin_sha256"] == PLUGIN_111
        && pack["courses"] == 64
        && pack["base_courses"] == 48
}

// A mixed room must be able to load the original course regardless of the winning vote.
fn online_layout(pack: &Value, install: &Installation) -> bool {
    install.pack_supported
        && install.infinity_supported
        && install.online_entry_supported
        && install.custom_tracks_supported
        && install.ctgp_friends_supported
        && pack["layout"] == "added"
        && room_layout(pack, install)
        && pack["files"].as_object().is_some_and(|files| {
            files.keys().all(|path| {
                matches!(
                    path.as_str(),
                    "mk8-ctgp-platforms.bin" | "Audio/Static/BGM.bars"
                ) || path.starts_with("UI/")
                    || path.starts_with("Audio/Resource/Stream/CTGP")
                    || path.strip_prefix("Course/CTGP").is_some_and(|rest| {
                        rest.split_once('/').is_some_and(|(n, _)| {
                            n.len() == 2 && matches!(n.parse::<u8>(), Ok(1..=64))
                        })
                    })
            })
        })
}

pub fn online_available(local: &Path, install: &Installation) -> Result<bool> {
    Ok(manifest(local, false)?.is_some_and(|m| online_layout(&m, install)))
}

/// Recheck the actual files and the room's course mapping, including DLC availability, at launch.
pub fn launch_identity(local: &Path, install: &Installation) -> Result<Option<String>> {
    checked_identity(local, install, false)
}

pub fn online_identity(local: &Path, install: &Installation) -> Result<String> {
    checked_identity(local, install, true)?.ok_or_else(|| ONLINE_REQUIRED.into())
}

fn checked_identity(local: &Path, install: &Installation, online: bool) -> Result<Option<String>> {
    if !enabled(local)? {
        return Ok(None);
    }
    let value = manifest(local, true)?.ok_or("CTGP: pacote ausente.")?;
    if online && !online_layout(&value, install) {
        return Err(ONLINE_REQUIRED.into());
    }
    let added = value["layout"] == "added";
    let dlc = crate::dlc::launch_root(local, install)?.is_some();
    if !install.pack_supported || !room_layout(&value, install) || (!added && dlc) {
        return Err("Para salas privadas, atualize a build e importe o CTGP Deluxe 1.1.1 em copas novas ou substitua as copas do jogo base e desative o DLC.".into());
    }
    let files = value["files"].as_object().unwrap();
    // The replacement layout has three extra folders for Animal Crossing's seasons.
    let complete = |dir: &str| {
        files.contains_key(&format!("{dir}/course_model.szs"))
            && files.contains_key(&format!("{dir}/course_muunt.byaml"))
            && files.contains_key(&format!("{dir}/course_kcl.szs"))
    };
    let ready = if added {
        (1..=64).all(|n| complete(&format!("Course/CTGP{n:02}")))
    } else {
        files
            .keys()
            .filter_map(|name| name.strip_suffix("/course_kcl.szs"))
            .filter(|dir| dir.starts_with("Course/") && complete(dir))
            .count()
            == 67
    };
    if !ready {
        return Err("CTGP: pistas incompletas. Importe novamente.".into());
    }
    // The import manifest records sizes. A linked source can change without changing its size.
    let root = pack(local).join("romfs");
    let mut hash = Sha256::new();
    if added {
        hash.update(b"mk8-ctgp-added-v1\0");
        hash.update(ADDED_111);
        hash.update([u8::from(dlc)]);
    } else {
        hash.update(b"mk8-ctgp-base-v1\0");
    }
    let mut paths = files.keys().collect::<Vec<_>>();
    paths.sort_unstable();
    for path in paths {
        let file = mk8_manifest::hash_file(&root.join(path))?;
        hash.update(path.as_bytes());
        hash.update([0]);
        hash.update(file.sha256);
    }
    Ok(Some(format!("{:x}", hash.finalize())))
}

/// The save folder for a session with the pack on: `save-ctgp`, created once as a copy of `save` (the player's
/// progress carries over; what is earned on CTGP courses stays there).
pub fn save_folder(saves: &Path) -> Result<PathBuf> {
    seed_save(saves, crate::save_import::Target::Ctgp.folder(saves))
}

pub(crate) fn seed_save(saves: &Path, target: PathBuf) -> Result<PathBuf> {
    if !target.try_exists().map_err(|e| e.to_string())? {
        let source = crate::save_import::Target::Regular.folder(saves);
        let pending = target.with_extension("pending");
        if pending.try_exists().map_err(|e| e.to_string())? {
            fs::remove_dir_all(&pending).map_err(|e| e.to_string())?;
        }
        if source.is_dir() {
            copy_tree(&source, &pending)?;
        } else {
            fs::create_dir_all(&pending).map_err(|e| e.to_string())?;
        }
        fs::rename(&pending, &target).map_err(|e| e.to_string())?;
    }
    Ok(target)
}

fn copy_tree(from: &Path, to: &Path) -> Result<()> {
    fs::create_dir_all(to).map_err(|e| e.to_string())?;
    for entry in fs::read_dir(from).map_err(|e| e.to_string())? {
        let entry = entry.map_err(|e| e.to_string())?;
        let kind = entry.file_type().map_err(|e| e.to_string())?;
        if kind.is_symlink() {
            return Err("Save com link recusado.".into());
        }
        let target = to.join(entry.file_name());
        if kind.is_dir() {
            copy_tree(&entry.path(), &target)?;
        } else {
            fs::copy(entry.path(), target).map_err(|e| e.to_string())?;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use mk8_manifest::{hash_file, Installation};
    use serde_json::json;
    use std::collections::BTreeMap;

    fn install(local: &Path, supported: bool) -> Installation {
        let exe = local.join("exe.bin");
        fs::write(&exe, b"exe").unwrap();
        Installation {
            schema: 2,
            identity: "teste".into(),
            profile: "mk8d-smm2-experimental".into(),
            executable: hash_file(&exe).unwrap(),
            data_root: local.join("game-data/test"),
            shader_root: local.join("shaders"),
            gameplay_verified: false,
            dlc_supported: true,
            pack_supported: supported,
            cups_supported: supported,
            custom_tracks_supported: false,
            ctgp_votes_supported: false,
            ctgp_friends_supported: false,
            temporal_upscaling_supported: false,
            romfs_long_paths_supported: false,
            infinity_supported: false,
            online_entry_supported: false,
            live_settings_supported: false,
            menu_themes_supported: false,
            menu_light_themes_supported: false,
            native_menu_palettes: false,
            split_screen_60fps_supported: false,
            bloom_supported: false,
            incident_capture_supported: false,
            controller_vibration_supported: false,
            rumble_intensity_supported: false,
            dualsense_hd_supported: false,
            stick_deadzone_supported: false,
            course_music_supported: false,
            direct_lan_guest_supported: false,
            files: BTreeMap::new(),
        }
    }

    fn fixture_pack(local: &Path) {
        let romfs = pack(local).join("romfs/Course/Gu_FirstCircuit");
        fs::create_dir_all(&romfs).unwrap();
        fs::write(romfs.join("course_model.szs"), b"modelo").unwrap();
        let manifest = serde_json::json!({"schema":1,"kind":"ctgp-deluxe","courses":64,"base_courses":48,
            "names_verified":true,"files":{"Course/Gu_FirstCircuit/course_model.szs":{"bytes":6}}});
        fs::write(
            pack(local).join("manifest.json"),
            serde_json::to_vec(&manifest).unwrap(),
        )
        .unwrap();
    }

    fn temp(name: &str) -> PathBuf {
        let local = std::env::temp_dir().join(format!("mk8-ctgp-{name}-{}", std::process::id()));
        let _ = fs::remove_dir_all(&local);
        fs::create_dir_all(&local).unwrap();
        local
    }

    #[test]
    fn private_rooms_require_fixed_slots_and_hash_contents_instead_of_sizes() {
        let local = temp("room");
        let install = install(&local, true);
        let dir = pack(&local);
        let mut data = json!({"schema":1, "kind":"ctgp-deluxe", "revision":5, "layout":"base",
            "plugin_sha256":PLUGIN_111, "names_verified":true, "courses":64, "base_courses":48,
            "files":{}});
        for i in 0..67 {
            let course = format!("Course/Test{i}");
            fs::create_dir_all(dir.join("romfs").join(&course)).unwrap();
            for name in ["course_model.szs", "course_kcl.szs", "course_muunt.byaml"] {
                let rel = format!("{course}/{name}");
                fs::write(dir.join("romfs").join(&rel), b"test").unwrap();
                data["files"][rel] = json!({"bytes":4});
            }
        }
        let path = dir.join("manifest.json");
        save(&path, &data).unwrap();
        assert_eq!(launch_identity(&local, &install).unwrap(), None);
        set_enabled(&local, &install, true).unwrap();
        let identity = launch_identity(&local, &install).unwrap().unwrap();
        assert_eq!(identity.len(), 64);
        data["source"] = json!("another computer");
        save(&path, &data).unwrap();
        assert_eq!(
            launch_identity(&local, &install).unwrap(),
            Some(identity.clone())
        );
        fs::write(dir.join("romfs/Course/Test0/course_kcl.szs"), b"edit").unwrap();
        assert_ne!(launch_identity(&local, &install).unwrap(), Some(identity));
        for layout in ["added", "dlc", "dlc-late"] {
            data["layout"] = json!(layout);
            save(&path, &data).unwrap();
            assert!(!status(&local, Some(&install)).private_rooms);
            assert!(launch_identity(&local, &install).is_err());
            assert!(launch_overlay(&local, &install).unwrap().is_some());
        }
        fs::remove_dir_all(local).unwrap();
    }

    #[test]
    fn the_pack_is_optional_and_switches_without_touching_its_files() {
        let local = temp("toggle");
        let install = install(&local, true);
        assert_eq!(status(&local, Some(&install)).state, "missing");
        assert!(set_enabled(&local, &install, true).is_err());
        assert_eq!(launch_overlay(&local, &install).unwrap(), None);
        fixture_pack(&local);
        let ready = status(&local, Some(&install));
        assert_eq!(
            (ready.state, ready.installed, ready.enabled),
            ("ready", true, false)
        );
        assert_eq!((ready.courses, ready.base_courses), (64, 48));
        assert_eq!(ready.layout, "base"); // (a pack from before the layouts)
        assert_eq!(launch_overlay(&local, &install).unwrap(), None); // imported but off by default
        set_enabled(&local, &install, true).unwrap();
        assert_eq!(
            launch_overlay(&local, &install).unwrap(),
            Some(pack(&local).join("romfs"))
        );
        set_enabled(&local, &install, false).unwrap();
        assert_eq!(launch_overlay(&local, &install).unwrap(), None);
        assert!(pack(&local)
            .join("romfs/Course/Gu_FirstCircuit/course_model.szs")
            .is_file());
        fs::remove_dir_all(&local).unwrap();
    }

    #[test]
    fn a_changed_pack_or_an_old_runtime_never_launches_as_if_it_were_on() {
        let local = temp("invalid");
        let mut install = install(&local, true);
        fixture_pack(&local);
        set_enabled(&local, &install, true).unwrap();
        let model = pack(&local).join("romfs/Course/Gu_FirstCircuit/course_model.szs");
        fs::write(&model, b"outro tamanho").unwrap();
        let changed = status(&local, Some(&install));
        assert_eq!(
            (changed.state, changed.installed, changed.enabled),
            ("invalid", false, false)
        );
        assert!(set_enabled(&local, &install, true).is_err());
        assert!(launch_overlay(&local, &install).is_err());
        fs::write(&model, b"modelo").unwrap();
        fs::write(pack(&local).join("romfs/extra.bin"), b"x").unwrap();
        assert!(launch_overlay(&local, &install).is_err());
        fs::remove_file(pack(&local).join("romfs/extra.bin")).unwrap();
        assert!(launch_overlay(&local, &install).unwrap().is_some());
        install.pack_supported = false;
        assert_eq!(status(&local, Some(&install)).state, "unsupported");
        assert!(launch_overlay(&local, &install).is_err());
        install.pack_supported = true;
        fs::write(pack(&local).join("manifest.json"), b"{}").unwrap();
        assert_eq!(status(&local, Some(&install)).state, "invalid");
        assert!(launch_overlay(&local, &install).is_err());
        fs::write(local.join("ctgp.json"), br#"{"enabled":"sim"}"#).unwrap();
        assert!(launch_overlay(&local, &install).is_err());
        fs::remove_dir_all(&local).unwrap();
    }

    #[test]
    fn the_added_layout_gives_the_game_its_cups_only_when_the_build_takes_them() {
        let local = temp("cups");
        fixture_pack(&local);
        let mut install = install(&local, true);
        set_enabled(&local, &install, true).unwrap();
        assert_eq!(launch_cups(&local, &install).unwrap(), ""); // (a pack in another layout)
        let path = local.join("ctgp/pack/manifest.json");
        let mut value: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
        value["layout"] = json!("added");
        value["cups_extra"] =
            json!("30000=27:31000:CTGP01,28:31001:CTGP02,19:31002:CTGP03,17:31003:CTGP04");
        fs::write(&path, serde_json::to_vec(&value).unwrap()).unwrap();
        assert_eq!(
            launch_cups(&local, &install).unwrap(),
            "30000=27:31000:CTGP01,28:31001:CTGP02,19:31002:CTGP03,17:31003:CTGP04"
        );
        install.cups_supported = false; // (a game library from before the added cups)
        assert!(launch_cups(&local, &install).is_err());
        install.cups_supported = true;
        value["cups_extra"] = json!("27:31000:CTGP01 & calc");
        fs::write(&path, serde_json::to_vec(&value).unwrap()).unwrap();
        assert!(launch_cups(&local, &install).is_err());
        set_enabled(&local, &install, false).unwrap();
        assert_eq!(launch_cups(&local, &install).unwrap(), ""); // (the pack off)
        let _ = fs::remove_dir_all(&local);
    }

    #[test]
    fn ctgp_saves_start_as_a_copy_and_stay_apart() {
        let local = temp("saves");
        let saves = local.join("user-no-mii");
        fs::create_dir_all(saves.join("save/user")).unwrap();
        fs::write(saves.join("save/user/progress.bin"), b"base").unwrap();
        let target = save_folder(&saves).unwrap();
        assert_eq!(fs::read(target.join("user/progress.bin")).unwrap(), b"base");
        fs::write(target.join("user/progress.bin"), b"ctgp").unwrap();
        assert_eq!(save_folder(&saves).unwrap(), target); // seeded only once
        assert_eq!(fs::read(target.join("user/progress.bin")).unwrap(), b"ctgp");
        let course = seed_save(&saves, saves.join("save-tracks-first")).unwrap();
        fs::write(course.join("user/progress.bin"), b"new cup").unwrap();
        let second = seed_save(&saves, saves.join("save-tracks-second")).unwrap();
        assert_eq!(fs::read(second.join("user/progress.bin")).unwrap(), b"base");
        assert_eq!(fs::read(target.join("user/progress.bin")).unwrap(), b"ctgp");
        assert_eq!(
            fs::read(saves.join("save/user/progress.bin")).unwrap(),
            b"base"
        );
        fs::remove_dir_all(&local).unwrap();
    }
}
