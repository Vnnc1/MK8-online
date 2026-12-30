# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 anarqz (InfinityMP) and contributors. Part of MK8-online, GPL-3.0-or-later (see LICENSE).
"""The Infinity online backend, applied to a verified runtime build copy after toolchain/nextendo.py."""
from pathlib import Path
import shutil

from guest_source import verified_bytes

SOURCE = Path(__file__).resolve().parents[1]/'runtime/mk8/net'
ROOM_UNIT = 'main_238.c'
ROOM_SHA256 = '530b97ddc8d07e1976062a55b376fead7e48e4a7afd0962c59b568e8545f805b'
FRIEND_LIST_UNIT = 'main_178.c'
FRIEND_LIST_SHA256 = 'd0515d7ffa8ed9f97308741a24352ad51e093725e8fe6173552c4ad011f7c5a6'
FRIEND_MII_CHECK = '''    c->x[1] = (uint64_t)(c->x[9] + 0x34ull);
    c->x[0] = (uint64_t)(c->sp + 0x8ull);
    c->x[30] = 0x7000839338ull; f_7000b53100(c);
    c->x[0] = (uint64_t)(c->sp + 0x8ull);
    c->x[30] = 0x7000839340ull; f_7000b53110(c);
'''


def patch_guest(src, output, original):
    """Bounded MK8 4.0.1 Friends hooks for the friend list and room requests."""
    if original.parent.name != 'main' or original.name not in (ROOM_UNIT, FRIEND_LIST_UNIT):
        return src
    if original.name == ROOM_UNIT:
        verified_bytes(original, ROOM_SHA256, 'Room requests require the verified MK8 4.0.1 generated unit')
        declaration = '_Bool mk8_ctgp_room_password(unsigned long long, _Bool);\n'
        text = src.read_text(encoding='utf-8')
        # x0 = NEX writer, x1 = request. Signal the same write failure the game checks after each call.
        for call, create in (('f_7000b0a6bc(c);', 1), ('f_7000b0ab10(c);', 0)):
            if text.count(call) != 1:
                raise ValueError('The matchmake request writer changed')
            text = text.replace(call, f'if (mk8_ctgp_room_password(c->x[1], {create})) {call} else ST8(c->x[0] + 8, 1);')
    else:
        verified_bytes(original, FRIEND_LIST_SHA256, 'The friend list requires the verified MK8 4.0.1 generated unit')
        declaration = '_Bool mk8_infinity_friend_mii(unsigned long long);\n'
        text = src.read_text(encoding='utf-8')
        if text.count(FRIEND_MII_CHECK) != 1:
            raise ValueError('The friend list Mii check changed')
        text = text.replace(FRIEND_MII_CHECK, '    const uint64_t friend_mii = c->x[9] + 0x34ull;\n' + FRIEND_MII_CHECK +
                            '    if (!(c->x[0] & 1) && mk8_infinity_friend_mii(friend_mii)) c->x[0] = 1;\n')
    target = output/'infinity'/src.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(declaration + text, encoding='utf-8', newline='\r\n')
    return target


def prepare(runtime):
    def edit(relative, old, new):
        path = runtime/relative
        text = path.read_text(encoding='utf-8')
        if text.count(old) != 1:
            raise ValueError(f'Infinity boundary changed: {relative}: {old[:80]}')
        path.write_text(text.replace(old, new), encoding='utf-8')

    shutil.copyfile(SOURCE/'infinity.h', runtime/'net/mk8_infinity.h')
    shutil.copyfile(SOURCE/'infinity_friends.h', runtime/'services/mk8_infinity_friends.h')
    config = 'net/netcfg.c'
    edit('net/netcfg.h', '    NET_BACKEND_COUNT\n', '    NET_BACKEND_INFINITY,\n    NET_BACKEND_COUNT\n')
    edit('net/netcfg.h', 'uint16_t net_dest_port(uint32_t ip, uint16_t port);',
         'uint16_t net_dest_port(uint32_t ip, uint16_t port);\n'
         '// Backend infinity (net/mk8_infinity.h): where a packet to ip:port really goes, and who one from ip:port is to\n'
         '// the game; the name the server\'s certificate must have (NULL: not checked by name)\n'
         'void mk8_infinity_out(bool udp, uint32_t *ip, uint16_t *port);\n'
         'void mk8_infinity_in(uint32_t *ip, uint16_t *port, uint8_t *data, size_t size);\n'
         'const char *mk8_infinity_name(void);\n'
         'bool mk8_online_connect(const char *server, const char *name, const char *nat, bool ca);\n'
         'void mk8_online_disconnect(void);\n'
         'bool mk8_online_infinity(void);\n'
         'bool mk8_online_rustendo(void);')
    edit(config, '{"ours", "local-nex", "nextendo", "ocw"}', '{"ours", "local-nex", "nextendo", "ocw", "infinity"}')
    edit(config, 'static void load(void) {\n', '#include "mk8_infinity.h"\n\nstatic void load(void) {\n    mk8_online_disconnect();\n')
    edit(config, '    if (backend_eff == NET_BACKEND_OURS) return;  // (no name resolves',
         '''    if (backend_eff == NET_BACKEND_INFINITY) {
        if (!mk8_infinity_load()) { LOG("[net] invalid server settings\\n"); backend_eff = NET_BACKEND_OURS; }
        return;
    }
    if (backend_eff == NET_BACKEND_OURS) return;  // (no name resolves''')
    # Never reload the global networking config while guest threads are live.
    edit(config, 'NetBackend net_backend(void) { init(); return ',
         'NetBackend net_backend(void) { init(); return mk8_infinity_live() ? NET_BACKEND_INFINITY : ')
    edit(config, 'NetBackend net_backend_setting(void) { init(); return backend_set;',
         'NetBackend net_backend_setting(void) { init(); return mk8_infinity_live() ? NET_BACKEND_INFINITY : backend_set;')
    edit(config, 'NetTrust net_tls_trust(void) { init(); return trust;',
         'NetTrust net_tls_trust(void) { return net_backend() == NET_BACKEND_INFINITY ? mk8_endpoint()->trust : trust;')
    edit(config, '    if (backend_eff == NET_BACKEND_OCW && ocw_resolve(n, ip)) return true;',
         '''    if (net_backend() == NET_BACKEND_INFINITY) {
        const InfinityEndpoint *server = mk8_endpoint();
        if (match(NEXTENDO_NAT_HOST, n)) *ip = server->nat ? server->nat : MK8_NAT_SECOND;
        else if (match("*.nintendo.net", n)) *ip = server->ip;
        else return false;
        remember(*ip, n);
        return true;
    }
    if (backend_eff == NET_BACKEND_OCW && ocw_resolve(n, ip)) return true;''')
    edit(config, 'return b == NET_BACKEND_LOCAL_NEX || b == NET_BACKEND_NEXTENDO || b == NET_BACKEND_OCW;',
         'return b == NET_BACKEND_LOCAL_NEX || b == NET_BACKEND_NEXTENDO || b == NET_BACKEND_OCW ||\n'
         '           b == NET_BACKEND_INFINITY;')
    # Never log tickets, including requests still draining after a disconnect.
    edit(config, 'return backend_set != NET_BACKEND_NEXTENDO && log_data_on;',
         'return backend_set != NET_BACKEND_NEXTENDO && backend_set != NET_BACKEND_INFINITY &&\n'
         '           !getenv("MK8_ONLINE_REQUEST") && log_data_on;')
    edit(config, '    if (backend_eff == NET_BACKEND_OURS) return false;',
         '    if (net_backend() == NET_BACKEND_INFINITY) return ip == mk8_endpoint()->ip;\n'
         '    if (backend_eff == NET_BACKEND_OURS) return false;')
    edit(config, '    if (backend_eff == NET_BACKEND_NEXTENDO) return true;  // (PIA',
         '    if (backend_eff == NET_BACKEND_NEXTENDO || net_backend() == NET_BACKEND_INFINITY) return true;  // (PIA')
    sockets = 'services/bsd_host.c'
    edit(sockets, '    if (has_to) host_addr(&to, ip, net_dest_port(ip, port));', '''    if (has_to) {
        uint32_t real = ip;
        uint16_t real_port = port;
        mk8_infinity_out(s->type == 2, &real, &real_port);
        host_addr(&to, real, net_dest_port(real, real_port));
    }''')
    edit(sockets, '''            uint32_t sip = ntohl(from.sin_addr.s_addr);
''', '''            uint32_t sip = ntohl(from.sin_addr.s_addr);
            uint16_t sport = ntohs(from.sin_port);
            if (s->type == 2) mk8_infinity_in(&sip, &sport, data ? (uint8_t *)data + got : NULL, (size_t)n);
''')
    edit(sockets, 's->type == 2 ? ntohs(from.sin_port) : s->peer_port);', 's->type == 2 ? sport : s->peer_port);')
    edit(sockets, '''    uint16_t hport = net_dest_port(ip, port);  // (the test server's own port for 443)
    host_addr(&a, ip, hport);''', '''    uint32_t real = ip;
    uint16_t hport = port;
    mk8_infinity_out(s->type == 2, &real, &hport);
    hport = net_dest_port(real, hport);  // (the test server's own port for 443)
    host_addr(&a, real, hport);''')

    edit('services/friend.c', '#include "mk8_friend_service.h"\n',
         '#include "mk8_infinity_friends.h"\n#include "mk8_friend_service.h"\n')
    edit('services/mk8_friend_service.h', 'bool ok=mk8_read_native_friends(state);',
         'bool ok=net_backend()==NET_BACKEND_INFINITY ? mk8_infinity_friends(state) : mk8_read_native_friends(state);')
    edit('services/friend.c', '    if (net_backend() == NET_BACKEND_NEXTENDO && mk8_friend_request(req, resp)) return;\n',
         '    if (net_backend() == NET_BACKEND_NEXTENDO && mk8_friend_request(req, resp)) return;\n'
         '    if (net_backend() == NET_BACKEND_INFINITY && (mk8_friend_request(req, resp) || mk8_infinity_show(req, resp)))\n'
         '        return;\n')
    edit('services/ssl.c', '    NetTrust trust = net_tls_trust();\n    if (trust == NET_TRUST_ANY &&',
         '    const char *name = mk8_infinity_name();\n'
         '    if (name) snprintf(c->sni, sizeof c->sni, "%s", name);\n'
         '    NetTrust trust = net_tls_trust();\n    if (trust == NET_TRUST_ANY &&')
    # A vanilla guest also receives this code when Rustendo rejects a CTGP room password.
    code = '        snprintf(t, sizeof t, "The game reports error %04u-%04u.", module, desc);\n'
    edit('services/am.c', code, code +
         '        if (module == 2618 && desc == 545 && mk8_online_rustendo()) {\n'
         '            extern void mk8_online_message(int);\n'
         '            LOG("[am] error applet: %s\\n", t);\n'
         '            mk8_online_message(-6);\n'
         '            return;\n'
         '        }\n')
    edit('services/am.c', '    else if (net_backend_setting() == NET_BACKEND_NEXTENDO)\n',
         '    else if (net_backend_setting() == NET_BACKEND_INFINITY) {\n'
         '        extern const char *mk8_online_error(void);\n'
         '        snprintf(full, sizeof full, "%s %s", t, mk8_online_error());\n'
         '    }\n'
         '    else if (net_backend_setting() == NET_BACKEND_NEXTENDO)\n')
