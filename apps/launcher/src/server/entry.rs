//! One launcher-managed local game. Only the native connecting page creates a request.
//! The request lives until the player returns to a local menu or the game ends.
use super::{App, Provider};
use crate::{infinity, rustendo};
use mk8_build_manager::supervisor;
use mk8_manifest::Result;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::{
    fs,
    path::{Path, PathBuf},
    process::Child,
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc,
    },
    thread::{self, JoinHandle},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};

// The private pipe carries the seat and account details. Only the game settings come back.
#[derive(Serialize, Deserialize)]
enum Login {
    Infinity(infinity::Seat),
    Rustendo(rustendo::Session),
}

fn request(directory: &Path) -> Option<u64> {
    match fs::read_to_string(directory.join("request")) {
        Ok(s) => s
            .strip_suffix('\n')
            .and_then(|v| v.parse::<u64>().ok())
            .filter(|&id| id != 0),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Some(0),
        Err(_) => None, // File still being written.
    }
}

/// Hold the account lock and renew the seat even if the launcher window process dies.
pub(crate) fn run() -> Result<i32> {
    let (directory, id, login): (PathBuf, u64, Login) = supervisor::read_request()?;
    if id == 0 || !directory.join("running").is_file() || request(&directory) != Some(id) {
        return Err("Entrada cancelada.".into());
    }
    let connection = match login {
        Login::Infinity(seat) => {
            Connection::Infinity(infinity::Infinity::new(&directory).keep(seat, &directory)?)
        }
        Login::Rustendo(session) => Connection::Rustendo(rustendo::Files::write(
            &session,
            directory.join("infinity-session"),
            "server.pem",
        )?),
    };
    let reply = connection.reply(id)?;
    supervisor::send_reply(format_args!("READY {}", reply.trim_end()))?;
    let stop = directory.join("stop");
    let running = directory.join("running");
    while running.exists()
        && !stop.exists()
        && request(&directory).is_none_or(|current| current == id)
    {
        thread::sleep(Duration::from_millis(100));
    }
    drop(connection);
    let _ = fs::remove_file(stop);
    let _ = fs::remove_dir(&directory);
    Ok(0)
}

/// The game supervisor also calls this on exit if the launcher is gone.
pub(crate) fn finished(directory: &Path) {
    for file in ["running", "request", "reply", "reply.tmp", "prompt", "stop"] {
        let _ = fs::remove_file(directory.join(file));
    }
    let _ = fs::remove_dir(directory);
}

enum Connection {
    Infinity(infinity::Keeper),
    Rustendo(rustendo::Files),
}

impl Connection {
    fn reply(&self, id: u64) -> Result<String> {
        // Reuse the validated launch settings. The runtime already knows the local file paths.
        let env = match self {
            Self::Infinity(keep) => keep.environment(),
            Self::Rustendo(files) => files.environment(),
        };
        let get = |key| {
            env.iter()
                .find(|(k, _)| *k == key)
                .map(|(_, v)| v.as_os_str())
        };
        let server = get("RECOMP_INFINITY_SERVER")
            .and_then(|v| v.to_str())
            .unwrap_or("");
        let name = get("RECOMP_INFINITY_NAME")
            .and_then(|v| v.to_str())
            .filter(|s| !s.is_empty())
            .unwrap_or("-");
        let nat = get("RECOMP_RUSTENDO_NAT")
            .and_then(|v| v.to_str())
            .unwrap_or("-");
        let ca = u8::from(get("RECOMP_NET_TLS_CA").is_some_and(|p| !p.is_empty()));
        if server.parse::<std::net::SocketAddrV4>().is_err()
            || (nat != "-" && nat.parse::<std::net::Ipv4Addr>().is_err())
            || name.len() > 255
            || !name
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b".-".contains(&b))
        {
            return Err("Endereço do servidor inválido.".into());
        }
        Ok(format!("{id} {server} {name} {nat} {ca}\n"))
    }
}

#[derive(PartialEq, Eq)]
enum Stage {
    Idle,
    Checking,
    Choose,
    Joining(Provider),
    Active,
    Canceled,
}

pub(super) struct Entry {
    pub(super) directory: PathBuf,
    ctgp: bool,
    id: u64,
    stage: Stage,
    prompted: bool,
    provider: Option<Provider>,
    active: Option<Child>,
    close_started: Option<Instant>,
    closing: Option<JoinHandle<()>>,
}

impl Entry {
    pub(super) fn new(local: &Path, ctgp: bool) -> Result<Self> {
        let root = local.join("online-session");
        let stamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map_err(|e| e.to_string())?;
        let directory = root.join(format!("{}-{}", std::process::id(), stamp.as_nanos()));
        fs::create_dir_all(&root)
            .and_then(|()| crate::game_session::create_session_dir(&directory))
            .map_err(|e| e.to_string())?;
        // Keep the directory alive between requests, even when all IPC files are gone.
        fs::File::create_new(directory.join("running")).map_err(|e| {
            let _ = fs::remove_dir(&directory);
            e.to_string()
        })?;
        Ok(Self {
            directory,
            ctgp,
            id: 0,
            stage: Stage::Idle,
            prompted: false,
            provider: None,
            active: None,
            close_started: None,
            closing: None,
        })
    }

    fn send(&self, message: &str) -> Result<()> {
        if request(&self.directory) != Some(self.id) {
            return Err("Entrada cancelada.".into());
        }
        let tmp = self.directory.join("reply.tmp");
        fs::write(&tmp, message)
            .and_then(|()| fs::rename(tmp, self.directory.join("reply")))
            .map_err(|e| e.to_string())
    }

    pub(super) fn status(&self) -> Value {
        let stage = match self.stage {
            Stage::Checking => "checking",
            Stage::Choose => "choose",
            Stage::Joining(_) => "joining",
            _ => return Value::Null,
        };
        json!({"id": self.id.to_string(), "stage": stage, "provider": self.provider, "ctgp": self.ctgp})
    }

    fn matches(&self, id: Option<&str>) -> bool {
        self.id != 0
            && request(&self.directory) == Some(self.id)
            && id.and_then(|s| s.parse().ok()) == Some(self.id)
    }

    fn choose(&mut self, app: &App) {
        self.stage = Stage::Choose;
        // The optional hint must never compete with the final reply on Windows.
        let _ = fs::write(self.directory.join("prompt"), format!("{}\n", self.id));
        if let Some(window) = app.window.as_ref().and_then(|parent| parent.get()) {
            self.prompted = true;
            let _ = window.show();
            let _ = window.unminimize();
            let _ = window.set_focus();
        }
    }

    fn return_to_game(&mut self, app: &App) {
        if std::mem::take(&mut self.prompted) && app.game.is_some() {
            if let Some(window) = app.window.as_ref().and_then(|parent| parent.get()) {
                if window.is_focused().unwrap_or(false) {
                    let _ = window.minimize();
                }
            }
        }
    }

    fn release(&mut self) {
        if let Some(mut connection) = self.active.take() {
            if request(&self.directory) == Some(self.id) {
                // A failed reply may leave the original request in place.
                let _ = fs::write(self.directory.join("stop"), b"");
            }
            // Giving back a seat can involve several HTTP requests. Never wait on the UI thread.
            self.closing = Some(thread::spawn(move || {
                let _ = connection.wait();
            }));
        }
    }

    fn releasing(&self) -> bool {
        self.closing.as_ref().is_some_and(|h| !h.is_finished())
    }

    fn clear(&mut self, app: &mut App) {
        self.return_to_game(app);
        if self.stage == Stage::Joining(Provider::Infinity) {
            app.infinity.leave();
        } else if self.stage == Stage::Joining(Provider::Rustendo) {
            app.rustendo.leave();
        }
        self.release();
        app.infinity_server = None;
        app.rustendo_active = false;
        self.stage = Stage::Idle;
        self.provider = None;
        self.id = 0;
    }

    fn poll(&mut self, app: &mut App) {
        let Some(id) = request(&self.directory) else {
            return;
        };
        if self.id != id {
            self.clear(app);
            self.id = id;
            if id != 0 {
                self.stage = Stage::Checking;
                let infinity = app.infinity.status(false)["name"].is_string();
                let rustendo = app.rustendo.status()["signed_in"] == true;
                self.provider = app.provider.or(match (infinity, rustendo) {
                    (true, false) => Some(Provider::Infinity),
                    (false, true) => Some(Provider::Rustendo),
                    _ => None,
                });
                if mk8_installer::mii_native::launch_directory(&app.local, true).is_err() {
                    let _ = self.send(&format!("{id} mii\n"));
                    self.stage = Stage::Canceled;
                } else if self.ctgp && self.provider != Some(Provider::Rustendo) {
                    // Until Infinity separates packs, ask before switching services for this game.
                    self.provider = Some(Provider::Rustendo);
                    self.choose(app);
                } else if !matches!(self.provider, Some(Provider::Infinity) if infinity)
                    && !matches!(self.provider, Some(Provider::Rustendo) if rustendo)
                {
                    self.choose(app);
                }
            }
        }
        if self.releasing() {
            return;
        }
        self.closing = None;
        if self.stage == Stage::Checking {
            let Some(provider) = self.provider else {
                return;
            };
            let result = match provider {
                Provider::Infinity => match app.infinity.preferred_server() {
                    None => return,
                    Some(None) => return self.choose(app),
                    Some(Some(server)) => app.infinity.play(&server),
                },
                Provider::Rustendo => app.rustendo.play(),
            };
            if result.is_ok() {
                self.stage = Stage::Joining(provider);
            } else {
                self.choose(app);
            }
        }
        let Stage::Joining(provider) = self.stage else {
            return;
        };
        let login = match provider {
            Provider::Infinity => app.infinity.seated().map(Login::Infinity),
            Provider::Rustendo => app.rustendo.take_ready().map(Login::Rustendo),
        };
        let Some(login) = login else {
            if !app.joining_server() {
                self.choose(app);
            }
            return;
        };
        let server = match &login {
            Login::Infinity(seat) => Some(seat.server.clone()),
            Login::Rustendo(_) => None,
        };
        let result = supervisor::spawn_with_reply(
            "--online-supervisor",
            &(&self.directory, id, &login),
            |reply| reply.strip_prefix("READY ").map(|line| format!("{line}\n")),
        );
        match result.and_then(|(child, reply)| {
            self.active = Some(child);
            self.send(&reply)
        }) {
            Ok(()) => {
                self.stage = Stage::Active;
                self.return_to_game(app);
                app.infinity_server = server;
                app.rustendo_active = provider == Provider::Rustendo;
                app.vote.played(if app.rustendo_active {
                    "rustendo"
                } else {
                    "infinity"
                });
            }
            Err(error) => {
                if self.active.is_none() {
                    if let Login::Infinity(seat) = login {
                        app.infinity.give_back(seat, error.clone());
                    }
                }
                self.release();
                if request(&self.directory) != Some(id) {
                    return;
                }
                match provider {
                    Provider::Infinity => app.infinity.fail(error),
                    Provider::Rustendo => app.rustendo.fail(error),
                }
                self.choose(app);
            }
        }
    }
}

impl Drop for Entry {
    fn drop(&mut self) {
        finished(&self.directory);
        if let Some(parent) = self.directory.parent() {
            let _ = fs::remove_dir(parent);
        }
    }
}

impl App {
    // The launcher answers new connection requests while the game is running.
    pub(super) fn keep_entry_window(&mut self) {
        let Some(window) = self.window.as_ref().and_then(|parent| parent.get()) else {
            return;
        };
        if self.entry.is_none() {
            return;
        }
        let flag = self.keep_window.get_or_insert_with(|| {
            let active = Arc::new(AtomicBool::new(false));
            let keep = active.clone();
            let main = window.clone();
            window.on_window_event(move |event| {
                if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                    if keep.load(Ordering::Relaxed) {
                        api.prevent_close();
                        let _ = main.minimize();
                    }
                }
            });
            active
        });
        flag.store(true, Ordering::Relaxed);
    }

    pub(super) fn poll_entry(&mut self) {
        if let Some(mut entry) = self.entry.take() {
            entry.poll(self);
            self.entry = Some(entry);
        }
    }

    pub(super) fn close_entry(&mut self) -> bool {
        if let Some(mut entry) = self.entry.take() {
            entry.prompted = false;
            entry.clear(self);
            if (entry.releasing() || self.infinity.releasing())
                && entry
                    .close_started
                    .get_or_insert_with(Instant::now)
                    .elapsed()
                    < Duration::from_secs(20)
            {
                self.entry = Some(entry);
                return false;
            }
        }
        if let Some(flag) = &self.keep_window {
            flag.store(false, Ordering::Relaxed);
        }
        true
    }

    pub(super) fn join_provider(&mut self, provider: Provider, body: &Value) -> Result<()> {
        self.poll_game();
        let id = body["entry"].as_str();
        if let Some(entry) = &self.entry {
            if !entry.matches(id)
                || entry.stage != Stage::Choose
                || self.joining_server()
                || entry.releasing()
            {
                return Err("Escolha um modo online no jogo antes de conectar.".into());
            }
            if entry.ctgp && provider == Provider::Infinity {
                return Err(
                    "Com o CTGP, conecte-se ao Rustendo. Para usar o Infinity, desative o CTGP e reinicie o jogo.".into(),
                );
            }
        } else if id.is_some() {
            return Err("Entrada cancelada.".into());
        } else {
            self.check_infinity()?;
        }
        match provider {
            Provider::Infinity => self
                .infinity
                .play(body["endpoint"].as_str().unwrap_or(""))?,
            Provider::Rustendo => self.rustendo.play()?,
        }
        if let Some(entry) = &mut self.entry {
            let _ = fs::write(entry.directory.join("prompt"), b"");
            entry.provider = Some(provider);
            entry.stage = Stage::Joining(provider);
        }
        Ok(())
    }

    pub(super) fn cancel_entry(&mut self, id: Option<&str>) -> Result<()> {
        let mut entry = self.entry.take().ok_or("Entrada cancelada.")?;
        let result = if entry.matches(id) && !matches!(entry.stage, Stage::Active | Stage::Canceled)
        {
            let id = entry.id;
            entry.clear(self);
            entry.id = id;
            entry.stage = Stage::Canceled;
            entry.send(&format!("{id} cancel\n"))
        } else {
            Err("Entrada cancelada.".into())
        };
        self.entry = Some(entry);
        result
    }
}
