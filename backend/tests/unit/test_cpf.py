import pytest

from src.domain.exceptions import InvalidCpfError
from src.domain.value_objects import Cpf


@pytest.mark.parametrize("raw", ["529.982.247-25", "52998224725", " 529 982 247 25 "])
def test_accepts_valid_cpf_with_or_without_mask(raw):
    cpf = Cpf(raw)

    assert cpf.value == "52998224725"
    assert cpf.formatted == "529.982.247-25"


@pytest.mark.parametrize("raw", ["52998224724", "111.111.111-11", "123", "", "abcdefghijk"])
def test_rejects_invalid_cpf(raw):
    with pytest.raises(InvalidCpfError):
        Cpf(raw)
