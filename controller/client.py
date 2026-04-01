import time
import win32file
import win32pipe
import pywintypes

class PipeClient:
    def __init__(self, pipe_name=r"\\.\pipe\WIB_Internal"):
        self.pipe_name = pipe_name
        self.handle = None

    def connect(self, timeout=5) -> bool:
        start = time.time()
        while time.time() - start < timeout:
            try:
                self.handle = win32file.CreateFile(
                    self.pipe_name,
                    win32file.GENERIC_READ | win32file.GENERIC_WRITE,
                    0,
                    None,
                    win32file.OPEN_EXISTING,
                    0,
                    None
                )
                if self.handle:
                    win32pipe.SetNamedPipeHandleState(
                        self.handle,
                        win32pipe.PIPE_READMODE_MESSAGE,
                        None,
                        None
                    )
                    return True
            except pywintypes.error as e:
                # Typically ERROR_FILE_NOT_FOUND (2) or ERROR_PIPE_BUSY (231)
                pass
            time.sleep(0.1)
        print(f"[-] Timed out waiting for pipe: {self.pipe_name}")
        return False

    def send_command(self, cmd: str) -> bool:
        if not self.handle:
            return False
        try:
            win32file.WriteFile(self.handle, cmd.encode('utf-8'))
            return True
        except pywintypes.error as e:
            print(f"[-] Send failed: {e}")
            return False

    def receive_response(self) -> str:
        if not self.handle:
            return ""
        try:
            result, data = win32file.ReadFile(self.handle, 1024)
            if result == 0:
                return data.decode('utf-8')
        except pywintypes.error as e:
            print(f"[-] Read failed: {e}")
        return ""

    def send_json_command(self, cmd: str, options: list = None) -> bool:
        if options is None:
            options = []
        import json
        payload = json.dumps({"command": cmd, "options": options})
        return self.send_command(payload)

    def receive_json_response(self) -> dict:
        import json
        resp = self.receive_response()
        if not resp:
            return {}
        try:
            return json.loads(resp)
        except json.JSONDecodeError as e:
            print(f"[-] JSON decode failed: {e}")
            return {}

    def close(self):
        if self.handle:
            win32file.CloseHandle(self.handle)
            self.handle = None
