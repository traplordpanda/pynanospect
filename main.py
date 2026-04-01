import os
import sys
import time
import json
import typer
from dataclasses import dataclass
from typing import Optional

from controller.injector import inject_dll
from controller.client import PipeClient

app = typer.Typer(help="Project WIB Controller CLI")

@dataclass
class GlobalState:
    pid: Optional[int] = None
    dll_path: str = ""

def check_pipe_exists(pipe_name=r"\\.\pipe\WIB_Internal") -> bool:
    try:
        import win32file
        import pywintypes
        try:
            win32file.WaitNamedPipe(pipe_name, 10)
            return True
        except pywintypes.error as e:
            if e.winerror == 2: # ERROR_FILE_NOT_FOUND
                return False
            return True # Exists but maybe busy
    except Exception:
        return False

@app.callback()
def main_callback(
    ctx: typer.Context,
    pid: Optional[int] = typer.Option(None, "-p", "--pid", help="Target Process ID for injection or commands"),
    dll: Optional[str] = typer.Option(None, "--dll", help="Path to wib_agent.dll")
):
    """
    Project WIB Controller
    """
    if not dll:
        dll = os.path.abspath(os.path.join(os.path.dirname(__file__), "build", "dev-win64", "Debug", "wib_agent.dll"))
    
    ctx.obj = GlobalState(pid=pid, dll_path=dll)

@app.command()
def inject(ctx: typer.Context):
    """
    Inject the WIB agent DLL into the target process.
    """
    state: GlobalState = ctx.obj
    
    if not state.pid:
        typer.secho("[-] Error: --pid is required for injection", fg=typer.colors.RED)
        raise typer.Exit(code=1)
        
    if not os.path.exists(state.dll_path):
        typer.secho(f"[-] Cannot find DLL at {state.dll_path}", fg=typer.colors.RED)
        typer.secho("    Please compile the project first using CMake, or provide --dll.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
        
    typer.echo("[*] Checking if pipe already exists...")
    if check_pipe_exists():
        typer.secho("[!] Pipe already exists. The DLL might already be injected.", fg=typer.colors.YELLOW)
        return
        
    typer.echo(f"[*] Injecting into PID {state.pid}...")
    if not inject_dll(state.pid, state.dll_path):
        typer.secho("[-] Injection failed.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
        
    typer.secho("[+] Injection successful.", fg=typer.colors.GREEN)

@app.command()
def command(
    ctx: typer.Context, 
    cmd: str = typer.Argument(..., help="JSON command to send to the injected DLL (e.g., process_name)")
):
    """
    Send a command to the injected target via Named Pipe.
    """
    typer.echo("[*] Attempting to connect to Pipe...")
    client = PipeClient()
    if not client.connect(timeout=5):
        typer.secho("[-] Failed to connect to pipe. Is the DLL injected?", fg=typer.colors.RED)
        raise typer.Exit(code=1)
        
    typer.secho("[+] Connected to WIB_Internal pipe.", fg=typer.colors.GREEN)
    typer.echo(f"[*] Sending '{cmd}' command...")
    
    if client.send_json_command(cmd):
        response = client.receive_json_response()
        typer.secho("[+] Received Response:", fg=typer.colors.GREEN)
        print(json.dumps(response, indent=2))
    else:
        typer.secho(f"[-] Failed to send {cmd} command", fg=typer.colors.RED)
        raise typer.Exit(code=1)
        
    client.close()

if __name__ == "__main__":
    app()
