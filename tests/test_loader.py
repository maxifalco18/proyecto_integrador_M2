"""Checks of the loader that need no database."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import load_raw_data as loader  # noqa: E402


def test_missing_files_stop_the_load(tmp_path):
    with pytest.raises(FileNotFoundError, match="1.Usuarios.csv"):
        loader.load(connection=None, data_dir=tmp_path)


@pytest.mark.parametrize("encoding", ["utf-8", "latin-1"])
def test_password_column_is_dropped_in_any_encoding(tmp_path, encoding):
    path = tmp_path / "users.csv"
    path.write_text("UsuarioID,Nombre,Contraseña\n1,José,secret\n", encoding=encoding)
    df = loader.read_csv(path)
    assert list(df.columns) == ["usuarioid", "nombre"]
    assert df["nombre"][0] == "José"
