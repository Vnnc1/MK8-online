//! Read-only inventory. Folder totals count paths, global totals count file identities.
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::{HashMap, HashSet},
    fs, io,
    io::Read,
    path::{Path, PathBuf},
    sync::{
        atomic::{AtomicBool, AtomicU64, Ordering},
        Arc, Mutex,
    },
};

#[cfg(windows)]
fn identity(path: &Path, _: &fs::Metadata) -> io::Result<(u64, u64)> {
    use std::os::windows::{fs::OpenOptionsExt, io::AsRawHandle};
    use windows_sys::Win32::Storage::FileSystem::{
        GetFileInformationByHandle, BY_HANDLE_FILE_INFORMATION, FILE_FLAG_OPEN_REPARSE_POINT,
    };
    let file = fs::OpenOptions::new()
        .access_mode(0)
        .custom_flags(FILE_FLAG_OPEN_REPARSE_POINT)
        .open(path)?;
    let mut info = BY_HANDLE_FILE_INFORMATION::default();
    // SAFETY: file owns this handle for the call and info is writable.
    if unsafe { GetFileInformationByHandle(file.as_raw_handle(), &mut info) } == 0 {
        return Err(io::Error::last_os_error());
    }
    Ok((
        info.dwVolumeSerialNumber.into(),
        (u64::from(info.nFileIndexHigh) << 32) | u64::from(info.nFileIndexLow),
    ))
}

#[cfg(unix)]
fn identity(_: &Path, meta: &fs::Metadata) -> io::Result<(u64, u64)> {
    use std::os::unix::fs::MetadataExt;
    Ok((meta.dev(), meta.ino()))
}

#[derive(Default)]
pub struct Progress {
    cancelled: AtomicBool,
    files: AtomicU64,
    compared: AtomicU64,
    folder: Mutex<PathBuf>,
}

impl Progress {
    pub fn cancel(&self) {
        self.cancelled.store(true, Ordering::Relaxed);
    }
    pub fn status(&self) -> Value {
        json!({"files":self.files.load(Ordering::Relaxed),
            "compared":self.compared.load(Ordering::Relaxed),
            "folder":self.folder.lock().unwrap().to_string_lossy()})
    }
    fn stopped(&self) -> bool {
        self.cancelled.load(Ordering::Relaxed)
    }
    fn digest(&self, path: &Path, size: u64, buffer: &mut [u8]) -> io::Result<[u8; 32]> {
        *self.folder.lock().unwrap() = path.parent().unwrap_or(path).to_owned();
        let mut file = fs::File::open(path)?;
        let mut hash = Sha256::new();
        let mut total = 0;
        loop {
            if self.stopped() {
                return Err(io::ErrorKind::Interrupted.into());
            }
            let n = file.read(buffer)?;
            if n == 0 {
                break;
            }
            total += n as u64;
            if total > size {
                return Err(io::ErrorKind::InvalidData.into());
            }
            hash.update(&buffer[..n]);
        }
        if total != size {
            return Err(io::ErrorKind::UnexpectedEof.into());
        }
        self.compared.fetch_add(1, Ordering::Relaxed);
        Ok(hash.finalize().into())
    }
}

#[derive(Default)]
struct Inventory {
    progress: Arc<Progress>,
    seen: HashSet<(u64, u64)>,
    candidates: HashMap<u64, Vec<PathBuf>>,
    folders: Vec<(u64, PathBuf)>,
    unique: u64,
    skipped: usize,
}

impl Inventory {
    fn visit(&mut self, path: &Path, deep: bool, depth: usize) -> io::Result<u64> {
        if depth > 128 {
            return Err(io::ErrorKind::InvalidData.into());
        }
        let meta = fs::symlink_metadata(path)?;
        #[cfg(windows)]
        {
            use std::os::windows::fs::MetadataExt;
            if meta.file_attributes() & 0x400 != 0 {
                return Err(io::ErrorKind::InvalidData.into());
            }
        }
        if meta.is_dir() {
            *self.progress.folder.lock().unwrap() = path.to_owned();
            let mut size = 0;
            for entry in fs::read_dir(path)? {
                if self.progress.stopped() {
                    break;
                }
                match entry.and_then(|e| self.visit(&e.path(), deep, depth + 1)) {
                    Ok(bytes) => size += bytes,
                    Err(_) => self.skipped += 1,
                }
            }
            if size > 0 {
                self.folders.push((size, path.to_owned()));
            }
            return Ok(size);
        }
        if !meta.is_file() {
            return Err(io::ErrorKind::InvalidData.into());
        }
        self.progress.files.fetch_add(1, Ordering::Relaxed);
        let size = meta.len();
        if size > 0 && self.seen.insert(identity(path, &meta)?) {
            self.unique += size;
            if deep {
                self.candidates
                    .entry(size)
                    .or_default()
                    .push(path.to_owned());
            }
        }
        Ok(size)
    }

    fn duplicates(&mut self) -> Vec<(u64, Vec<PathBuf>)> {
        let mut groups = Vec::new();
        let mut buffer = vec![0; 256 * 1024];
        for (&size, paths) in &self.candidates {
            if paths.len() < 2 {
                continue;
            }
            let mut hashes = HashMap::new();
            for path in paths {
                if self.progress.stopped() {
                    return Vec::new();
                }
                if let Ok(hash) = self.progress.digest(path, size, &mut buffer) {
                    hashes
                        .entry(hash)
                        .or_insert_with(Vec::new)
                        .push(path.clone());
                } else {
                    self.skipped += 1;
                }
            }
            for copies in hashes.into_values().filter(|v| v.len() > 1) {
                groups.push((size * (copies.len() - 1) as u64, copies));
            }
        }
        groups.sort_unstable_by_key(|item| std::cmp::Reverse(item.0));
        groups
    }
}

fn roots(root: &Path, local: &Path) -> mk8_manifest::Result<Vec<PathBuf>> {
    let mut roots = vec![local.to_owned()];
    #[cfg(windows)]
    if crate::managed::payload(root) {
        if let Some(base) = root.parent() {
            for entry in fs::read_dir(base).map_err(|e| e.to_string())? {
                let folder = entry.map_err(|e| e.to_string())?.path();
                if crate::managed::no_link(&folder).is_ok() && crate::managed::payload(&folder) {
                    roots.push(folder);
                }
            }
        }
    }
    #[cfg(not(windows))]
    let _ = root;
    roots.sort();
    Ok(roots)
}

pub fn checked_folder(root: &Path, local: &Path, path: &Path) -> mk8_manifest::Result<PathBuf> {
    for base in roots(root, local)? {
        if let Ok(relative) = path.strip_prefix(&base) {
            let mut folder = base;
            crate::managed::no_link(&folder)?;
            for part in relative.components() {
                let std::path::Component::Normal(name) = part else {
                    return Err("Pasta desconhecida.".into());
                };
                folder.push(name);
                crate::managed::no_link(&folder)?;
            }
            if folder.is_dir() {
                return Ok(folder);
            }
        }
    }
    Err("Pasta desconhecida.".into())
}

pub fn scan(
    root: &Path,
    local: &Path,
    deep: bool,
    progress: Arc<Progress>,
) -> mk8_manifest::Result<Value> {
    let roots = roots(root, local)?;
    let versions: Vec<_> = roots.iter().filter(|p| p.as_path() != local).collect();
    let mut inventory = Inventory {
        progress: progress.clone(),
        ..Default::default()
    };
    let mut logical = 0;
    let mut previous: Option<PathBuf> = None;
    for path in roots.iter().cloned() {
        if previous.as_ref().is_some_and(|p| path.starts_with(p)) {
            continue;
        }
        if progress.stopped() {
            break;
        }
        logical += inventory.visit(&path, deep, 0).map_err(|e| e.to_string())?;
        previous = Some(path);
    }
    if progress.stopped() {
        return Ok(json!({"cancelled":true}));
    }
    let groups = inventory.duplicates();
    if progress.stopped() {
        return Ok(json!({"cancelled":true}));
    }
    inventory
        .folders
        .sort_unstable_by_key(|item| std::cmp::Reverse(item.0));
    let folders: Vec<_> = inventory
        .folders
        .iter()
        .map(|(size, path)| {
            (
                size,
                path.to_string_lossy(),
                path.parent().map(|p| p.to_string_lossy()),
            )
        })
        .collect();
    let copies: Vec<_> = groups
        .iter()
        .take(50)
        .map(|(bytes, paths)| {
            (
                bytes,
                paths.len(),
                paths
                    .iter()
                    .take(10)
                    .map(|p| p.to_string_lossy())
                    .collect::<Vec<_>>(),
            )
        })
        .collect();
    Ok(
        json!({"logical":logical,"unique":inventory.unique,"skipped":inventory.skipped,
        "local":local.to_string_lossy(),"active":root.to_string_lossy(),"version":env!("MK8_LAUNCHER_VERSION"),
        "versions":versions,"free":crate::installer::free_gib(local),"folders":folders,"copies":copies,"groups":groups.len(),"duplicateBytes":groups.iter().map(|g|g.0).sum::<u64>()}),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    #[cfg(windows)]
    #[test]
    fn managed_versions_share_one_inventory() {
        let base = std::env::temp_dir().join(format!("mk8-versions-{}", std::process::id()));
        fs::create_dir(&base).unwrap();
        let data = base.join("data");
        fs::create_dir(&data).unwrap();
        let active = base.join("0123456789abcdef");
        let older = base.join("abcdef0123456789");
        for path in [&active, &older] {
            fs::create_dir_all(path.join("upstream/manifests")).unwrap();
            fs::create_dir(path.join("scripts")).unwrap();
            fs::write(path.join("upstream/manifests/smm2recomp.json"), b"{}").unwrap();
            fs::write(path.join("scripts/setup-native.py"), b"").unwrap();
        }
        fs::write(data.join("file"), b"abc").unwrap();
        fs::hard_link(data.join("file"), older.join("alias")).unwrap();
        let unrelated = base.join("0000000000000000");
        fs::create_dir(&unrelated).unwrap();
        fs::write(unrelated.join("file"), b"ignored").unwrap();
        let progress = Arc::new(Progress::default());
        let report = scan(&active, &data, true, progress.clone()).unwrap();
        assert_eq!(report["active"], json!(active));
        assert_eq!(report["versions"], json!([active, older]));
        assert_eq!(report["logical"], 10);
        assert_eq!(report["unique"], 7);
        assert_eq!(report["duplicateBytes"], 2);
        assert_eq!(progress.status()["files"], 6);
        assert_eq!(progress.status()["compared"], 2);
        assert!(checked_folder(&active, &data, &older).is_ok());
        assert!(checked_folder(&active, &data, &unrelated).is_err());
        fs::remove_dir_all(&base).unwrap();
    }

    #[test]
    fn distinguishes_links_copies_and_equal_sizes() {
        let dir = std::env::temp_dir().join(format!("mk8-storage-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let sub = dir.join("nested");
        fs::create_dir(&sub).unwrap();
        fs::write(dir.join("a"), b"abc").unwrap();
        fs::hard_link(dir.join("a"), sub.join("link")).unwrap();
        fs::write(sub.join("copy"), b"abc").unwrap();
        fs::write(sub.join("different"), b"xyz").unwrap();
        #[cfg(unix)]
        std::os::unix::fs::symlink(&dir, sub.join("loop")).unwrap();
        let quick = scan(&dir, &dir, false, Default::default()).unwrap();
        let deep = scan(&dir, &dir, true, Default::default()).unwrap();
        let progress = Arc::new(Progress::default());
        progress.cancel();
        assert_eq!(scan(&dir, &dir, true, progress).unwrap()["cancelled"], true);
        assert!(checked_folder(&dir, &dir, &sub).is_ok());
        assert!(checked_folder(&dir, &dir, &dir.join("..")).is_err());
        assert!(checked_folder(&dir, &dir, dir.parent().unwrap()).is_err());
        fs::remove_dir_all(&dir).unwrap();
        assert_eq!(quick["logical"], 12);
        assert_eq!(quick["unique"], 9);
        assert_eq!(quick["groups"], 0);
        assert_eq!(deep["folders"][1][0], 9);
        assert_eq!(deep["groups"], 1);
        assert_eq!(deep["duplicateBytes"], 3);
        assert_eq!(deep["copies"][0][1], 2);
    }
}
