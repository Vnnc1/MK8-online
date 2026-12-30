// Copas do MK8 4.0.1 numa área maior (toolchain/cup_relocation.py; fase B do CTGP, docs/STATUS.md).
//
// O jogo guarda as copas em entradas de 0x80 bytes no começo de um objeto com lugar para 25 (12 do jogo base, 12 do
// DLC e a de batalha; f_70003f96b0 as monta). Ao fim dessa montagem, mk8_cups_built copia as 25 entradas para cá, onde
// há lugar para MK8_CUPS_CAPACITY; os pontos que leem as copas (índice limitado a 25) passam por mk8_cup_entry, que
// devolve esta área para esse objeto. O objeto original fica intacto (o mapa reverso em +0xC80 e a contagem em
// +0x1430 continuam lá). MK8_CUPS_RELOCATE=0: desligado, com o limite original de 25.
//
// Copas acrescentadas (MK8_CUPS_EXTRA) reusam os IDs de pistas que já estão numa copa de corrida: as tabelas por pista
// do jogo só existem para elas (posição = ID - 16 ou ID - 27; os IDs reservados dariam posições negativas). Cada pista
// acrescentada tem a sua pasta: quando a corrida sai de uma copa acrescentada (os leitores que copiam a pista escolhida
// para a seleção avisam por mk8_cup_select), os montadores de caminho Course/%s e Course/%s/%s (f_700089ed04,
// f_700089ec04) pedem o nome a mk8_course_folder, que devolve a pasta dela no lugar do nome da pista original.
#include "rt.h"
#include "romfs_paths.h"
#include <stddef.h>
#include <stdint.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

#define MK8_CUPS_ORIGINAL 25
#define MK8_CUPS_CAPACITY 73  // 25 original entries + four pages of 12, including any CTGP cups
#define MK8_CUPS_ADDED (MK8_CUPS_CAPACITY - MK8_CUPS_ORIGINAL)
#define MK8_CUP_BYTES 0x80
#define MK8_CUPS_REVERSE 0xC80  // 123 x {u32 cup, u32 slot} by course ID; -1 when no cup has the course
#define MK8_RACE_CUPS 24        // (the 25th entry is the battle cup)
#define MK8_COURSE_IDS 123
#define MK8_SETTINGS_COURSE 0x1a0  // course ID in the race settings the path builders take
#define MK8_FOLDER_MAX 32
#define MK8_ARENA_PAGES 8
#define MK8_ARENA_FIRST 67
#define MK8_RACE_SLOTS (MK8_CUPS_ADDED * 4)
#define MK8_PICTURES_MAX (MK8_RACE_SLOTS + MK8_ARENA_PAGES * 8)

static _Alignas(64) uint8_t g_cups[MK8_CUPS_CAPACITY * MK8_CUP_BYTES];
static uint64_t g_cups_object;
static int g_cups_on = -1, g_cups_added, g_cups_preview = -1, g_cups_selected = -1;
static bool g_ctgp_vote, g_ctgp_remap;
static uint32_t g_friends_pack, g_card_tag;
static char g_room_password[16];
static bool g_internet, g_time_trial;
static int g_winning_slot = -1;
extern unsigned mk8_friends_roster(uint8_t players[][10]);
extern bool mk8_online_rustendo(void);
extern void mk8_online_message(int status);
static int16_t g_ids[MK8_CUPS_ADDED][4];
static int16_t g_local_donors[4][4];
static int32_t g_cup_labels[MK8_CUPS_ADDED];  // (-1: none given)
static char g_folders[MK8_CUPS_ADDED][4][MK8_FOLDER_MAX];
static char g_seasons[MK8_CUPS_ADDED][3][MK8_FOLDER_MAX];
static _Alignas(16) uint8_t g_arenas[MK8_ARENA_PAGES][MK8_CUP_BYTES];
static char g_arena_folders[MK8_ARENA_PAGES * 8][6];
static int g_arena_pages, g_arena_page, g_arena_armed;

static int cups_enabled(void) {
    if (g_cups_on < 0) {
        const char *e = getenv("MK8_CUPS_RELOCATE");
        g_cups_on = !(e && e[0] == '0' && !e[1]);
    }
    return g_cups_on;
}

// An empty cup: 8 course records {-1, -1, -1, 0}, as the game's own unused records.
static void cups_clear(uint8_t *entry) {
    for (int k = 0; k < 8; k++) {
        memset(entry + 16 * k, 0xff, 12);
        memset(entry + 16 * k + 12, 0, 4);
    }
}

// MK8_CUPS_EXTRA: added cups, `;` between cups and `,` between their 4 courses, each `<course ID>:<name label>:<folder>`
// (e.g. "30000=27:31000:CTGP01,28:31001:CTGP02,19:31002:CTGP03,17:31003:CTGP04"); a cup may start with its own name
// label and `=`. The course ID must be in one of the game's race cups (its tables exist) and appear once per added
// cup; the folder is Course/<folder> in the RomFS overlay; a course's name label n has its race-intro text at n + 100,
// as the game's. Returns the number of cups, or -1 (and nothing usable) for anything else.
int mk8_cups_parse(const char *spec, uint8_t *entries, int capacity, const uint8_t *reverse, int16_t ids[][4],
                   char folders[][4][MK8_FOLDER_MAX], int32_t labels[]) {
    int cups = 0, slot = 0;
    const char *p = spec;
    if (!p || !*p) return 0;
    if (capacity <= 0) return -1;
    cups_clear(entries);
    while (*p) {
        char *end;
        if (slot == 0) {
            labels[cups] = -1;
            unsigned long cup = strtoul(p, &end, 10);
            if (end != p && *end == '=') {
                if (cup == 0 || cup > 0x7fffffff) return -1;
                labels[cups] = (int32_t)cup;
                p = end + 1;
            }
        }
        unsigned long id = strtoul(p, &end, 10);
        if (end == p || *end != ':' || id >= MK8_COURSE_IDS || slot >= 4) return -1;
        p = end + 1;
        unsigned long label = strtoul(p, &end, 10);
        if (end == p || *end != ':' || label == 0 || label > 0x7fffffff) return -1;
        p = end + 1;
        int n = 0;
        while ((p[n] >= 'A' && p[n] <= 'Z') || (p[n] >= 'a' && p[n] <= 'z') || (p[n] >= '0' && p[n] <= '9') || p[n] == '_')
            n++;
        if (n == 0 || n >= MK8_FOLDER_MAX) return -1;
        // The UI task sizes its heap before the game has built the reverse map.
        if (reverse) {
            uint32_t cup;
            memcpy(&cup, reverse + id * 8, 4);
            if (cup >= MK8_RACE_CUPS) return -1;  // (no cup, or the battle cup's)
        }
        for (int s = 0; s < slot; s++)
            if (ids[cups][s] == (int16_t)id) return -1;
        uint8_t *record = entries + cups * MK8_CUP_BYTES + 16 * slot;
        uint32_t words[3] = {(uint32_t)id, 0xffffffffu, (uint32_t)label};
        memcpy(record, words, 12);
        record[12] = 0;
        memcpy(folders[cups][slot], p, n);
        folders[cups][slot][n] = 0;
        ids[cups][slot++] = (int16_t)id;
        p += n;
        if (*p == ',') {
            if (!p[1] || slot == 4) return -1;
            p++;
        } else if (*p == ';' || !*p) {
            if (slot != 4) return -1;
            cups++;
            slot = 0;
            if (*p) {
                p++;
                if (!*p || cups >= capacity) return -1;
                cups_clear(entries + cups * MK8_CUP_BYTES);
            }
        } else {
            return -1;
        }
    }
    return cups;
}

// The CTGP importer records a console index for each course in the cups it changes.
// Slot records store the platform label at +4 and the course name at +8.
static void apply_ctgp_platforms(int added) {
    const char *overlay = getenv("MK8_ROMFS_OVERLAY");
    char path[4096];
    if (!overlay || !*overlay ||
        snprintf(path, sizeof path, "%s/mk8-ctgp-platforms.bin", overlay) >= (int)sizeof path) return;
    FILE *file = mk8_romfs_input(path);
    if (!file) return;
    uint8_t data[10 + 64];
    size_t n = fread(data, 1, sizeof data, file);
    bool complete = fgetc(file) == EOF && !ferror(file);
    fclose(file);
    if (!complete || n < 10 || memcmp(data, "CTGPPLT1", 8)) return;
    unsigned first = data[8], cups = data[9];
    if (n != 10 + 4 * cups) return;
    if (!(first == 0 && cups == 16 && added == 0) &&
        !(first == 12 && cups == 12 && added == 0) &&
        !(first == MK8_CUPS_ORIGINAL && cups == 16 && added >= 16)) return;
    for (unsigned i = 0; i < 4 * cups; ++i)
        if (data[10 + i] > 8) return;
    for (unsigned i = 0; i < 4 * cups; ++i) {
        uint32_t console = data[10 + i] ? 1460 + data[10 + i] : UINT32_MAX;
        memcpy(g_cups + (first + i / 4) * MK8_CUP_BYTES + (i % 4) * 16 + 4, &console, sizeof console);
    }
}

// Each byte selects the replaced IDs (67..74) on one additional page. Battle uses
// its own reverse map, so keep all eight original IDs and their nonsequential positions.
static void arena_folders(void) {
    const char *spec = getenv("MK8_ARENAS_EXTRA");
    if (!getenv("MK8_CUSTOM_TRACKS") || !spec || !*spec) return;
    size_t length = strlen(spec);
    if (length % 2 || length > 2 * MK8_ARENA_PAGES || strspn(spec, "0123456789abcdef") != length)
        FATAL("[mk8:cups] invalid battle pages\n");
    for (size_t p = 0; p < length / 2; p++) {
        char hex[] = {spec[2 * p], spec[2 * p + 1], 0};
        unsigned mask = (unsigned)strtoul(hex, NULL, 16);
        if (!mask) FATAL("[mk8:cups] empty battle page\n");
        for (unsigned bit = 0; bit < 8; bit++) {
            if (!(mask & (1u << bit))) continue;
            unsigned n = (unsigned)p * 8 + bit;
            snprintf(g_arena_folders[n], sizeof g_arena_folders[n], "BA%03u", n);
        }
    }
    g_arena_pages = (int)length / 2;
}

static void arena_pages(void) {
    for (int p = 0; p < g_arena_pages; p++) {
        memcpy(g_arenas[p], g_cups + MK8_RACE_CUPS * MK8_CUP_BYTES, MK8_CUP_BYTES);
        unsigned seen = 0;
        for (int s = 0; s < 8; s++) {
            uint8_t *record = g_arenas[p] + 16 * s;
            uint32_t id;
            memcpy(&id, record, 4);
            unsigned bit = id - MK8_ARENA_FIRST;
            if (bit >= 8 || (seen & (1u << bit))) FATAL("[mk8:cups] invalid battle slot\n");
            seen |= 1u << bit;
            unsigned n = (unsigned)p * 8 + bit;
            if (!*g_arena_folders[n]) continue;
            uint32_t fields[] = {UINT32_MAX, 32000 + n};
            memcpy(record + 4, fields, sizeof fields);
        }
    }
}

int64_t mk8_arena_pages(void) { return g_arena_pages; }

int64_t mk8_arena_turn(uint64_t keys) {
    // Only the active board receives this callback. Returning from a canceled
    // confirmation keeps the visible page, but Random must use the original arenas.
    g_arena_armed = 0;
    if (!g_arena_pages || ((keys & 0x1800) != 0x800 && (keys & 0x1800) != 0x1000)) return 0;
    g_arena_page = (g_arena_page + (keys & 0x800 ? g_arena_pages : 1)) % (g_arena_pages + 1);
    LOG("[mk8:cups] battle page %d/%d\n", g_arena_page + 1, g_arena_pages + 1);
    return 1;
}

static int extra_cups(const uint8_t *reverse) {
    const char *spec = getenv("MK8_CUPS_EXTRA");
    int added = mk8_cups_parse(spec, g_cups + MK8_CUPS_ORIGINAL * MK8_CUP_BYTES, MK8_CUPS_ADDED,
                               reverse, g_ids, g_folders, g_cup_labels);
    if (added < 0) FATAL("[mk8:cups] MK8_CUPS_EXTRA inválido: %s\n", spec);
    if (!g_arena_pages) arena_folders();
    return added;
}

static uint32_t vote_fingerprint(const void *data, unsigned len) {
    const uint8_t *bytes = data;
    uint32_t hash = 2166136261u;
    for (unsigned i = 0; i < len; ++i) hash = (hash ^ bytes[i]) * 16777619u;
    return hash;
}

// Without the pass, multiplayer rejects DLC IDs. Only borrow the first four cups'
// IDs for CTGP49–64 during the session, keeping local Time Trial records distinct.
static void ctgp_donors(bool multiplayer) {
    if (!g_ctgp_remap) return;
    for (int i = 0; i < 4; ++i) {
        for (int s = 0; s < 4; ++s) {
            uint32_t id = multiplayer ? g_ids[i][s] : g_local_donors[i][s];
            g_ids[12 + i][s] = (int16_t)id;
            memcpy(g_cups + (MK8_CUPS_ORIGINAL + 12 + i) * MK8_CUP_BYTES + 16 * s, &id, sizeof id);
        }
    }
}

// At the end of the cup builder (f_70003f96b0): its object's 25 entries, the added cups after them and empty ones.
// The game's reverse map (course ID -> cup, position) and its count stay as they are: each course keeps its own cup.
void mk8_cups_built(uint64_t object) {
    if (!cups_enabled() || !object) return;
    memcpy(g_cups, (const void *)(uintptr_t)object, MK8_CUPS_ORIGINAL * MK8_CUP_BYTES);
    for (int i = MK8_CUPS_ORIGINAL; i < MK8_CUPS_CAPACITY; i++) cups_clear(g_cups + i * MK8_CUP_BYTES);
    int added = extra_cups((const uint8_t *)(uintptr_t)(object + MK8_CUPS_REVERSE));
    if (added >= 0) apply_ctgp_platforms(added);
    arena_pages();
    const char *votes = getenv("MK8_CTGP_VOTE"), *dlc = getenv("MK8_DLC_ROOT");
    g_ctgp_vote = added == 16 && votes && !strcmp(votes, "1");
    const char *pack = getenv("MK8_CTGP_FRIENDS");
    g_friends_pack = 0;
    // Keep the online guards active even for a zero hash. Only the low 25 bits enter a vote.
    if (added == 16 && !g_ctgp_vote && pack && strlen(pack) == 64 && strspn(pack, "0123456789abcdef") == 64) {
        g_friends_pack = vote_fingerprint(pack, 64) | 0x80000000u;
        memcpy(g_room_password, pack, sizeof g_room_password - 1);
    }
    g_ctgp_remap = (g_ctgp_vote || g_friends_pack) && (!dlc || !*dlc);
    if (g_ctgp_remap) {
        memcpy(g_local_donors, g_ids + 12, sizeof g_local_donors);
        if ((g_ctgp_vote && !g_time_trial) || g_internet) ctgp_donors(true);
    }
    for (int i = 0; i < added; ++i) {
        g_seasons[i][0][0] = 0;
        for (int s = 0; s < 4; ++s) {
            const char *folder = g_folders[i][s];
            if (strncmp(folder, "TK", 2) || strlen(folder) != 5) continue;
            // A filler keeps the original name and console badge. A replacement borrows only the ID.
            uint32_t where[2];
            memcpy(where, (const void *)(uintptr_t)(object + MK8_CUPS_REVERSE + g_ids[i][s] * 8), sizeof where);
            if (where[0] < MK8_RACE_CUPS && where[1] < 4) {
                const uint8_t *stock = g_cups + where[0] * MK8_CUP_BYTES + where[1] * 16;
                uint8_t *entry = g_cups + (MK8_CUPS_ORIGINAL + i) * MK8_CUP_BYTES + s * 16;
                if (!memcmp(entry + 8, stock + 8, 4)) memcpy(entry + 4, stock + 4, 4);
            }
            if (g_ids[i][s] != 52) continue;
            for (int j = 0; j < 3; ++j)
                snprintf(g_seasons[i][j], MK8_FOLDER_MAX, "%.5s_%d", folder, 64 + j);
        }
    }
    if (g_cups_object != object || g_cups_added != added) {
        LOG("[mk8:cups] %d entradas + %d copa(s) acrescentada(s) em área de %d (objeto %llx)\n", MK8_CUPS_ORIGINAL,
            added, MK8_CUPS_CAPACITY, (unsigned long long)object);
    }
    g_cups_object = object;
    g_cups_added = added;
    const char *preview = getenv("MK8_CUPS_PREVIEW");
    g_cups_preview = (preview && added > 0) ? atoi(preview) : -1;
    if (g_cups_preview >= MK8_RACE_CUPS) g_cups_preview = -1;
}

static uint64_t cup_index(uint64_t base, uint64_t index) {
    if (g_cups_object && base == g_cups_object && index < MK8_CUPS_CAPACITY && cups_enabled())
        return (int64_t)index == g_cups_preview ? MK8_CUPS_ORIGINAL : index;
    return UINT64_MAX;
}

// What the readers' `object + (index << 7)` became (their limit is MK8_CUPS_CAPACITY now): the relocated entry for the
// builder's object; for anything else, or with the relocation off, the original arithmetic with its limit of 25.
// MK8_CUPS_PREVIEW=<cup> (diagnostic, until the cup screen shows the added cups): that cup's entry is the first added.
uint64_t mk8_cup_entry(uint64_t base, uint64_t index) {
    uint64_t at = cup_index(base, index);
    if (at == MK8_RACE_CUPS && g_arena_page)
        return (uint64_t)(uintptr_t)g_arenas[g_arena_page - 1];
    if (at != UINT64_MAX) return (uint64_t)(uintptr_t)(g_cups + at * MK8_CUP_BYTES);
    if (index >= MK8_CUPS_ORIGINAL) index = 0;
    return base + (index << 7);
}

// Which races take an added cup's course folders ("armed"): only those set up by choosing that cup. A choice from
// the cup screen (f_70004980a0, f_7000498e90) arms the next race, whichever of the cup's courses it is, and its
// restarts (the same course again). A Grand Prix (f_70004fb290) arms all four races in order and the results replay.
// Returning to Gu_Menu after racing clears the choice so a random VS race can use the original course ID.
static int g_armed_cup = -1, g_armed_gp, g_armed_slot = -1;
static _Atomic(const char *) g_race_folder;  // also read by the audio and resource threads

bool mk8_ctgp_friends_race(void) {
    return g_internet && g_race_folder != NULL;
}

static void cup_chosen(uint64_t at, int gp) {
    if (at == UINT64_MAX) return;
    if ((int)at != g_cups_selected) {
        if (at >= MK8_CUPS_ORIGINAL) LOG("[mk8:cups] copa acrescentada %d escolhida\n", (int)at - MK8_CUPS_ORIGINAL + 1);
        else if (g_cups_selected >= MK8_CUPS_ORIGINAL && g_cups_added > 0) LOG("[mk8:cups] copa %d escolhida\n", (int)at);
        g_cups_selected = (int)at;
    }
    int cup = (int)at - MK8_CUPS_ORIGINAL;
    g_armed_cup = cup >= 0 && cup < g_cups_added ? cup : -1;
    g_arena_armed = at == MK8_RACE_CUPS ? g_arena_page : 0;
    g_armed_gp = gp;
    g_armed_slot = -1;
}

// The readers that copy the chosen course into the selection (f_70004980a0, f_7000498e90): the same entry, and the
// cup it came from is the one the next race is from.
uint64_t mk8_cup_select(uint64_t base, uint64_t index) {
    cup_chosen(cup_index(base, index), 0);
    return mk8_cup_entry(base, index);
}

// The Grand Prix's reader (f_70004fb290: the cup's 4 courses into its list): its four races are from the cup.
uint64_t mk8_cup_select_gp(uint64_t base, uint64_t index) {
    cup_chosen(cup_index(base, index), 1);
    return mk8_cup_entry(base, index);
}

// ---- the cup select screen's pages. The game has two: 12 buttons with cups 0-11 (f_7000494b44) or 12-23
// (f_7000495564), and turning (f_70004966c8, bit 11 or 12 of the input) switches its page byte (+0x5a3) between them.
// With added cups the runtime keeps more: the page shown is base (0), DLC (1) or added (pages 2 to 5),
// turning moves through all of them, and the button setups ask mk8_cup_page_id for each button's cup. Without added
// cups nothing changes.
static int g_cup_page = -1, g_cup_turn, g_stock_cups_only;

static void stock_pages(bool stock) {
    if (stock && g_internet) {
        g_card_tag = 0;
        g_winning_slot = -1;
    }
    if (stock != g_stock_cups_only) {
        g_stock_cups_only = stock;
        g_cup_turn = 0;
        g_cup_page = g_cups_selected = g_armed_cup = -1;
    }
}

// Time Trials key records and staff ghosts by the donor ID. Keep both original pages intact.
void mk8_cup_menu_mode(uint64_t mode) {
    if (!g_internet && (g_friends_pack || g_ctgp_vote)) {
        g_time_trial = mode == 1;
        // Manual LAN and Steam launches can reach local records before entering the room.
        if (g_ctgp_vote) ctgp_donors(!g_time_trial);
    }
    if (g_cups_added > 0 && !g_internet && getenv("MK8_CUSTOM_TRACKS")) stock_pages(mode != 0 && mode != 2);
}

// From the navigation, after it switches the game's page: which way (bit 12 forward, bit 11 back).
void mk8_cup_page_turn(uint64_t input) {
    // The online picker skips the offline menu-mode hook.
    if (g_internet) stock_pages(mk8_friends_roster(NULL) < 2);
    if (g_cups_added > 0 && !g_stock_cups_only)
        g_cup_turn = ((input >> 12) & 1) ? 1 : ((input >> 11) & 1) ? -1 : 1;
}

// From the button setups, for each button's cup (0-11 on the first page, 12-23 on the second): the page decided at
// the first button (after a turn, the next page that way; on opening, the page of the chosen cup if it is added).
uint64_t mk8_cup_page_id(uint64_t id) {
    if (g_internet && (id == 0 || id == 12)) stock_pages(mk8_friends_roster(NULL) < 2);
    if (g_cups_added <= 0 || g_stock_cups_only || id >= MK8_RACE_CUPS) return id;
    int slot = (int)(id % 12), game = (int)(id / 12), pages = 2 + (g_cups_added + 11) / 12;
    if (slot == 0) {
        if (g_cup_turn) {
            int from = g_cup_page >= 0 ? g_cup_page : !game;
            g_cup_page = (from + g_cup_turn + pages) % pages;
            g_cup_turn = 0;
        } else {
            g_cup_page = g_cups_selected >= MK8_CUPS_ORIGINAL ? 2 + (g_cups_selected - MK8_CUPS_ORIGINAL) / 12 : game;
        }
    }
    int page = g_cup_page >= 0 ? g_cup_page : game;
    return page >= 2 ? (uint64_t)(MK8_CUPS_ORIGINAL + (page - 2) * 12 + slot) : (uint64_t)(page * 12 + slot);
}

// From the per-cup DLC check (f_7000863428), which the cup state query (f_7000494e44) asks for the cups past the
// first 12: 0 is no restriction (what an owned DLC cup answers: the cup shows and can be chosen); anything else makes
// the query ask again, and its cup is shown with "???" (state 0 for 3, 2 otherwise). An added cup with courses has no
// restriction, an empty one has (1); -1 for the game's cups, which it answers itself (traced 15/11/2026).
int64_t mk8_cup_owned(uint64_t id) {
    if (g_cups_added <= 0 || id < MK8_CUPS_ORIGINAL || id >= MK8_CUPS_CAPACITY) return -1;
    return !g_stock_cups_only && (int64_t)id - MK8_CUPS_ORIGINAL < g_cups_added ? 0 : 1;
}

// The builder records 64 (spring), 65 (autumn) and 66 (winter) at the same slot as 52 (summer).
static bool same_course(int cup, int slot, uint32_t id) {
    return g_ids[cup][slot] == (int32_t)id ||
           (g_ids[cup][slot] == 52 && g_seasons[cup][0][0] && id >= 64 && id <= 66);
}

// 4.0.1 uses 12 rows of 0x18 bytes. The first 10 bytes identify the voter.
// +0x10 is the game's 7-bit course plus Random. Private votes use the spare
// word at +0x14, leaving the game's course and packet size intact.
typedef struct {
    uint8_t voter[10], pad[6], vote, reserved[3];
    uint32_t choice;
} CupBallot;
_Static_assert(sizeof(CupBallot) == 0x18 && offsetof(CupBallot, vote) == 0x10 &&
               offsetof(CupBallot, choice) == 0x14, "LAN 4.0.1 ballot");
#define CTGP_TAG 0x43540000u
static CupBallot g_cards[12];  // UI receives the voter ID, without the ballot table
static _Atomic bool g_fallback;
static bool g_notified;

bool mk8_cup_online_tick(bool entry, bool home) {
    static bool warned;
    if (home && g_time_trial) {
        g_time_trial = false;
        if (g_ctgp_vote) ctgp_donors(true);
    }
    if (!g_friends_pack) return entry;
    // Online Ghosts shares the connecting page with Online Play. A custom
    // record must never be submitted as the original course it borrows.
    if (entry && g_time_trial) {
        if (!warned) mk8_online_message(-5);
        warned = true;
        return false;
    }
    warned = false;
    if ((entry && !g_internet) || (home && g_internet)) {
        g_internet = entry;
        ctgp_donors(entry);
        g_stock_cups_only = entry;
        g_cup_turn = g_card_tag = 0;
        g_cup_page = g_cups_selected = g_armed_cup = g_winning_slot = -1;
        g_race_folder = NULL;
        g_notified = g_fallback = false;
    }
    if (g_fallback && atomic_exchange(&g_fallback, false)) mk8_online_message(-4);
    return entry;
}

bool mk8_ctgp_rustendo(void) {
    return g_friends_pack && mk8_online_rustendo();
}

// Rustendo 109/38 embeds MatchmakeSession at +0x10. 109/39 has its own user_password.
// Keep the game's NEX string storage and let the regular serializer write both requests.
bool mk8_ctgp_room_password(uint64_t param, bool create) {
    if (!mk8_ctgp_rustendo()) return true;
    if ((param & 7) || param < GUEST_LO || param > GUEST_HI - (create ? 0x135 : 0x60)) return false;
    uint8_t *p = (uint8_t *)(uintptr_t)param;
    uint8_t *str = p + (create ? 0x10 + 0xf8 : 0x38);
    uint64_t data, capacity;
    memcpy(&data, str + 0x18, 8);
    memcpy(&capacity, str + 0x20, 8);
    if (data != (uintptr_t)(str + 8) || capacity != sizeof g_room_password ||
        (str[8] && memcmp(str + 8, g_room_password, sizeof g_room_password))) {
        LOG("[mk8:cups] Rustendo: unexpected room password field, cancelling request\n");
        return false;
    }
    memcpy(str + 8, g_room_password, sizeof g_room_password);
    if (create) p[0x10 + 0x124] = 1;
    return true;
}

// Each voter also confirms the pack and the same set of seats.
// This compact compatibility check is not authentication.
static uint32_t friends_tag(const uint8_t players[][10], unsigned count) {
    if (count < 2 || count > 12) return 0;
    uint32_t tag = g_friends_pack;
    for (unsigned i = 0; i < count; ++i) tag += vote_fingerprint(players[i], 10); // seat order can differ
    tag <<= 7; // 0 for stock/Random, 1..64 for an added course
    return tag == CTGP_TAG ? 0 : tag;
}

void mk8_cup_ballot(uint64_t table, uint64_t row, uint64_t source, uint64_t caller) {
    if (!g_ctgp_vote && !g_internet) return;
    CupBallot *to = (CupBallot *)(uintptr_t)row;
    uint32_t tag = CTGP_TAG;
    if (g_internet) {
        uint8_t players[12][10];
        unsigned n = mk8_friends_roster(players);
        tag = friends_tag(players, n);
        if (caller == 0x7000849a70ull) {
            g_winning_slot = -1;
            g_notified = false;
        }
        if (!tag) {
            g_card_tag = 0;
            return;
        }
    }
    unsigned choice = 0;
    if (caller == 0x700084b7c8ull) {
        const CupBallot *from = (const CupBallot *)(uintptr_t)source;
        if (from->vote == to->vote) choice = from->choice;
    } else if (caller == 0x7000849a70ull) {
        if (g_internet) choice = tag;
        if (!(to->vote & 0x80) && g_armed_cup >= 0 && g_armed_cup < g_cups_added)
            for (int s = 0; s < 4; ++s)
                if (same_course(g_armed_cup, s, to->vote)) choice = tag + 1 + 4 * g_armed_cup + s;
    }
    g_card_tag = tag;
    to->choice = choice;
    memcpy(g_cards, (const void *)(uintptr_t)table, sizeof g_cards);
}

void mk8_cup_swap(uint64_t left, uint64_t right) {
    if (!g_ctgp_vote && !(g_internet && g_card_tag)) return;
    CupBallot *a = (CupBallot *)(uintptr_t)left, *b = (CupBallot *)(uintptr_t)right;
    uint32_t choice = a->choice;
    a->choice = b->choice;
    b->choice = choice;
}

static int ballot_slot(const CupBallot *rows, const void *voter, uint64_t id, uint32_t tag) {
    uint64_t key;
    memcpy(&key, voter, sizeof key);
    if (!key) return -1;
    for (int i = 0; i < 12; ++i) {
        const CupBallot *b = &rows[i];
        if (b->vote != id || memcmp(b->voter, voter, sizeof b->voter)) continue;
        uint32_t k = b->choice - tag - 1;
        if (k < 4u * g_cups_added && same_course(k / 4, k % 4, id)) return (int)k;
    }
    return -1;
}

static bool friends_agree(const CupBallot *rows) {
    uint8_t players[12][10];
    unsigned n = mk8_friends_roster(players);
    if (!g_card_tag || friends_tag(players, n) != g_card_tag) return false;
    unsigned seen = 0;
    for (int i = 0; i < 12; ++i) {
        const CupBallot *b = &rows[i];
        uint64_t key;
        memcpy(&key, b->voter, sizeof key);
        // Between races MK8 clears the voter key but can leave the previous choice behind.
        if (!key) continue;
        unsigned j = 0;
        while (j < n && memcmp(b->voter, players[j], 10)) ++j;
        if (j == n || (seen & (1u << j))) return false;
        seen |= 1u << j;
        uint32_t k = b->choice - g_card_tag;
        if (k && (k > 64 || !same_course((k - 1) / 4, (k - 1) % 4, b->vote))) return false;
    }
    return seen == (1u << n) - 1;
}

void mk8_cup_winner(uint64_t table, uint64_t id) {
    if (!g_ctgp_vote && !g_internet) return;
    const CupBallot *rows = (const CupBallot *)(uintptr_t)table;
    int slot = g_card_tag ? ballot_slot(rows, rows + 12, id, g_card_tag) : -1;
    if (g_internet) {
        if (g_card_tag && !friends_agree(rows)) {
            // The game resolves the winner repeatedly as it merges votes.
            if (!g_notified && (slot >= 0 || g_armed_cup >= 0)) {
                LOG("[mk8:cups] CTGP Friends vote incomplete or mismatched, using original course\n");
                g_notified = g_fallback = true;
            }
            slot = -1;
        }
        g_winning_slot = slot;
    }
    cup_chosen(slot < 0 ? 0 : MK8_CUPS_ORIGINAL + slot / 4, 0);
}

// The reader that sets the selection from a course ID (f_70004a3940): it found the cup and position in the reverse
// map, always a game cup's, and will read the record at entry + position x 16. When the added cup chosen before has
// that course, it stays chosen and the record read is the added cup's (its name label, for one): the entry given back
// is offset so that the game's position lands on it. Otherwise the race is from the game cup (a random course, say).
uint64_t mk8_cup_by_course(uint64_t base, uint64_t index, uint64_t course) {
    uint64_t at = cup_index(base, index);
    int cup = g_cups_selected - MK8_CUPS_ORIGINAL;
    if (at != UINT64_MAX && at < MK8_CUPS_ORIGINAL && cup >= 0 && cup < g_cups_added && course < MK8_COURSE_IDS) {
        uint32_t position;
        memcpy(&position, (const void *)(uintptr_t)(base + MK8_CUPS_REVERSE + course * 8 + 4), 4);
        for (int s = 0; s < 4 && position < 8; s++)
            if (same_course(cup, s, (uint32_t)course))
                return (uint64_t)(uintptr_t)(g_cups + (MK8_CUPS_ORIGINAL + cup) * MK8_CUP_BYTES + 16 * s) - 16 * position;
    }
    return mk8_cup_select(base, index);
}

// From the cup name lookup (f_700041fd6c: the game's table of 24 cup name labels, read without a limit): an added
// cup's own label; -1 for the game's cups and for an added cup with none, which the game answers itself.
int64_t mk8_cup_label(uint64_t id) {
    // The GP intro looks the cup up by its donor even after the added course is loaded.
    const char *folder = g_race_folder;
    if (id < MK8_RACE_CUPS && g_armed_gp && g_armed_cup >= 0 && folder && !strncmp(folder, "TK", 2))
        id = MK8_CUPS_ORIGINAL + g_armed_cup;
    if (g_cups_added <= 0 || id < MK8_CUPS_ORIGINAL || id >= (uint64_t)(MK8_CUPS_ORIGINAL + g_cups_added)) return -1;
    return g_cup_labels[id - MK8_CUPS_ORIGINAL];
}

// The readers that find a course's cup and position in the reverse map to show it (the race's course name, for one):
// while an added cup is chosen, the game cup they read comes with that added cup's records (their name labels) in
// the places of the courses it borrows from it; any other cup, or no added cup chosen, as it is.
static _Alignas(16) uint8_t g_cup_view[MK8_CUPS_ORIGINAL][MK8_CUP_BYTES];

uint64_t mk8_cup_by_slot(uint64_t base, uint64_t index) {
    uint64_t at = cup_index(base, index);
    if (at == MK8_RACE_CUPS && !g_arena_armed)
        return (uint64_t)(uintptr_t)(g_cups + at * MK8_CUP_BYTES);
    int cup = g_cups_selected - MK8_CUPS_ORIGINAL;
    if (at != UINT64_MAX && at < MK8_CUPS_ORIGINAL && cup >= 0 && cup < g_cups_added) {
        const uint8_t *game = g_cups + at * MK8_CUP_BYTES, *added = g_cups + (MK8_CUPS_ORIGINAL + cup) * MK8_CUP_BYTES;
        int changed = 0;
        memcpy(g_cup_view[at], game, MK8_CUP_BYTES);
        for (int k = 0; k < 8; k++) {
            int32_t id;
            memcpy(&id, game + 16 * k, 4);
            for (int s = 0; s < 4 && id >= 0; s++)
                if (g_ids[cup][s] == id || ((g_ctgp_vote || g_internet) && id == 52 && g_ids[cup][s] == 64)) {
                    memcpy(g_cup_view[at] + 16 * k, added + 16 * s, 16);
                    changed = 1;
                }
        }
        if (changed) return (uint64_t)(uintptr_t)g_cup_view[at];
    }
    return mk8_cup_entry(base, index);
}

// From the path builders, with the name they chose for the race's course: the course's folder when the race is from
// an added cup that has it, the name unchanged otherwise.
uint64_t mk8_course_folder(uint64_t settings, uint64_t name) {
    if (!settings) {
        g_race_folder = NULL;
        return name;
    }
    uint32_t id;
    memcpy(&id, (const void *)(uintptr_t)(settings + MK8_SETTINGS_COURSE), 4);
    int cup = g_armed_cup;
    if (g_internet && id == 0 && g_armed_slot >= 0) g_winning_slot = -1;
    if (g_internet && (g_winning_slot < 0 || cup != g_winning_slot / 4 ||
                       !same_course(cup, g_winning_slot % 4, id))) {
        g_race_folder = NULL;
        return name;
    }
    if (g_arena_armed) {
        unsigned bit = id - MK8_ARENA_FIRST;
        if (bit < 8) {
            const char *arena = g_arena_folders[(g_arena_armed - 1) * 8 + bit];
            if (*arena) {
                if (g_race_folder != arena) LOG("[mk8:cups] battle %u: Course/%s\n", id, arena);
                g_race_folder = arena;
                return (uint64_t)(uintptr_t)arena;
            }
        } else if (id == 0 || id >= 16) g_arena_armed = 0;
    }
    if (id < 16 || id >= MK8_COURSE_IDS || cup < 0 || cup >= g_cups_added) {
        if (id == 0 && g_armed_slot >= 0)
            g_armed_cup = -1;  // Gu_Menu ends the race, including any podium replay
        g_race_folder = NULL;
        return name;
    }
    for (int s = 0; s < 4; s++) {
        if (!same_course(cup, s, id)) continue;
        // (the armed race and its restarts; in a Grand Prix the next of its courses as well)
        // The podium revisits one of the GP courses after the fourth race, before Gu_Menu.
        bool podium = g_armed_gp && g_armed_slot == 3;
        if (g_armed_slot >= 0 && s != g_armed_slot && !(g_armed_gp && s == g_armed_slot + 1) && !podium) break;
        g_armed_slot = s;
        const char *folder = id == (uint32_t)g_ids[cup][s] ? g_folders[cup][s] : g_seasons[cup][id - 64];
        if (g_race_folder != folder)
            LOG("[mk8:cups] pista %u da copa acrescentada %d: Course/%s\n", id, cup + 1, folder);
        g_race_folder = folder;
        return (uint64_t)(uintptr_t)folder;
    }
    if (g_armed_cup >= 0) LOG("[mk8:cups] corrida da pista %u fora da copa acrescentada %d: pasta do jogo\n", id, cup + 1);
    g_race_folder = NULL;
    g_armed_cup = -1;  // (any other course: the races after it are not the cup's)
    return name;
}

// From nn::fs::OpenFile (sdk f_7004050080), with the path the game opens: during a race of an added cup's course, its
// course music (the sound system's "content://Audio/Resource/Stream/pBGM_<course>_N.bfstm", and _F for the last lap)
// is the course folder's own, <folder>_N.bfstm / _F.bfstm in the overlay's Audio/Resource/Stream, when it is there;
// any other path, or no such file, unchanged. (The overlay is in the RomFS index from the start; the guest's RomFS
// reads the file with its own size.)
#define MK8_STREAM_DIR "content://Audio/Resource/Stream/"

// nn::fs::OpenFile also opens shared objects. Never shadow the stock path in the RomFS index.
static uint64_t course_resource(const char *folder, const char *p) {
    const char *rel = p + sizeof "content:/" - 1;
    if (*rel == '/') ++rel;
    const char *icon = "UI/cmn/race/ym_CupIcon";
    if (!strncmp(rel, icon, strlen(icon)) && strstr(rel, "_130x130^h.bntx")) rel = "cup.bntx";
    else if (strncmp(rel, "MapObj/", 7) && strncmp(rel, "RaceCommon/Item/", 16)) return (uint64_t)(uintptr_t)p;
    const char *overlay = getenv("MK8_ROMFS_OVERLAY");
    if (!overlay || !getenv("MK8_CUSTOM_TRACKS") || strstr(rel, "..") || strpbrk(rel, "\\:"))
        return (uint64_t)(uintptr_t)p;
    static _Thread_local char out[320];
    char file[1400];
    struct stat st;
    int n = snprintf(out, sizeof out, "content:/CourseAssets/%s/%s", folder, rel);
    if (n < 0 || (size_t)n >= sizeof out) return (uint64_t)(uintptr_t)p;
    n = snprintf(file, sizeof file, "%s/%s", overlay, out + sizeof "content:/" - 1);
    if (n < 0 || (size_t)n >= sizeof file || mk8_romfs_stat(file, &st) || !S_ISREG(st.st_mode))
        return (uint64_t)(uintptr_t)p;
    LOG("[mk8:cups] %s -> CourseAssets/%s\n", rel, folder);
    return (uint64_t)(uintptr_t)out;
}

uint64_t mk8_stream_path(uint64_t path) {
    const char *folder = g_race_folder, *p = (const char *)(uintptr_t)path;
    if (!folder || !p) return path;
    size_t n = strnlen(p, 256), dir = sizeof MK8_STREAM_DIR - 1;
    if (n >= 256) return path;
    if (strncmp(p, MK8_STREAM_DIR, dir))
        return !strncmp(p, "content:/", 9) ? course_resource(folder, p) : path;
    if (n < dir + 5 + 8 || strncmp(p + dir, "pBGM_", 5)) return path;
    const char *tail = p + n - 8;  // "_N.bfstm" or "_F.bfstm"
    if (strcmp(tail, "_N.bfstm") && strcmp(tail, "_F.bfstm")) return path;
    static _Thread_local char out[2][128];
    char *buf = out[tail[1] == 'F'];
    const char *overlay = getenv("MK8_ROMFS_OVERLAY");
    char host[1100];
    struct stat st;
    if (!overlay || snprintf(host, sizeof host, "%s/Audio/Resource/Stream/%s%s", overlay, folder, tail) >= (int)sizeof host
        || mk8_romfs_stat(host, &st) || !S_ISREG(st.st_mode))
        return path;
    snprintf(buf, sizeof out[0], "%s%s%s", MK8_STREAM_DIR, folder, tail);
    static _Thread_local const char *logged[2];
    if (logged[tail[1] == 'F'] != folder) {
        logged[tail[1] == 'F'] = folder;
        LOG("[mk8:cups] música %s -> %s\n", p + dir, buf + dir);
    }
    return (uint64_t)(uintptr_t)buf;
}

// ---- the course pictures (UI/cmn/menu/ym_CoursePict_<suffix>^u.bntx). f_7000418ed0(names, &record, load) builds the
// file name from a course ID (the suffix: names + 0x80, index ID + 1): with load = 1 it loads the picture (the menu
// loads every course's at once, f_7000418e3c: IDs 16-63, 67-122 and -1, Random), with 0 it finds the loaded one to
// show (given a copy of the course ID). The runtime adds the added courses' own pictures, <folder>_00, those the
// overlay has: the menu loads them after its own under IDs from 123 on, and the screens that show an added course
// ask for its picture's ID instead (the cup panel by the record it shows, the time trial screen by the chosen cup).
#define MK8_PICTURE_FIRST 0x7b
static int g_pictures = -1;
static uint64_t g_picture_bytes;
static int16_t g_picture_course[MK8_PICTURES_MAX];  // race slots, then arenas in ID order
static char g_picture_names[MK8_PICTURES_MAX][MK8_FOLDER_MAX + 4];

static void pictures_find(void) {
    const char *overlay = getenv("MK8_ROMFS_OVERLAY");
    char host[1200];
    struct stat st;
    g_pictures = 0;
    for (int i = 0; overlay && i < MK8_PICTURES_MAX; ++i) {
        const char *folder = i < MK8_RACE_SLOTS ? g_folders[i / 4][i % 4] : g_arena_folders[i - MK8_RACE_SLOTS];
        if (!*folder || snprintf(host, sizeof host, "%s/UI/cmn/menu/ym_CoursePict_%s_00^u.bntx", overlay, folder)
                >= (int)sizeof host || mk8_romfs_stat(host, &st) || !S_ISREG(st.st_mode))
            continue;
        if (st.st_size <= 0 || st.st_size > 384 * 1024) continue;
        g_picture_bytes += ((uint64_t)st.st_size + 0xfff) & ~0xfffull;
        g_picture_course[g_pictures] = (int16_t)i;
        snprintf(g_picture_names[g_pictures], sizeof g_picture_names[0], "%s_00", folder);
        g_pictures++;
    }
    if (g_pictures) LOG("[mk8:cups] %d imagem(ns) de pista acrescentada(s)\n", g_pictures);
}

// From the menu's picture loading, after the game's own: how many more to load (IDs MK8_PICTURE_FIRST on).
int64_t mk8_course_pictures(void) {
    if (g_pictures < 0) pictures_find();
    return g_pictures;
}

// TaskHeap and UIHeap_Root are allocated before the cup builder. Cache the same
// image list for both parents and MenuSub. The builder still verifies all IDs.
uint64_t mk8_course_picture_heap(void) {
    if (!getenv("MK8_CUSTOM_TRACKS") || !cups_enabled()) return 0;
    if (g_pictures < 0 && !g_cups_object) extra_cups(NULL);
    mk8_course_pictures();
    return g_picture_bytes;
}

static uint64_t menu_bytes(const char *root) {
    char path[4096];
    struct stat st;
    if (!root || !*root || snprintf(path, sizeof path, "%s/UI/cmn/menu.sarc", root) >= (int)sizeof path ||
        mk8_romfs_stat(path, &st) || !S_ISREG(st.st_mode) || st.st_size <= 0) return 0;
    return (uint64_t)st.st_size;
}

// UIHeap_Menu holds the expanded cup icons while the 5-8 player pages are built.
uint64_t mk8_course_menu_heap(void) {
    if (!getenv("MK8_CUSTOM_TRACKS") || !cups_enabled()) return 0;
    uint64_t size = menu_bytes(getenv("MK8_ROMFS_OVERLAY"));
    uint64_t base = menu_bytes(getenv("MK8_SETTINGS_ROMFS"));
    if (size <= base) return 0;
    uint64_t extra = size - base;
    if (extra > 64 * 1024 * 1024) FATAL("[mk8:cups] unexpected menu archive growth\n");
    return (extra + 0xfff) & ~0xfffull;
}

static int picture_of(int course) {  // (cup * 4 + slot -> the picture's index, -1 without one)
    for (int k = 0; k < g_pictures; k++)
        if (g_picture_course[k] == course) return k;
    return -1;
}

uint64_t mk8_course_picture_id(uint64_t id);

// The menu passes a picture ID (0 find, 1 load). The race roster (2) passes the winning course number.
uint64_t mk8_course_picture(uint64_t course, uint64_t load, uint64_t name) {
    if (load == 2 && !g_ctgp_vote && !g_internet) return name;
    if (g_pictures < 0) pictures_find();
    if (g_pictures <= 0 || !course) return name;
    uint32_t id;
    memcpy(&id, (const void *)(uintptr_t)course, 4);
    if (load == 2) id = (uint32_t)mk8_course_picture_id(id);
    if (id >= MK8_PICTURE_FIRST && id < (uint32_t)(MK8_PICTURE_FIRST + g_pictures)) {
        static uint8_t logged[MK8_PICTURES_MAX][2];
        if (!logged[id - MK8_PICTURE_FIRST][load & 1]++)
            LOG("[mk8:cups] imagem %u (%s): %s\n", id, (load & 1) ? "carregar" : "achar", g_picture_names[id - MK8_PICTURE_FIRST]);
        return (uint64_t)(uintptr_t)g_picture_names[id - MK8_PICTURE_FIRST];
    }
    return name;
}

// The cup panel (f_700043c2e8: panel, record): at its entry the record it is set to; where it asks for the picture,
// the added picture's ID when that record is an added cup's course that has one.
static struct { uint64_t panel; int32_t picture; } g_panels[16];

void mk8_panel_record(uint64_t panel, uint64_t record) {
    if (g_pictures < 0) pictures_find();
    int32_t picture = -1;
    uint64_t at = record - (uintptr_t)(g_cups + MK8_CUPS_ORIGINAL * MK8_CUP_BYTES);
    uint64_t battle = record - (uintptr_t)g_arenas;
    if (at < (uint64_t)g_cups_added * MK8_CUP_BYTES && at % 16 == 0 && at % MK8_CUP_BYTES < 64)
        picture = picture_of((int)(at / MK8_CUP_BYTES) * 4 + (int)(at % MK8_CUP_BYTES) / 16);
    else if (battle < (uint64_t)g_arena_pages * MK8_CUP_BYTES && battle % 16 == 0) {
        uint32_t id;
        memcpy(&id, (const void *)(uintptr_t)record, 4);
        picture = picture_of(MK8_RACE_SLOTS + (int)(battle / MK8_CUP_BYTES) * 8 + (int)id - MK8_ARENA_FIRST);
    }
    if (picture >= 0) picture += MK8_PICTURE_FIRST;
    int free = -1;
    for (int i = 0; i < 16; i++) {
        if (g_panels[i].panel == panel) {
            g_panels[i].picture = picture;
            return;
        }
        if (!g_panels[i].panel && free < 0) free = i;
    }
    if (picture < 0) return;
    if (free < 0) free = (int)((panel >> 4) & 15);
    g_panels[free].panel = panel;
    g_panels[free].picture = picture;
}

uint64_t mk8_panel_picture(uint64_t panel, uint64_t id) {
    for (int i = 0; i < 16; i++)
        if (g_panels[i].panel == panel) return g_panels[i].picture >= 0 ? (uint64_t)g_panels[i].picture : id;
    return id;
}

// The time trial screen (f_7000446068) asks for the picture of the race's course: the added course's own when the
// chosen cup is added and has it.
uint64_t mk8_course_picture_id(uint64_t id) {
    if (g_pictures < 0) pictures_find();
    int cup = g_cups_selected - MK8_CUPS_ORIGINAL;
    for (int s = 0; s < 4 && cup >= 0 && cup < g_cups_added; s++)
        if (same_course(cup, s, (uint32_t)id)) {
            int k = picture_of(cup * 4 + s);
            return k >= 0 ? (uint64_t)(MK8_PICTURE_FIRST + k) : id;
        }
    return id;
}

uint64_t mk8_ballot_picture(uint64_t voter, uint64_t id) {
    if (!g_card_tag) return id;
    int slot = ballot_slot(g_cards, (const void *)(uintptr_t)voter, id, g_card_tag);
    int picture = slot < 0 ? -1 : picture_of(slot);
    return picture < 0 ? id : (uint64_t)(MK8_PICTURE_FIRST + picture);
}

// The menu's texture manager (f_7000405f74 makes it with room for 150 textures: the game's 105 course pictures and
// the rest of the menu's) gets room for the added courses' pictures as well: with 150, CTGP Deluxe's last 16 did not
// fit and the panel kept showing the ones before (traced 16/11/2026: its count reached 150 of 150).
int64_t mk8_course_picture_places(void) {
    const char *spec = getenv("MK8_CUPS_EXTRA");
    int64_t colons = 0;
    if (!cups_enabled()) return 0;
    for (const char *p = spec; p && *p; p++) colons += *p == ':';
    int64_t courses = colons / 2;  // (two ':' per course)
    return (courses > MK8_RACE_SLOTS ? MK8_RACE_SLOTS : courses) + 8 * g_arena_pages;
}
