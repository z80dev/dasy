"""Selecting vyper's formally verified pipeline (Venom IR at -O1) from Dasy.

vyper-hol proves compiler correctness for vyper's Venom `-O1` pipeline. These
tests pin down that a Dasy contract compiled through that pipeline is the same
program as the Vyper source `dasy2vyper` emits for it, so results established
for that source (e.g. with vyper-hol's contract checker) apply to the Dasy
contract's bytecode.
"""

from pathlib import Path

import pytest
from vyper.compiler.input_bundle import FileInput
from vyper.compiler.phases import CompilerData
from vyper.compiler.settings import OptimizationLevel, Settings, anchor_settings

import dasy
from dasy.exceptions import DasyParseError
from dasy.parser.parse import parse_src
from dasy.tools.dasy2vyper import emit_module_vyper

VENOM_O1 = Settings(experimental_codegen=True, optimize=OptimizationLevel.O1)

EXAMPLES = sorted(
    Path(__file__).resolve().parent.parent.joinpath("examples").glob("*.dasy")
)


def _strip_metadata(bytecode: bytes) -> bytes:
    # the CBOR metadata footer ends with its own length (including those two
    # bytes) and embeds a hash of the source text, which differs by language
    return bytecode[: -int.from_bytes(bytecode[-2:], "big")]


def _compile_vyper(vy_src: str, settings: Settings | None = None) -> CompilerData:
    path = Path("generated.vy")
    fi = FileInput(contents=vy_src, source_id=0, path=path, resolved_path=path)
    data = CompilerData(fi, settings=settings)
    # codegen reads the global settings anchor, as in dasy.compile
    with anchor_settings(data.settings):
        _ = data.bytecode
    return data


@pytest.mark.parametrize("path", EXAMPLES, ids=[p.name for p in EXAMPLES])
def test_examples_match_generated_vyper_under_venom_o1(path: Path):
    dasy_data = dasy.compile_file(str(path), settings=VENOM_O1)
    mod, _ = parse_src(path.read_text(), filepath=str(path))
    vy_data = _compile_vyper(emit_module_vyper(mod), VENOM_O1)
    assert dasy_data.bytecode_runtime == vy_data.bytecode_runtime
    assert _strip_metadata(dasy_data.bytecode) == _strip_metadata(vy_data.bytecode)


PIPELINE_SRC = """
(defvar total (public uint256))

(defn add [[x uint256]] uint256 :external
  (+= self/total x)
  self/total)
"""


def test_pipeline_pragmas_carry_through_dasy2vyper():
    src = "(pragma :optimize 1)\n(pragma :experimental-codegen)\n" + PIPELINE_SRC
    data = dasy.compile(src)
    assert data.settings.optimize == OptimizationLevel.O1
    assert data.settings.experimental_codegen is True
    via_settings = dasy.compile(PIPELINE_SRC, settings=VENOM_O1)
    assert data.bytecode_runtime == via_settings.bytecode_runtime

    # the emitted Vyper selects the same pipeline by itself, without settings
    mod, _ = parse_src(src)
    vy_data = _compile_vyper(emit_module_vyper(mod))
    assert vy_data.bytecode_runtime == data.bytecode_runtime


def test_explicit_settings_override_pragmas():
    src = '(pragma :evm-version "paris")\n' + PIPELINE_SRC
    data = dasy.compile(src, settings=Settings(evm_version="cancun"))
    assert data.settings.evm_version == "cancun"


def test_unknown_pragma_is_rejected():
    with pytest.raises(DasyParseError):
        dasy.compile("(pragma :venom)\n" + PIPELINE_SRC)
