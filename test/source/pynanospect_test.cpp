#include <string>

#include "pynanospect/pynanospect.hpp"

#include <catch2/catch_test_macros.hpp>

TEST_CASE("Name is pynanospect", "[library]") {
    auto const exported = exported_class{};
    REQUIRE(std::string("pynanospect") == exported.name());
}
