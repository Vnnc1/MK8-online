//! Read-only inventory. Folder totals count paths, global totals count file identities.
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    cmp::Reverse,
    collections::{BinaryHeap, HashMap, HashSet},
    fs, io,
    io::{Read, Seek, SeekFrom},
    path::{Path, PathBuf},
    sync::{
        atomic::{AtomicBool, AtomicU64, Ordering},
        Arc, Mutex,
    },
};

#[cfg(windows)]
fn identity(path: &Path, _: &fs::Metadata, deep: bool) -> io::Result<(Id, Option<i128>)> {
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
    use windows_sys::Win32::Storage::FileSystem::{
        FileBasicInfo, GetFileInformationByHandleEx, FILE_BASIC_INFO,
    };
    let mut basic = FILE_BASIC_INFO::default();
    // SAFETY: basic is the output structure for FileBasicInfo and file is still open.
    let change = if deep
        && unsafe {
            GetFileInformationByHandleEx(
                file.as_raw_handle(),
                FileBasicInfo,
                (&raw mut basic).cast(),
                std::mem::size_of::<FILE_BASIC_INFO>() as u32,
            )
        } != 0
        && basic.ChangeTime != 0
    {
        Some(i128::from(basic.ChangeTime))
    } else {
        None
    };
    Ok((
        (
            info.dwVolumeSerialNumber.into(),
            (u64::from(info.nFileIndexHigh) << 32) | u64::from(info.nFileIndexLow),
        ),
        change,
    ))
}

#[cfg(unix)]
fn identity(_: &Path, meta: &fs::Metadata, _: bool) -> io::Result<(Id, Option<i128>)> {
    use std::os::unix::fs::MetadataExt;
    Ok((
        (meta.dev(), meta.ino()),
        Some(i128::from(meta.ctime()) * 1_000_000_000 + i128::from(meta.ctime_nsec())),
    ))
}

#[derive(Default)]
pub struct Progress {
    cancelled: AtomicBool,
    files: AtomicU64,
    compared: AtomicU64,
    processed: AtomicU64,
    candidate_bytes: AtomicU64,
    folder: Mutex<PathBuf>,
}

impl Progress {
    pub fn cancel(&self) {
        self.cancelled.store(true, Ordering::Relaxed);
    }
    pub fn status(&self) -> Value {
        json!({"files":self.files.load(Ordering::Relaxed),
            "processed":self.processed.load(Ordering::Relaxed),
            "candidateBytes":self.candidate_bytes.load(Ordering::Relaxed),
            "compared":self.compared.load(Ordering::Relaxed),
            "folder":self.folder.lock().unwrap().to_string_lossy()})
    }
    fn stopped(&self) -> bool {
        self.cancelled.load(Ordering::Relaxed)
    }
    fn digest(
        &self,
        path: &Path,
        size: u64,
        buffer: &mut [u8],
        partial: bool,
    ) -> io::Result<[u8; 32]> {
        *self.folder.lock().unwrap() = path.parent().unwrap_or(path).to_owned();
        let mut file = fs::File::open(path)?;
        let mut hash = Sha256::new();
        if partial {
            let block = &mut buffer[..BLOCK];
            file.read_exact(block)?;
            hash.update(&*block);
            file.seek(SeekFrom::End(-(BLOCK as i64)))?;
            file.read_exact(block)?;
            hash.update(block);
            return Ok(hash.finalize().into());
        }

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
            self.processed.fetch_add(n as u64, Ordering::Relaxed);
        }
        if total != size {
            return Err(io::ErrorKind::UnexpectedEof.into());
        }

        Ok(hash.finalize().into())
    }
}

type Id = (u64, u64);
type Hash = [u8; 32];
const BLOCK: usize = 16 * 1024;
const SAMPLE_THRESHOLD: u64 = 256 * 1024;

#[derive(Clone, Copy, Eq, PartialEq, Hash)]
struct Stamp {
    id: Id,
    size: u64,
    modified: std::time::SystemTime,
    change: Option<i128>,
}

#[derive(Default, Clone, Copy)]
struct Digests {
    keep: bool,
    sample: Option<Hash>,
    full: Option<Hash>,
}

#[derive(Default)]
pub struct Cache {
    hashes: HashMap<Stamp, Digests>,
    groups: Vec<(u64, Vec<PathBuf>)>,
    revision: u64,
}

impl Cache {
    fn page(&self, offset: usize) -> Value {
        Value::Array(
            self.groups
                .iter()
                .skip(offset)
                .take(50)
                .map(|(bytes, paths)| {
                    json!([
                        bytes,
                        paths.len(),
                        paths
                            .iter()
                            .take(10)
                            .map(|p| p.to_string_lossy())
                            .collect::<Vec<_>>()
                    ])
                })
                .collect(),
        )
    }

    pub fn more(&self, body: &str) -> mk8_manifest::Result<Value> {
        #[derive(serde::Deserialize)]
        struct Request {
            revision: u64,
            offset: usize,
            group: Option<usize>,
        }
        let request: Request = serde_json::from_str(body).map_err(|e| e.to_string())?;
        if request.revision != self.revision {
            return Err("Resultado desatualizado.".into());
        }
        if let Some(index) = request.group {
            let (_, paths) = self.groups.get(index).ok_or("Grupo inválido.")?;
            return Ok(json!(paths
                .iter()
                .skip(request.offset)
                .take(50)
                .map(|p| p.to_string_lossy())
                .collect::<Vec<_>>()));
        }
        Ok(self.page(request.offset))
    }
}

struct Candidate {
    path: PathBuf,
    stamp: Stamp,
}

impl Candidate {
    fn hash(
        &self,
        progress: &Progress,
        buffer: &mut [u8],
        partial: bool,
        cache: &mut Cache,
    ) -> io::Result<Hash> {
        let entry = cache.hashes.entry(self.stamp).or_default();
        let slot = if partial {
            &mut entry.sample
        } else {
            &mut entry.full
        };
        // Account for the whole candidate once, including cache hits and skipped files.
        let start = progress.processed.load(Ordering::Relaxed);
        let result = match *slot {
            Some(hash) => Ok(hash),
            None => progress.digest(&self.path, self.stamp.size, buffer, partial),
        };
        if !partial {
            progress
                .processed
                .store(start + self.stamp.size, Ordering::Relaxed);
        }
        if slot.is_some() {
            return result;
        }
        let hash = result?;
        let meta = fs::symlink_metadata(&self.path)?;
        let (id, change) = identity(&self.path, &meta, true)?;
        if !meta.is_file()
            || id != self.stamp.id
            || meta.len() != self.stamp.size
            || meta.modified()? != self.stamp.modified
            || change != self.stamp.change
        {
            return Err(io::ErrorKind::InvalidData.into());
        }
        *slot = Some(hash);
        Ok(hash)
    }
}

#[derive(Default)]
struct Inventory {
    progress: Arc<Progress>,
    largest: BinaryHeap<Reverse<(u64, PathBuf)>>,
    seen: HashSet<(u64, u64)>,
    candidates: HashMap<u64, Vec<Candidate>>,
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
            let entries = fs::read_dir(path)?;
            *self.progress.folder.lock().unwrap() = path.to_owned();
            let before = self.progress.files.load(Ordering::Relaxed);
            let mut size = 0;
            for entry in entries {
                if self.progress.stopped() {
                    break;
                }
                match entry.and_then(|e| self.visit(&e.path(), deep, depth + 1)) {
                    Ok(bytes) => size += bytes,
                    Err(_) => self.skipped += 1,
                }
            }
            if self.progress.files.load(Ordering::Relaxed) > before {
                self.folders.push((size, path.to_owned()));
            }
            if depth > 0 {
                self.progress.folder.lock().unwrap().pop();
            }
            return Ok(size);
        }
        if !meta.is_file() {
            return Err(io::ErrorKind::InvalidData.into());
        }
        self.progress.files.fetch_add(1, Ordering::Relaxed);
        let size = meta.len();
        if size > 0 {
            let (id, change) = identity(path, &meta, deep)?;
            if !self.seen.insert(id) {
                return Ok(size);
            }
            self.unique += size;
            const LIMIT: usize = 20;
            if self.largest.len() < LIMIT
                || self
                    .largest
                    .peek()
                    .is_some_and(|Reverse((min, _))| size > *min)
            {
                self.largest.push(Reverse((size, path.to_owned())));
                if self.largest.len() > LIMIT {
                    self.largest.pop();
                }
            }
            if deep {
                self.candidates.entry(size).or_default().push(Candidate {
                    path: path.to_owned(),
                    stamp: Stamp {
                        id,
                        change,
                        size,
                        modified: meta.modified()?,
                    },
                });
            }
        }
        Ok(size)
    }

    fn duplicates(&mut self, cache: &mut Cache) -> Vec<(u64, Vec<PathBuf>)> {
        let mut groups = Vec::new();
        let mut buffer = vec![0; 256 * 1024];
        self.candidates.retain(|_, files| files.len() > 1);
        let total = self
            .candidates
            .iter()
            .map(|(size, files)| size * files.len() as u64)
            .sum();
        self.progress
            .candidate_bytes
            .store(total, Ordering::Relaxed);
        // Mark reusable entries before inserting new stamps, even after cancellation.
        for file in self.candidates.values().flatten() {
            if file.stamp.change.is_some() {
                if let Some(entry) = cache.hashes.get_mut(&file.stamp) {
                    entry.keep = true;
                }
            }
        }
        cache
            .hashes
            .retain(|_, entry| std::mem::take(&mut entry.keep));
        for (size, files) in std::mem::take(&mut self.candidates) {
            let partial = size > SAMPLE_THRESHOLD;
            let mut buckets: HashMap<Hash, Vec<Candidate>> = HashMap::new();
            for file in files {
                if self.progress.stopped() {
                    return Vec::new();
                }
                match file.hash(&self.progress, &mut buffer, partial, cache) {
                    Ok(hash) => buckets.entry(hash).or_default().push(file),
                    Err(_) => {
                        if partial {
                            self.progress.processed.fetch_add(size, Ordering::Relaxed);
                        }
                        self.skipped += 1;
                    }
                }
                self.progress.compared.fetch_add(1, Ordering::Relaxed);
            }
            for bucket in buckets.into_values() {
                if bucket.len() == 1 {
                    if partial {
                        self.progress.processed.fetch_add(size, Ordering::Relaxed);
                    }
                    continue;
                }
                if !partial {
                    groups.push((
                        size * (bucket.len() - 1) as u64,
                        bucket.into_iter().map(|f| f.path).collect(),
                    ));
                    continue;
                }
                let mut hashes: HashMap<Hash, Vec<PathBuf>> = HashMap::new();
                for file in bucket {
                    if self.progress.stopped() {
                        return Vec::new();
                    }
                    match file.hash(&self.progress, &mut buffer, false, cache) {
                        Ok(hash) => hashes.entry(hash).or_default().push(file.path),
                        Err(_) => self.skipped += 1,
                    }
                }
                for copies in hashes.into_values().filter(|v| v.len() > 1) {
                    groups.push((size * (copies.len() - 1) as u64, copies));
                }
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
    cache: &mut Cache,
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
    inventory.seen = HashSet::new();
    let groups = if deep {
        inventory.duplicates(cache)
    } else {
        Vec::new()
    };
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
    let largest: Vec<_> = inventory
        .largest
        .into_sorted_vec()
        .into_iter()
        .map(|Reverse((size, path))| (size, path.to_string_lossy().into_owned()))
        .collect();
    let count = groups.len();
    let extra = groups.iter().map(|g| g.0).sum::<u64>();
    let copies = if deep {
        cache.groups = groups;
        cache.revision += 1;
        cache.page(0)
    } else {
        json!([])
    };
    Ok(
        json!({"largest":largest,"logical":logical,"unique":inventory.unique,"skipped":inventory.skipped,
        "local":local.to_string_lossy(),"active":root.to_string_lossy(),"version":env!("MK8_LAUNCHER_VERSION"),
        "versions":versions,"free":crate::installer::free_gib(local),"folders":folders,"copies":copies,"revision":cache.revision,"groups":count,"duplicateBytes":extra}),
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn duplicate_pages_survive_quick_scan_and_expire_on_rescan() {
        let dir = std::env::temp_dir().join(format!("mk8-pages-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        for i in 0..12 {
            fs::write(dir.join(i.to_string()), b"same").unwrap();
        }
        let mut cache = Cache::default();
        let deep = scan(&dir, &dir, true, Default::default(), &mut cache).unwrap();
        assert_eq!(deep["copies"][0][2].as_array().unwrap().len(), 10);
        let request = json!({"revision":deep["revision"],"group":0,"offset":10}).to_string();
        scan(&dir, &dir, false, Default::default(), &mut cache).unwrap();
        assert_eq!(cache.more(&request).unwrap().as_array().unwrap().len(), 2);
        scan(&dir, &dir, true, Default::default(), &mut cache).unwrap();
        assert!(cache.more(&request).is_err());
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    fn samples_require_full_confirmation_and_edits_invalidate_cache() {
        let dir = std::env::temp_dir().join(format!("mk8-samples-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let mut bytes = vec![1; 512 * 1024];
        fs::write(dir.join("a"), &bytes).unwrap();
        fs::write(dir.join("b"), &bytes).unwrap();
        fs::write(dir.join("c"), vec![2; bytes.len()]).unwrap();
        let mut cache = Cache::default();
        let run = |cache: &mut Cache| scan(&dir, &dir, true, Default::default(), cache).unwrap();
        assert_eq!(run(&mut cache)["groups"], 1);
        assert_eq!(
            cache.hashes.values().filter(|d| d.full.is_some()).count(),
            2
        );
        assert_eq!(run(&mut cache)["groups"], 1);
        std::thread::sleep(std::time::Duration::from_millis(20));
        bytes[BLOCK + 1] = 3;
        fs::write(dir.join("b"), &bytes).unwrap();
        assert_eq!(run(&mut cache)["groups"], 0);
        fs::remove_file(dir.join("a")).unwrap();
        fs::write(dir.join("d"), &bytes).unwrap();
        assert_eq!(run(&mut cache)["groups"], 1);
        assert_eq!(cache.hashes.len(), 3);
        fs::remove_dir_all(dir).unwrap();
    }

    #[test]
    #[ignore = "manual release benchmark, writes 256 MiB"]
    fn benchmark_storage() {
        let dir = std::env::temp_dir().join(format!("mk8-bench-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        for i in 0..32u8 {
            fs::write(dir.join(i.to_string()), vec![i.min(30); 8 << 20]).unwrap();
        }
        for trial in 1..=5 {
            let mut cache = Cache::default();
            let mut run = |label: &str, expected: u64| {
                let start = std::time::Instant::now();
                let report = scan(&dir, &dir, true, Default::default(), &mut cache).unwrap();
                println!("{trial} {label} {:?}", start.elapsed());
                assert_eq!(report["duplicateBytes"], expected);
                assert_eq!(report["skipped"], 0);
            };
            run("first", 8 << 20);
            run("repeat", 8 << 20);
            fs::write(dir.join("31"), vec![31; 8 << 20]).unwrap();
            run("changed", 0);
            fs::write(dir.join("31"), vec![30; 8 << 20]).unwrap();
        }
        fs::remove_dir_all(dir).unwrap();
    }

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
        let report = scan(
            &active,
            &data,
            true,
            progress.clone(),
            &mut Cache::default(),
        )
        .unwrap();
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
    fn skipped_sample_counts_toward_progress() {
        let mut inventory = Inventory::default();
        let size = SAMPLE_THRESHOLD + 1;
        let files = (0..2)
            .map(|n| Candidate {
                path: PathBuf::new(),
                stamp: Stamp {
                    id: (0, n),
                    size,
                    modified: std::time::UNIX_EPOCH,
                    change: None,
                },
            })
            .collect();
        inventory.candidates.insert(size, files);
        assert!(inventory.duplicates(&mut Cache::default()).is_empty());
        assert_eq!(inventory.skipped, 2);
        assert_eq!(inventory.progress.status()["processed"], size * 2);
    }

    #[test]
    fn bounded_largest_and_overall_progress() {
        let dir = std::env::temp_dir().join(format!("mk8-ranking-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        fs::write(dir.join("empty"), []).unwrap();
        let progress = Arc::new(Progress::default());
        let mut cache = Cache::default();
        let empty = scan(&dir, &dir, false, progress.clone(), &mut cache).unwrap();
        assert_eq!(empty["folders"][0][0], 0);
        for n in 1..=25 {
            fs::write(dir.join(n.to_string()), vec![0; n]).unwrap();
        }
        let size = SAMPLE_THRESHOLD as usize + 1;
        for n in [1, 2, 3] {
            fs::write(dir.join(format!("large{n}")), vec![n % 2; size]).unwrap();
        }
        for _ in 0..2 {
            let progress = Arc::new(Progress::default());
            let report = scan(&dir, &dir, true, progress.clone(), &mut cache).unwrap();
            let status = progress.status();
            assert_eq!(status["candidateBytes"], size * 3);
            assert_eq!(status["processed"], size * 3);
            assert_eq!(report["largest"].as_array().unwrap().len(), 20);
            assert_eq!(report["largest"][0][0], size);
            assert_eq!(report["largest"][19][0], 9);
        }
        fs::remove_dir_all(dir).unwrap();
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
        let quick = scan(&dir, &dir, false, Default::default(), &mut Cache::default()).unwrap();
        let deep = scan(&dir, &dir, true, Default::default(), &mut Cache::default()).unwrap();
        let progress = Arc::new(Progress::default());
        progress.cancel();
        assert_eq!(
            scan(&dir, &dir, true, progress, &mut Cache::default()).unwrap()["cancelled"],
            true
        );
        assert!(checked_folder(&dir, &dir, &sub).is_ok());
        assert!(checked_folder(&dir, &dir, &dir.join("..")).is_err());
        assert!(checked_folder(&dir, &dir, dir.parent().unwrap()).is_err());
        fs::remove_dir_all(&dir).unwrap();
        assert_eq!(quick["largest"].as_array().unwrap().len(), 3);
        assert_eq!(quick["logical"], 12);
        assert_eq!(quick["unique"], 9);
        assert_eq!(quick["groups"], 0);
        assert_eq!(deep["folders"][1][0], 9);
        assert_eq!(deep["groups"], 1);
        assert_eq!(deep["duplicateBytes"], 3);
        assert_eq!(deep["copies"][0][1], 2);
    }
}
