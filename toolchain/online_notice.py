"""Handle MK8 4.0.1's explicit online requests without disturbing local play."""
import shutil
from pathlib import Path

MESSAGES = '''extern "C" const char *mk8_online_error(void) {
    return mk8_menu_text(mk8_menu_language(),
        "Check your connection and your account under Online in the launcher.",
        "Confira sua conexão e sua conta na aba Online do launcher.",
        "Comprueba tu conexión y tu cuenta en la pestaña En línea del launcher.");
}
extern "C" void mk8_online_message(int status) {
    auto lang = mk8_menu_language();
    if (status == -3)
        menu_notice(mk8_menu_text(lang, "Turn off the experimental Mii head in the launcher before playing online.",
            "Desative a cabeça Mii experimental no launcher antes de jogar online.",
            "Desactiva la cabeza Mii experimental en el launcher antes de jugar en línea."), 4);
    else if (status < 0)
        menu_notice(mk8_menu_text(lang, "Could not connect. Check Online in the launcher.",
            "Não foi possível conectar. Confira Online no launcher.",
            "No se pudo conectar. Revisa En línea en el launcher."), 4);
    else if (status == 0)
        menu_notice(mk8_menu_text(lang, "Continue in the launcher. Press B to cancel.",
            "Continue no launcher. Pressione B para cancelar.",
            "Continúa en el launcher. Pulsa B para cancelar."), 2);
    else
        menu_notice(mk8_menu_text(lang, "Press B to cancel.",
            "Pressione B para cancelar.", "Pulsa B para cancelar."), 2);
}
'''

OLD = '''        snprintf(t, sizeof t, "You're offline. The game needs its online service, even for Course Practice: open %s, "
                 "Online, and sign in to Nextendo Network.", menu);
'''
NEW = '''        (void)menu;
        snprintf(t, sizeof t, "%s", mk8_menu_text(mk8_menu_language(),
                 "Open Online in the launcher to set up Infinity or Rustendo. For LAN races, join a room in the MK8-online launcher.",
                 "Abra Online no launcher para configurar o Infinity ou o Rustendo. Para jogar em LAN, entre em uma sala do launcher.",
                 "Abre En línea en el launcher para configurar Infinity o Rustendo. Para jugar en LAN, únete a una sala del launcher."));
'''
SIGNED_IN = "    if (nextendo_signed_in() && net_backend_setting() != NET_BACKEND_NEXTENDO)"
CTGP_NOTICE = '''    const char *pack = getenv("MK8_ROMFS_OVERLAY");
    if (pack && *pack)
        snprintf(t, sizeof t, "%s", mk8_menu_text(mk8_menu_language(),
                 "Online features are disabled when CTGP Deluxe is enabled. Please disable CTGP Deluxe to re-enable them.",
                 "Os recursos online ficam desativados com o CTGP Deluxe ativado. Desative o CTGP Deluxe para reativá-los.",
                 "Las funciones en línea se desactivan cuando CTGP Deluxe está activado. Desactiva CTGP Deluxe para volver a habilitarlas."));
    else if (nextendo_signed_in() && net_backend_setting() != NET_BACKEND_NEXTENDO)'''


def prepare(runtime):
    source = runtime/'ui/online_rows.mm'
    text = source.read_text(encoding='utf-8')
    if text.count(OLD) != 1 or text.count(SIGNED_IN) != 1:
        raise ValueError('Online notice boundary changed upstream')
    source.write_text(text.replace(SIGNED_IN, CTGP_NOTICE).replace(OLD, NEW) + '\n' + MESSAGES, encoding='utf-8')

    source = runtime/'services/nifm.c'
    text = source.read_text(encoding='utf-8')
    edits = [
        ('static void request(Service *s, IpcReq *req, IpcResp *resp) {',
         '#include "mk8_online_entry.h"\n\nstatic void request(Service *s, IpcReq *req, IpcResp *resp) {'),
        ('    NifmRequest *r = s->state;', '''    NifmRequest *r = s->state;
    if (req->cmd == 3) entry_waiting(r, true);
    if (req->cmd == 0 && entry_waiting(r, false)) {
        OUT(uint32_t, 0) = REQUEST_ON_HOLD; resp_size(resp, 4); return;
    }'''),
        ('        extern void online_offline_notice(void);\n        online_offline_notice();', '        hold_entry(r);'),
    ]
    for old, new in edits:
        if text.count(old) != 1:
            raise ValueError('NIFM request boundary changed upstream')
        text = text.replace(old, new)
    source.write_text(text, encoding='utf-8')
    shutil.copyfile(Path(__file__).resolve().parents[1]/'runtime/mk8/net/online_entry.h',
                    source.with_name('mk8_online_entry.h'))

    source = runtime/'services/am.c'
    text = source.read_text(encoding='utf-8')
    old = '''    else snprintf(full, sizeof full, "%s If it's an online error: check that you're online (Course World's courses come "
                  "from TGRCode or your own server; TGRCode sometimes asks to wait a few seconds).", t);'''
    new = '''    else snprintf(full, sizeof full, "%s For launcher rooms, use LAN Play, not Wireless Play. "
                  "Join the launcher room, select Play in room, then hold L + R and click the left stick "
                  "at the game's main menu. For VPN invitations, use the host's VPN IP and allow UDP 47820.", t);'''
    if text.count(old) != 1:
        raise ValueError('Game error notice boundary changed upstream')
    source.write_text(text.replace(old, new), encoding='utf-8')
