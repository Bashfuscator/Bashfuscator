"""
Tests for the `-l`/`--list` option output.

Verifies that `bashfuscator -l` prints the full mutator path (the
`longName` attribute) for every mutator and for every command
obfuscator stub. This guards issue #24 ("Print full mutator paths in
list option").
"""
import os
from subprocess import STDOUT, PIPE, Popen

from bashfuscator.core.engine.obfuscation_handler import ObfuscationHandler


obHandler = ObfuscationHandler()

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(REPO_ROOT, "bashfuscator", "bin", "bashfuscator")


def _capture_list_output():
    proc = Popen(
        ["python", SCRIPT, "-l"],
        stdout=PIPE,
        stderr=STDOUT,
        cwd=REPO_ROOT,
        universal_newlines=True,
    )
    stdout, _ = proc.communicate()
    return stdout


def test_mutator_paths_printed():
    output = _capture_list_output()

    expectedMutatorPaths = [
        mutator.longName
        for mutator in (
            obHandler.cmdObfuscators
            + obHandler.strObfuscators
            + obHandler.tokObfuscators
            + obHandler.encoders
            + obHandler.compressors
        )
    ]

    for path in expectedMutatorPaths:
        assert f"Path: {path}" in output, f"missing path line for mutator {path}"


def test_stub_paths_printed():
    output = _capture_list_output()

    for cmdOb in obHandler.cmdObfuscators:
        for stub in cmdOb.stubs:
            expected = f"Path: {cmdOb.longName}/{stub.longName}"
            assert expected in output, f"missing stub path line {expected}"
