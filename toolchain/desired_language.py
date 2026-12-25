"""Expose selectable game languages and report the codes MK8 declares.

The 4.0.1 NACP declares Simplified and Traditional Chinese (application languages 14 and 13). The console reports those
through GetDesiredLanguage as zh-Hans / zh-Hant; zh-CN / zh-TW are the older system codes. The game compares the
desired code with the ones it builds itself, so a zh-CN reply fell back to English. The INI and settings_language()
keep zh-CN / zh-TW, which are saved values.

The 4.0.1 game also declares Latin American Spanish (USes) and European Portuguese (EUpt).
Their system and application codes already agree, so they only need to be selectable.
"""


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError('Game language boundary changed: ' + old[:80])
    return text.replace(old, new)


# Windows LANGIDs. The game and the variant result labels must select the same message archive.
WINDOWS_REGIONS = {
    0x040a: 'es', 0x0c0a: 'es',  # Spain, traditional and modern sort
    0x0404: 'zh-TW', 0x0c04: 'zh-TW', 0x1404: 'zh-TW', 0x7c04: 'zh-TW',  # TW, HK, MO, Hant
}
WINDOWS_PRIMARY = {
    0x04: 'zh-CN', 0x07: 'de', 0x0a: 'es-419', 0x0c: 'fr', 0x10: 'it',
    0x11: 'ja', 0x12: 'ko', 0x13: 'nl', 0x16: 'pt', 0x19: 'ru',
}


def windows_language():
    import ctypes
    lang = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0xffff
    return WINDOWS_REGIONS.get(lang, WINDOWS_PRIMARY.get(lang & 0x3ff, 'en-US'))


def cases(codes):
    return '\n'.join(f'    case {lang:#06x}: return "{code}";' for lang, code in codes.items())


AUTO = '''// LANG_AUTO: the host's own language (LANG=es_ES.UTF-8 -> es), en-US when it is none of the game's. Linux only:
// macOS / Windows apps get no locale variables from the system, so Auto is English there (pick one in settings).
static const char *host_language(void) {
#ifndef __linux__'''
HOST = f'''#ifdef _WIN32
#include <windows.h>
#endif

static const char *host_language(void) {{
#ifdef _WIN32
    const LANGID lang = GetUserDefaultUILanguage();
    switch (lang) {{
{cases(WINDOWS_REGIONS)}
    }}
    switch (PRIMARYLANGID(lang)) {{
{cases(WINDOWS_PRIMARY)}
    default: return "en-US";
    }}
#elif !defined(__linux__)'''


DESIRED = '''        snprintf(lang, sizeof lang, "%s", mk8_desired_language(settings_language()));'''
HELPER = '''// (toolchain/desired_language.py) The application languages behind the saved Chinese system codes.
static const char *mk8_desired_language(const char *system) {
    if (!strcmp(system, "zh-CN")) return "zh-Hans";
    if (!strcmp(system, "zh-TW")) return "zh-Hant";
    return system;
}

'''


def prepare(runtime):
    settings_header = runtime/'settings.h'
    header = settings_header.read_text(encoding='utf-8')
    header = replace(header, 'LANG_AUTO = 0, N_LANGUAGES = 12', 'LANG_AUTO = 0, N_LANGUAGES = 14')
    settings_header.write_text(header, encoding='utf-8')

    settings_source = runtime/'settings.c'
    settings = settings_source.read_text(encoding='utf-8')
    settings = replace(settings, AUTO, HOST)
    settings = replace(settings, '"zh-CN", "zh-TW"};', '"zh-CN", "zh-TW", "es-419", "pt"};')
    settings = replace(settings, '"English", "Spanish", "French"', '"English", "Spanish (Spain)", "French"')
    settings = replace(settings, '"Chinese (Traditional)"};', '"Chinese (Traditional)",\n'
                       '                                                   "Spanish (Latin America)", "Portuguese (Portugal)"};')
    settings = replace(settings, '{"fr", "fr"}, {"es", "es"}};', '{"fr", "fr"}, {"es", "es"}, {"pt", "pt"}};')
    settings_source.write_text(settings, encoding='utf-8')

    am = runtime/'services/am.c'
    text = am.read_text(encoding='utf-8')
    reply = '        snprintf(lang, sizeof lang, "%s", settings_language());'
    command = '    case 21: {  // GetDesiredLanguage'
    if text.count(command) != 1:
        raise ValueError('GetDesiredLanguage command changed upstream')
    start = text.index(command)
    if text.find(reply, start) != text.index(reply):
        raise ValueError('GetDesiredLanguage reply moved upstream')
    text = replace(text, reply, DESIRED)
    # The helper goes ahead of the command table that uses it, at file scope.
    table = 'static void application_functions(Service *s, IpcReq *req, IpcResp *resp) {'
    text = replace(text, table, HELPER + table)
    am.write_text(text, encoding='utf-8')
