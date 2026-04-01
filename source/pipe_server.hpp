#pragma once

#include <expected>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

#ifndef NOMINMAX
#    define NOMINMAX
#endif
#ifndef WIN32_LEAN_AND_MEAN
#    define WIN32_LEAN_AND_MEAN
#endif
#include <windows.h>

namespace wib {

struct CommandRequest {
    std::string command;
    std::vector<std::string> options;
};

struct CommandResponse {
    std::string status;
    std::string data;
};

enum class PipeError {
    CreationFailure,
    ConnectionFailure,
    ReadFailure,
    WriteFailure,
    InitializationFailure,
    ClientDisconnected
};

class HandleWrapper {
  public:
    explicit HandleWrapper(HANDLE h) : m_handle(h) {}

    ~HandleWrapper() {
        if (m_handle && m_handle != INVALID_HANDLE_VALUE) {
            CloseHandle(m_handle);
        }
    }

    auto get(this HandleWrapper const& self) -> HANDLE { return self.m_handle; }

    auto is_valid(this HandleWrapper const& self) -> bool { return self.m_handle != INVALID_HANDLE_VALUE; }

    HandleWrapper(HandleWrapper const&) = delete;
    auto operator=(HandleWrapper const&) -> HandleWrapper& = delete;

    HandleWrapper(HandleWrapper&& other) noexcept : m_handle(other.m_handle) { other.m_handle = INVALID_HANDLE_VALUE; }

    auto operator=(HandleWrapper&& other) noexcept -> HandleWrapper& {
        if (this != &other) {
            if (m_handle && m_handle != INVALID_HANDLE_VALUE) {
                CloseHandle(m_handle);
            }
            m_handle = other.m_handle;
            other.m_handle = INVALID_HANDLE_VALUE;
        }
        return *this;
    }

  private:
    HANDLE m_handle;
};

class PipeServer {
  public:
    PipeServer();
    ~PipeServer() = default;

    auto run_loop(this PipeServer& self) -> void;

  private:
    auto initialize_pipe(this PipeServer& self) -> std::expected<void, PipeError>;
    auto wait_for_client(this PipeServer& self) -> std::expected<void, PipeError>;
    auto process_messages(this PipeServer& self) -> std::expected<void, PipeError>;
    auto send_response(this PipeServer& self, std::string_view msg) -> std::expected<void, PipeError>;

    std::unique_ptr<HandleWrapper> m_pipe_handle;
    bool m_running;
};

} // namespace wib
