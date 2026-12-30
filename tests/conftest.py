def pytest_addoption(parser):
    parser.addoption(
        "--compile-only", action="store_true",
        help="Build valid programs with GCC and skip execution on restricted hosts.",
    )
