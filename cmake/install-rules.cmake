if(PROJECT_IS_TOP_LEVEL)
  set(
      CMAKE_INSTALL_INCLUDEDIR "include/pynanospect-${PROJECT_VERSION}"
      CACHE STRING ""
  )
  set_property(CACHE CMAKE_INSTALL_INCLUDEDIR PROPERTY TYPE PATH)
endif()

include(CMakePackageConfigHelpers)
include(GNUInstallDirs)

# find_package(<package>) call for consumers to find this project
# should match the name of variable set in the install-config.cmake script
set(package pynanospect)

install(
    DIRECTORY
    include/
    "${PROJECT_BINARY_DIR}/export/"
    DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}"
    COMPONENT pynanospect_Development
)

install(
    TARGETS pynanospect_pynanospect
    EXPORT pynanospectTargets
    RUNTIME #
    COMPONENT pynanospect_Runtime
    LIBRARY #
    COMPONENT pynanospect_Runtime
    NAMELINK_COMPONENT pynanospect_Development
    ARCHIVE #
    COMPONENT pynanospect_Development
    INCLUDES #
    DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}"
)

write_basic_package_version_file(
    "${package}ConfigVersion.cmake"
    COMPATIBILITY SameMajorVersion
)

# Allow package maintainers to freely override the path for the configs
set(
    pynanospect_INSTALL_CMAKEDIR "${CMAKE_INSTALL_LIBDIR}/cmake/${package}"
    CACHE STRING "CMake package config location relative to the install prefix"
)
set_property(CACHE pynanospect_INSTALL_CMAKEDIR PROPERTY TYPE PATH)
mark_as_advanced(pynanospect_INSTALL_CMAKEDIR)

install(
    FILES cmake/install-config.cmake
    DESTINATION "${pynanospect_INSTALL_CMAKEDIR}"
    RENAME "${package}Config.cmake"
    COMPONENT pynanospect_Development
)

install(
    FILES "${PROJECT_BINARY_DIR}/${package}ConfigVersion.cmake"
    DESTINATION "${pynanospect_INSTALL_CMAKEDIR}"
    COMPONENT pynanospect_Development
)

install(
    EXPORT pynanospectTargets
    NAMESPACE pynanospect::
    DESTINATION "${pynanospect_INSTALL_CMAKEDIR}"
    COMPONENT pynanospect_Development
)

if(PROJECT_IS_TOP_LEVEL)
  include(CPack)
endif()
