//! Read-only inventory. Folder totals count paths, global totals count file identities.
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::{HashMap, HashSet},
    fs, io,
    path::{Path, PathBuf},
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
struct Inventory {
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
            let mut size = 0;
            for entry in fs::read_dir(path)? {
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
        for (&size, paths) in &self.candidates {
            if paths.len() < 2 {
                continue;
            }
            let mut hashes = HashMap::new();
            for path in paths {
                let mut hash = Sha256::new();
                let result =
                    fs::File::open(path).and_then(|mut file| io::copy(&mut file, &mut hash));
                if matches!(result,Ok(n) if n == size) {
                    hashes
                        .entry(hash.finalize())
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

pub fn scan(root: &Path, local: &Path, deep: bool) -> mk8_manifest::Result<Value> {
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
    let mut inventory = Inventory::default();
    let mut logical = 0;
    let mut previous: Option<PathBuf> = None;
    for path in roots {
        if previous.as_ref().is_some_and(|p| path.starts_with(p)) {
            continue;
        }
        logical += inventory.visit(&path, deep, 0).map_err(|e| e.to_string())?;
        previous = Some(path);
    }
    let groups = inventory.duplicates();
    inventory
        .folders
        .sort_unstable_by_key(|item| std::cmp::Reverse(item.0));
    let folders: Vec<_> = inventory
        .folders
        .iter()
        .take(50)
        .map(|(size, path)| (size, path.to_string_lossy()))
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
        "folders":folders,"copies":copies,"groups":groups.len(),"duplicateBytes":groups.iter().map(|g|g.0).sum::<u64>()}),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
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
        let quick = scan(&dir, &dir, false).unwrap();
        let deep = scan(&dir, &dir, true).unwrap();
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
