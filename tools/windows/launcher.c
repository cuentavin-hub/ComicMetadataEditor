// Windows x64 GUI entry point for the portable build. Resolve files beside this
// executable even when started from a shortcut or a different working directory.
#define _UNICODE
#include <windows.h>
#include <wchar.h>
#include <strsafe.h>

static int error_box(const wchar_t *message) {
    MessageBoxW(NULL, message, L"Comic Metadata Editor", MB_ICONERROR | MB_OK);
    return 1;
}

int WINAPI wWinMain(HINSTANCE current, HINSTANCE previous, PWSTR args, int show) {
    static wchar_t folder[32768], python[32768], command[32768];
    const DWORD size = ARRAYSIZE(folder);
    const DWORD length = GetModuleFileNameW(NULL, folder, size);
    if (!length || length >= size) return error_box(L"Error de ruta / Path error");
    wchar_t *slash = wcsrchr(folder, L'\\');
    if (!slash) return error_box(L"Error de ruta / Path error");
    *slash = L'\0';
    if (FAILED(StringCchCatW(folder, size, L"\\_runtime")) ||
        FAILED(StringCchPrintfW(python, size, L"%ls\\pythonw.exe", folder)) ||
        FAILED(StringCchPrintfW(command, size, L"\"%ls\" -I -B \"%ls\\start.pyw\"", python, folder)))
        return error_box(L"Ruta demasiado larga / Path too long");
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION process = {0};
    if (!CreateProcessW(python, command, NULL, NULL, FALSE, 0, NULL, folder, &startup, &process))
        return error_box(L"Extrae el ZIP completo y conserva la carpeta _runtime junto al programa.\n"
                         L"Extract the entire ZIP and keep the _runtime folder next to the program.");
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(process.hProcess, &code);
    CloseHandle(process.hProcess);
    return (int)code;
}
