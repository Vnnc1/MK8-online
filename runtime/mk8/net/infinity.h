// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 anarqz (InfinityMP) and contributors. Part of MK8-online, GPL-3.0-or-later (see LICENSE).
// Backend "infinity": the game's own NEX client against an Infinity server. Included by net/netcfg.c; the launcher
// owns the account and seat. A local game can also connect from the native menu.
//   RECOMP_INFINITY_SERVER  ip:port of the game server (TCP). UDP port..port+3 of the same address is its NAT check.
//   RECOMP_INFINITY_NAME    the name or address players know it by: a DNS name must be in its certificate. Empty (the
//                           certificate is not checked) only with a local address.
//   RECOMP_NET_TLS_CA       the certificates to trust, which its seat server gave; unset: the public roots
//   RECOMP_NET_ID_TOKEN_FILE  the player's seat ticket, read again at every sign-in: the game passes it on whole
// The game asks two NAT check servers on fixed ports (10025 and 10125). An Infinity server has one address, and those
// ports may belong to another game there, so the second server gets an address that exists only inside the game.
#define MK8_NAT_SECOND 0xC6336402u  // 198.51.100.2 (TEST-NET-2: never a real host)
#define MK8_NAT_PORT 10025
#define MK8_NAT_OTHER_PORT 10125

// Legacy launches and in-game joins use the same validation and routing. Only the endpoint
// changes at runtime. The supervisor fixed all file paths before starting the guest.
typedef struct {
    uint32_t ip, nat;
    uint16_t port;
    NetTrust trust;
    char name[256];
} InfinityEndpoint;
static InfinityEndpoint inf;
static pthread_mutex_t inf_lock = PTHREAD_MUTEX_INITIALIZER;
static unsigned inf_revision;
static bool inf_live;

static bool mk8_infinity_live(void) { return __atomic_load_n(&inf_live, __ATOMIC_ACQUIRE); }

// One complete snapshot per network thread. In particular a TLS name stays valid across a disconnect.
static const InfinityEndpoint *mk8_endpoint(void) {
    static _Thread_local unsigned revision;
    static _Thread_local InfinityEndpoint current;
    if (revision != __atomic_load_n(&inf_revision, __ATOMIC_ACQUIRE)) {
        pthread_mutex_lock(&inf_lock);
        current = inf;
        revision = __atomic_load_n(&inf_revision, __ATOMIC_RELAXED);
        pthread_mutex_unlock(&inf_lock);
    }
    return &current;
}

static bool mk8_set_endpoint(const char *server, const char *name, const char *nat, bool use_ca) {
    char v[64];
    InfinityEndpoint next = {0};
    if (!server || strlen(server) >= sizeof v || (name && strlen(name) >= sizeof next.name)) return false;
    strcpy(v, server);
    char *port = strchr(v, ':');
    if (!port) return false;
    *port++ = 0;
    char *end;
    long number = strtol(port, &end, 10);
    if (*end || number < 1 || number > 65532 || !parse_ip(v, &next.ip) || !next.ip) return false;
    next.port = (uint16_t)number;
    if (name) strcpy(next.name, name);
    // Rustendo uses a separate NAT server on its real ports and a CA for the game's own SNI.
    const char *ca = getenv("RECOMP_NET_TLS_CA");
    if (use_ca && (!ca || !*ca)) return false;
    if (nat && *nat && (!use_ca || !parse_ip(nat, &next.nat) || !next.nat || next.name[0])) return false;
    // A Rustendo endpoint has a NAT server. Infinity cannot confirm a CTGP partition yet.
    const char *pack = getenv("MK8_CTGP_FRIENDS");
    if (pack && *pack && !next.nat) return false;
    if (!next.name[0] && !next.nat && !net_ip_is_local(next.ip)) return false;
    next.trust = !next.name[0] && !next.nat ? NET_TRUST_ANY : use_ca ? NET_TRUST_LOCAL_CA : NET_TRUST_ROOTS;
    pthread_mutex_lock(&inf_lock);
    inf = next;
    __atomic_add_fetch(&inf_revision, 1, __ATOMIC_RELEASE);
    pthread_mutex_unlock(&inf_lock);
    return true;
}

static bool mk8_infinity_load(void) {
    const char *ca = getenv("RECOMP_NET_TLS_CA");
    return mk8_set_endpoint(getenv("RECOMP_INFINITY_SERVER"), getenv("RECOMP_INFINITY_NAME"),
                            getenv("RECOMP_RUSTENDO_NAT"), ca && *ca);
}

bool mk8_online_connect(const char *server, const char *name, const char *nat, bool ca) {
    if (!getenv("MK8_ONLINE_REQUEST") || net_backend() != NET_BACKEND_OURS ||
        !mk8_set_endpoint(server, name, nat, ca)) return false;
    __atomic_store_n(&inf_live, true, __ATOMIC_RELEASE);
    return true;
}

void mk8_online_disconnect(void) { __atomic_store_n(&inf_live, false, __ATOMIC_RELEASE); }

bool mk8_online_rustendo(void) { return net_backend() == NET_BACKEND_INFINITY && mk8_endpoint()->nat; }
bool mk8_online_infinity(void) { return net_backend() == NET_BACKEND_INFINITY && !mk8_endpoint()->nat; }

const char *mk8_infinity_name(void) {
    if (net_backend() != NET_BACKEND_INFINITY) return NULL;
    const char *name = mk8_endpoint()->name;
    return *name ? name : NULL;
}

void mk8_infinity_out(bool udp, uint32_t *ip, uint16_t *port) {
    if (net_backend() != NET_BACKEND_INFINITY) return;
    const InfinityEndpoint *endpoint = mk8_endpoint();
    if (!udp) {
        if (*ip == endpoint->ip && *port == 443) *port = endpoint->port;
        return;
    }
    if (endpoint->nat) return;
    bool second = *ip == MK8_NAT_SECOND;
    if (!second && *ip != endpoint->ip) return;
    if (*port == MK8_NAT_PORT) *port = (uint16_t)(endpoint->port + (second ? 2 : 0));
    else if (*port == MK8_NAT_OTHER_PORT) *port = (uint16_t)(endpoint->port + (second ? 3 : 1));
    *ip = endpoint->ip;
}

void mk8_infinity_in(uint32_t *ip, uint16_t *port, uint8_t *data, size_t size) {
    if (net_backend() != NET_BACKEND_INFINITY) return;
    const InfinityEndpoint *endpoint = mk8_endpoint();
    if (endpoint->nat || *ip != endpoint->ip || *port < endpoint->port || *port > endpoint->port + 3) return;
    int n = *port - endpoint->port;
    *port = n & 1 ? MK8_NAT_OTHER_PORT : MK8_NAT_PORT;
    if (!(n & 2)) return;
    *ip = MK8_NAT_SECOND;
    if (data && size >= 16)  // (the answer's last word: the address the question was sent to)
        data[12] = 198, data[13] = 51, data[14] = 100, data[15] = 2;
}
