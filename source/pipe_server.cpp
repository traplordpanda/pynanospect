#include "pipe_server.hpp"

#include <array>
#include <chrono>
#include <format>
#include <glaze/glaze.hpp>
#include <thread>

namespace wib {

PipeServer::PipeServer() : m_running(true) {}

auto PipeServer::run_loop(this PipeServer& self) -> void {
    while (self.m_running) {
        if (!self.initialize_pipe()) {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
            continue;
        }

        if (self.wait_for_client()) {
            // Client connected, process until disconnect or error
            while (self.m_running) {
                if (auto const result = self.process_messages(); !result) {
                    break;
                }
            }
        }

        // Re-create pipe after disconnect by dropping the old handle wrapper
        self.m_pipe_handle.reset();
    }
}

auto PipeServer::initialize_pipe(this PipeServer& self) -> std::expected<void, PipeError> {
    auto const handle =
        CreateNamedPipeA("\\\\.\\pipe\\WIB_Internal", PIPE_ACCESS_DUPLEX,
                         PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_WAIT, 1, 4096, 4096, 0, nullptr);

    if (handle == INVALID_HANDLE_VALUE) {
        return std::unexpected(PipeError::CreationFailure);
    }

    self.m_pipe_handle = std::make_unique<HandleWrapper>(handle);
    return {};
}

auto PipeServer::wait_for_client(this PipeServer& self) -> std::expected<void, PipeError> {
    auto const result = ConnectNamedPipe(self.m_pipe_handle->get(), nullptr);
    if (result != 0) {
        return {};
    }

    auto const err = GetLastError();
    if (err == ERROR_PIPE_CONNECTED) {
        return {};
    }

    return std::unexpected(PipeError::ConnectionFailure);
}

auto PipeServer::process_messages(this PipeServer& self) -> std::expected<void, PipeError> {
    auto bytes_avail = DWORD{0};
    if (PeekNamedPipe(self.m_pipe_handle->get(), nullptr, 0, nullptr, &bytes_avail, nullptr) == 0) {
        if (GetLastError() == ERROR_BROKEN_PIPE) {
            return std::unexpected(PipeError::ClientDisconnected);
        }
        return std::unexpected(PipeError::ReadFailure);
    }

    if (bytes_avail == 0) {
        // Yield thread slightly for a non-blocking tight loop
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
        return {}; // No message, but not an error
    }

    auto buffer = std::array<char, 1024>{};
    auto bytes_read = DWORD{0};

    auto const success =
        ReadFile(self.m_pipe_handle->get(), buffer.data(), static_cast<DWORD>(buffer.size() - 1), &bytes_read, nullptr);

    if (success == 0 || bytes_read == 0) {
        if (GetLastError() == ERROR_BROKEN_PIPE) {
            return std::unexpected(PipeError::ClientDisconnected);
        }
        return std::unexpected(PipeError::ReadFailure);
    }

    buffer[bytes_read] = '\0';
    auto const msg = std::string_view(buffer.data(), bytes_read);

    CommandRequest request{};
    auto const parse_error = glz::read_json(request, msg);

    if (parse_error) {
        CommandResponse err_resp{"error", "Invalid JSON or schema"};
        return self.send_response(glz::write_json(err_resp).value_or("{}"));
    }

    if (request.command == "Ping") {
        auto const pid = GetCurrentProcessId();
        CommandResponse resp{"success", std::format("Pong: {}", pid)};
        return self.send_response(glz::write_json(resp).value_or("{}"));
    } else if (request.command == "process_name") {
        auto path_buffer = std::array<char, MAX_PATH>{};
        GetModuleFileNameA(nullptr, path_buffer.data(), static_cast<DWORD>(path_buffer.size()));

        auto const path_view = std::string_view(path_buffer.data());
        auto const last_slash = path_view.find_last_of("\\/");
        auto const process_name = last_slash == std::string_view::npos ? path_view : path_view.substr(last_slash + 1);

        CommandResponse resp{"success", std::string(process_name)};
        return self.send_response(glz::write_json(resp).value_or("{}"));
    }

    CommandResponse unk_resp{"error", "Unknown command"};
    return self.send_response(glz::write_json(unk_resp).value_or("{}"));
}

auto PipeServer::send_response(this PipeServer& self, std::string_view msg) -> std::expected<void, PipeError> {
    auto bytes_written = DWORD{0};
    auto const success =
        WriteFile(self.m_pipe_handle->get(), msg.data(), static_cast<DWORD>(msg.size()), &bytes_written, nullptr);

    if (success == 0 || bytes_written != msg.size()) {
        return std::unexpected(PipeError::WriteFailure);
    }

    return {};
}

} // namespace wib
