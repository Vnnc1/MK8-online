// Included in the verified nifm.c build copy. Hold only the request made on MK8's
// Connecting page. The same service is queried speculatively by solo Time Trials.
#include "../net/netcfg.h"
#include "../platform.h"
#include <stdatomic.h>
#include <stdio.h>
#ifdef _WIN32
#include <wchar.h>
#endif

extern void online_offline_notice(void);
extern void mk8_online_message(int status);

static _Atomic bool connecting, waiting;
static NifmRequest held;  // protected by g_klock, no guest pointers retained
static uint64_t started, next_poll, next_hint;
static bool joined;

static void withdraw(void) {
#ifdef _WIN32
    const wchar_t *path = _wgetenv(L"MK8_ONLINE_REQUEST");
    if (path) _wremove(path);
#else
    const char *path = getenv("MK8_ONLINE_REQUEST");
    if (path) remove(path);
#endif
}

static bool request_entry(void) {
#ifdef _WIN32
    const wchar_t *path = _wgetenv(L"MK8_ONLINE_REQUEST");
    FILE *file = path ? _wfopen(path, L"wbx") : NULL;
#else
    const char *path = getenv("MK8_ONLINE_REQUEST");
    FILE *file = path ? fopen(path, "wbx") : NULL;
#endif
    if (!file) return false;
    bool ok = fprintf(file, "%llu\n", (unsigned long long)started) > 0;
    return fclose(file) == 0 && ok;
}

static bool entry_line(bool prompt, char *line, int length) {
#ifdef _WIN32
    const wchar_t *path = _wgetenv(prompt ? L"MK8_ONLINE_PROMPT" : L"MK8_ONLINE_REPLY");
    FILE *file = path ? _wfopen(path, L"rb") : NULL;
#else
    const char *path = getenv(prompt ? "MK8_ONLINE_PROMPT" : "MK8_ONLINE_REPLY");
    FILE *file = path ? fopen(path, "rb") : NULL;
#endif
    if (!file) return false;
    bool ok = fgets(line, length, file) && strchr(line, '\n') && fgetc(file) == EOF && !ferror(file);
    fclose(file);
    return ok;
}

// Only a complete answer to this entry can enable sockets. No paths or tickets on this channel.
static int entry_answer(void) {
    char line[384], server[64], name[256], nat[16], ca, extra;
    unsigned long long id;
    if (!entry_line(false, line, sizeof line) || sscanf(line, "%llu", &id) != 1 || id != started) return 0;
    const char *action = strchr(line, ' ');
    if (action && !strcmp(action, " cancel\n")) return -2;
    if (action && !strcmp(action, " mii\n")) return -3;
    if (sscanf(line, "%*llu %63s %255s %15s %c %c", server, name, nat, &ca, &extra) != 4 ||
        (ca != '0' && ca != '1')) return -1;
    if (!strcmp(name, "-")) name[0] = 0;
    if (!strcmp(nat, "-")) nat[0] = 0;
    return mk8_online_connect(server, name, nat, ca == '1') ? 1 : -1;
}

static void hold_entry(NifmRequest *r) {
    if (!connecting) return;
    if (!getenv("MK8_ONLINE_REQUEST") || !r->e0 || !r->e1) {
        online_offline_notice();
        return;
    }
    pthread_mutex_lock(&g_klock);
    if (connecting && !waiting) {
        held = *r;
        waiting = true;
    }
    pthread_mutex_unlock(&g_klock);
}

static bool entry_waiting(NifmRequest *r, bool cancel) {
    if (!waiting) return false;
    pthread_mutex_lock(&g_klock);
    bool same = waiting && held.e0 == r->e0;
    if (same && cancel) waiting = false;
    pthread_mutex_unlock(&g_klock);
    return same;
}

static void finish_entry(bool accepted) {
    pthread_mutex_lock(&g_klock);
    if (waiting && handle_get(held.ev0) == held.e0 && handle_get(held.ev1) == held.e1) {
        joined = accepted;
        kernel_signal(held.e0);
        kernel_signal(held.e1);
    }
    waiting = false;
    pthread_mutex_unlock(&g_klock);
    if (!joined) {
        mk8_online_disconnect();
        withdraw();
        started = 0;
    }
}

// Called by the UI thread, including once when the guest resets. File access is
// outside the kernel lock and limited to a pending join.
void mk8_online_tick(bool entry, bool home, bool cancel) {
    connecting = entry;
    if (joined) {
        if (home) {
            mk8_online_disconnect();
            withdraw();
            joined = false;
            started = 0;
            LOG("[mk8:online] returned offline\n");
        }
        return;
    }
    if (!waiting && !started) return;
    uint64_t now = plat_now_ns();
    if (!entry || cancel || !waiting || (started && now - started > 600000000000ull)) {
        finish_entry(false);
        return;
    }
    if (!started) {
        started = now;
        next_hint = now + 1200000000ull;
        next_poll = now;
        if (!request_entry()) {
            mk8_online_message(-1);
            finish_entry(false);
            return;
        }
        LOG("[mk8:online] requested a connection\n");
    }
    if (now < next_poll) return;
    next_poll = now + 100000000ull;
    int result = entry_answer();
    if (result) {
        finish_entry(result > 0);
        if (joined) LOG("[mk8:online] connected to %s\n", mk8_online_rustendo() ? "Rustendo" : "Infinity");
        else if (result == -1 || result == -3) mk8_online_message(result);
    } else if (now >= next_hint) {
        char line[32], expected[32];
        snprintf(expected, sizeof expected, "%llu\n", (unsigned long long)started);
        bool prompt = entry_line(true, line, sizeof line) && !strcmp(line, expected);
        // The game already displays Connecting. Only explain how to cancel a long wait.
        if (!prompt && now - started < 10000000000ull) return;
        mk8_online_message(prompt ? 0 : 1);
        next_hint = now + 5000000000ull;
    }
}
