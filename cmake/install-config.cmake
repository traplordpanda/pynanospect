set(pynanospect_FOUND YES)

include(CMakeFindDependencyMacro)
find_dependency(fmt)

if(pynanospect_FOUND)
  include("${CMAKE_CURRENT_LIST_DIR}/pynanospectTargets.cmake")
endif()
