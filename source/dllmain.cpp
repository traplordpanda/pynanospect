#include <windows.h>

#include "pipe_server.hpp"

// We use CreateThread directly to avoid Loader Lock issues
// that can sometimes occur when using the C++ standard library thread
// primitives inside DllMain.

static HANDLE g_server_thread = nullptr;

auto WINAPI ServerThreadRoutine(LPVOID lpParam) -> DWORD {
    try {
        auto server = wib::PipeServer{};
        server.run_loop();
    } catch (...) {
        // Suppress any escaping exceptions
    }
    return 0;
}

auto APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID lpReserved) -> BOOL {
    if (ul_reason_for_call == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hModule);

        // Spawn the named pipe server thread using Windows API
        g_server_thread = CreateThread(nullptr, 0, ServerThreadRoutine, nullptr, 0, nullptr);
    } else if (ul_reason_for_call == DLL_PROCESS_DETACH) {
        if (g_server_thread) {
            CloseHandle(g_server_thread);
        }
    }
    return TRUE;
}
