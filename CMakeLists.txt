cmake_minimum_required(VERSION 3.14)

include(cmake/prelude.cmake)

project(
    pynanospect
    VERSION 0.1.0
    DESCRIPTION "Python bindings for an injectable DLL using microsoft detours"
    HOMEPAGE_URL "https://example.com/"
    LANGUAGES CXX
)

include(cmake/project-is-top-level.cmake)
include(cmake/variables.cmake)

# ---- Declare library ----

add_library(
    wib_agent SHARED
    source/dllmain.cpp
    source/pipe_server.cpp
)

set_target_properties(
    wib_agent PROPERTIES
    CXX_VISIBILITY_PRESET hidden
    VISIBILITY_INLINES_HIDDEN YES
    VERSION "${PROJECT_VERSION}"
    SOVERSION "${PROJECT_VERSION_MAJOR}"
    OUTPUT_NAME wib_agent
)

target_include_directories(
    wib_agent PUBLIC
    "\$<BUILD_INTERFACE:${PROJECT_SOURCE_DIR}/source>"
)

target_compile_features(wib_agent PUBLIC cxx_std_23)

find_package(fmt CONFIG REQUIRED)
find_path(DETOURS_INCLUDE_DIRS "detours/detours.h")
find_library(DETOURS_LIBRARY detours REQUIRED)
find_package(glaze CONFIG REQUIRED)

target_include_directories(wib_agent PRIVATE ${DETOURS_INCLUDE_DIRS})
target_link_libraries(wib_agent PRIVATE fmt::fmt ${DETOURS_LIBRARY} glaze::glaze)

# ---- Install rules ----

# Disabled for POC

# ---- Developer mode ----

if(NOT pynanospect_DEVELOPER_MODE)
  return()
elseif(NOT PROJECT_IS_TOP_LEVEL)
  message(
      AUTHOR_WARNING
      "Developer mode is intended for developers of pynanospect"
  )
endif()

include(cmake/dev-mode.cmake)
