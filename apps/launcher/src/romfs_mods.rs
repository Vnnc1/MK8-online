use serde::Serialize;
use std::{
    collections::BTreeMap,
    fs,
    io::{self, Write},
    path::{Path, PathBuf},
};

const MAX_MODS: usize = 128; // runtime usermods.c

pub fn folder(local: &Path) -> PathBuf {
    local.join("user-no-mii/mods")
}

#[derive(Serialize)]
pub struct Mod {
    id: String,
    enabled: bool,
    #[serde(skip)]
    line: Option<usize>,
}

fn read_ini(dir: &Path) -> io::Result<Vec<u8>> {
    match fs::read(dir.join("mods.ini")) {
        Err(error) if error.kind() == io::ErrorKind::NotFound => Ok(Vec::new()),
        contents => contents,
    }
}

fn valid_id(id: &str) -> bool {
    !id.is_empty()
        && id.len() < 96
        && !id.starts_with('#')
        && !matches!(id, "." | "..")
        && !id.contains(['/', '\\', ':', '=', '\r', '\n', '\0'])
}

fn entry(line: &[u8]) -> Option<(&str, bool)> {
    let (id, value) = std::str::from_utf8(line).ok()?.split_once('=')?;
    valid_id(id).then(|| {
        (
            id,
            value.trim().parse::<i32>().is_ok_and(|value| value != 0),
        )
    })
}

fn catalog(dir: &Path, ini: &[u8]) -> io::Result<Vec<Mod>> {
    let folders = match fs::read_dir(dir) {
        Ok(folders) => folders,
        Err(error) if error.kind() == io::ErrorKind::NotFound => return Ok(Vec::new()),
        Err(error) => return Err(error),
    };
    let mut installed = BTreeMap::new();
    for item in folders {
        let item = item?;
        let Ok(id) = item.file_name().into_string() else {
            continue;
        };
        if valid_id(&id) && item.path().is_dir() {
            installed.insert(id, item.path().join("romfs").is_dir());
        }
    }
    // The runtime takes the first listed occurrence, then appends new folders sorted and off.
    let listed = ini
        .split_inclusive(|&byte| byte == b'\n')
        .enumerate()
        .filter_map(|(line_number, line)| {
            let (id, enabled) = entry(line)?;
            let romfs = installed.remove(id)?;
            Some((
                romfs,
                Mod {
                    id: id.to_owned(),
                    enabled,
                    line: Some(line_number),
                },
            ))
        })
        .collect::<Vec<_>>();
    let new = installed
        .into_iter()
        .filter(|(id, _)| !id.starts_with('.'))
        .map(|(id, romfs)| {
            (
                romfs,
                Mod {
                    id,
                    enabled: false,
                    line: None,
                },
            )
        });
    Ok(listed
        .into_iter()
        .chain(new)
        .take(MAX_MODS)
        .filter_map(|(romfs, item)| romfs.then_some(item))
        .collect())
}

pub fn list(local: &Path) -> io::Result<Vec<Mod>> {
    let dir = folder(local);
    catalog(&dir, &read_ini(&dir)?)
}

pub fn any_enabled(local: &Path) -> bool {
    let dir = folder(local);
    let Ok(ini) = read_ini(&dir) else {
        return false;
    };
    catalog(&dir, &ini).is_ok_and(|mods| mods.iter().any(|item| item.enabled))
        // Preserve the warning for older Windows installations with locally encoded names.
        || ini.split(|&byte| byte == b'\n').any(|line| {
            let line = String::from_utf8_lossy(line);
            entry(line.as_bytes()).is_some_and(|(id, enabled)| enabled && id.contains('\u{fffd}'))
        })
}

pub fn set_enabled(local: &Path, id: &str, enabled: bool) -> Result<Vec<Mod>, String> {
    let dir = folder(local);
    let ini = read_ini(&dir).map_err(|error| error.to_string())?;
    let mut mods = catalog(&dir, &ini).map_err(|error| error.to_string())?;
    let item = mods
        .iter_mut()
        .find(|item| item.id == id)
        .ok_or("Mod RomFS não encontrado.")?;
    if item.enabled != enabled {
        item.enabled = enabled;
        let line = item.line;
        let setting = format!("{id}={}\n", u8::from(enabled));
        let mut output = Vec::new();
        for (index, original) in ini.split_inclusive(|&byte| byte == b'\n').enumerate() {
            output.extend_from_slice(if line == Some(index) {
                setting.as_bytes()
            } else {
                original
            });
        }
        if line.is_none() {
            // Keep the order of folders that the runtime would have discovered before this edit.
            if !output.is_empty() && !output.ends_with(b"\n") {
                output.push(b'\n');
            }
            for item in mods.iter().filter(|item| item.line.is_none()) {
                output.extend_from_slice(
                    format!("{}={}\n", item.id, u8::from(item.enabled)).as_bytes(),
                );
            }
        }
        let staged = dir.join(format!("mods.launcher.{}.tmp", std::process::id()));
        let mut file = fs::File::create_new(&staged).map_err(|error| error.to_string())?;
        let written = file.write_all(&output).and_then(|()| file.sync_all());
        drop(file);
        if let Err(error) = written.and_then(|()| fs::rename(&staged, dir.join("mods.ini"))) {
            let _ = fs::remove_file(&staged);
            return Err(error.to_string());
        }
    }
    Ok(mods)
}
