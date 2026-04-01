import ctypes
import os
from ctypes import wintypes

PROCESS_ALL_ACCESS = (0x000F0000 | 0x00100000 | 0x00000FFF)  # Could also just use simple flags
MEM_COMMIT = 0x1000
MEM_RESERVE = 0x2000
PAGE_READWRITE = 0x04

kernel32 = ctypes.windll.kernel32

def inject_dll(pid: int, dll_path: str) -> bool:
    if not os.path.exists(dll_path):
        print(f"[-] DLL not found: {dll_path}")
        return False
        
    dll_path_bytes = dll_path.encode('utf-8')
    dll_path_len = len(dll_path_bytes) + 1

    h_process = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
    if not h_process:
        print(f"[-] Failed to open process {pid}. Error: {ctypes.GetLastError()}")
        return False
        
    print(f"[+] Opened target process {pid}.")

    kernel32.VirtualAllocEx.restype = wintypes.LPVOID
    arg_address = kernel32.VirtualAllocEx(h_process, 0, dll_path_len, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)
    if not arg_address:
        print("[-] Failed to allocate memory in target process.")
        kernel32.CloseHandle(h_process)
        return False

    written = ctypes.c_size_t(0)
    kernel32.WriteProcessMemory.argtypes = [wintypes.HANDLE, wintypes.LPVOID, ctypes.c_char_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
    kernel32.WriteProcessMemory(h_process, arg_address, dll_path_bytes, dll_path_len, ctypes.byref(written))

    kernel32.GetModuleHandleW.restype = wintypes.HMODULE
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetProcAddress.restype = wintypes.LPVOID
    kernel32.GetProcAddress.argtypes = [wintypes.HMODULE, ctypes.c_char_p]
    kernel32.CreateRemoteThread.restype = wintypes.HANDLE
    kernel32.CreateRemoteThread.argtypes = [wintypes.HANDLE, wintypes.LPVOID, ctypes.c_size_t, wintypes.LPVOID, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]

    h_kernel32 = kernel32.GetModuleHandleW("kernel32.dll")
    h_loadlib = kernel32.GetProcAddress(h_kernel32, b"LoadLibraryA")

    thread_id = wintypes.DWORD()
    h_thread = kernel32.CreateRemoteThread(h_process, None, 0, h_loadlib, arg_address, 0, ctypes.byref(thread_id))
    if not h_thread:
        print("[-] Failed to create remote thread for LoadLibrary.")
        kernel32.VirtualFreeEx(h_process, arg_address, 0, 0x8000) # MEM_RELEASE
        kernel32.CloseHandle(h_process)
        return False

    kernel32.WaitForSingleObject(h_thread, 0xFFFFFFFF) # INFINITE

    exit_code = wintypes.DWORD()
    kernel32.GetExitCodeThread(h_thread, ctypes.byref(exit_code))
    
    kernel32.CloseHandle(h_thread)
    kernel32.CloseHandle(h_process)
    
    print(f"[+] Thread exited with code: {hex(exit_code.value)}")
    if exit_code.value == 0:
        print("[-] LoadLibraryA failed!")
        return False
        
    print(f"[+] Successfully injected {os.path.basename(dll_path)} into {pid}.")
    return True
