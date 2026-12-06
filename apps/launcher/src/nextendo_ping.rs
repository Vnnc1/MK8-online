//! (#283) Latency to Nextendo, shown on the Online page: the TCP connect time to the game server the
//! runtime uses (net/netcfg.c, NEXTENDO_SERVER) and to the account service. Measured off the request
//! thread, at most every few seconds, and only while the page asks for it.
use serde_json::{json, Value};
use std::{
    net::{SocketAddr, TcpStream, ToSocketAddrs},
    sync::{Arc, Mutex},
    time::{Duration, Instant},
};

const GAME_SERVER: &str = "51.178.29.194:443";
const ACCOUNT_SERVICE: &str = "nextendo.network:443";
const TIMEOUT: Duration = Duration::from_millis(1500);
const REFRESH: Duration = Duration::from_secs(10);

#[derive(Default)]
struct State {
    game_ms: Option<u32>,
    account_ms: Option<u32>,
    measured: Option<Instant>,
    running: bool,
}

pub struct Ping {
    state: Arc<Mutex<State>>,
    targets: [&'static str; 2],
}

impl Default for Ping {
    fn default() -> Self {
        Self {
            state: Arc::default(),
            targets: [GAME_SERVER, ACCOUNT_SERVICE],
        }
    }
}

/// Best of three TCP connects, in milliseconds; None when every attempt failed or timed out.
pub(crate) fn connect_ms(address: &str) -> Option<u32> {
    let target: SocketAddr = address.to_socket_addrs().ok()?.find(SocketAddr::is_ipv4)?;
    (0..3)
        .filter_map(|_| {
            let started = Instant::now();
            TcpStream::connect_timeout(&target, TIMEOUT).ok()?;
            Some(started.elapsed().as_millis().max(1) as u32)
        })
        .min()
}

impl Ping {
    /// The last measurement; starts a new one in the background when it is missing or stale.
    pub fn status(&self) -> Value {
        let mut state = self.state.lock().unwrap();
        if !state.running && state.measured.is_none_or(|at| at.elapsed() >= REFRESH) {
            state.running = true;
            let shared = Arc::clone(&self.state);
            let [game, account] = self.targets;
            let spawned = std::thread::Builder::new()
                .name("nextendo-ping".into())
                .spawn(move || {
                    let game_ms = connect_ms(game);
                    let account_ms = connect_ms(account);
                    let mut state = shared.lock().unwrap();
                    *state = State {
                        game_ms,
                        account_ms,
                        measured: Some(Instant::now()),
                        running: false,
                    };
                });
            if spawned.is_err() {
                state.running = false;
            }
        }
        json!({
            "game_ms": state.game_ms,
            "account_ms": state.account_ms,
            "measured": state.measured.is_some(),
            "running": state.running,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn connect_time_is_measured_and_failures_are_none() {
        let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let open = listener.local_addr().unwrap().to_string();
        let ms = connect_ms(&open).expect("local listener accepts");
        assert!((1..1500).contains(&ms));
        drop(listener);
        assert_eq!(connect_ms(&open), None); // (refused right away on loopback)
        assert_eq!(connect_ms("not a host"), None);
    }

    #[test]
    fn status_measures_in_the_background_once() {
        let listener = std::net::TcpListener::bind("127.0.0.1:0").unwrap();
        let address: &'static str =
            Box::leak(listener.local_addr().unwrap().to_string().into_boxed_str());
        let ping = Ping {
            state: Arc::default(),
            targets: [address, "not a host"],
        };
        let first = ping.status();
        assert_eq!(first["measured"], false);
        assert_eq!(first["running"], true);
        let deadline = Instant::now() + Duration::from_secs(10);
        let done = loop {
            let status = ping.status();
            if status["measured"] == true || Instant::now() > deadline {
                break status;
            }
            std::thread::sleep(Duration::from_millis(20));
        };
        assert!(done["game_ms"].as_u64().is_some());
        assert!(done["account_ms"].is_null());
        assert_eq!(done["running"], false); // (fresh: no new measurement yet)
    }
}
