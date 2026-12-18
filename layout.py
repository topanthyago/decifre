"""Perfis compartilhados pelo reconhecedor, pelas prévias e pelo controlador MIDI."""

import argparse
import json
import os
import string
import sys
import tempfile
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent / "layouts/qwerty.json"
CONFIG = Path.home() / ".config/decifre/layout.json"
LENGTHS = (10, 9, 7)


def validate(profile):
    if not isinstance(profile, dict) or set(profile) != {
        "nome",
        "letras",
        "simbolos",
        "dj",
    }:
        raise ValueError("Use os quatro campos nome, letras, simbolos e dj.")
    name = profile["nome"]
    if (
        not isinstance(name, str)
        or not name.strip()
        or len(name) > 60
        or not name.isprintable()
    ):
        raise ValueError("O nome deve conter de 1 a 60 caracteres legíveis.")
    for field in ("letras", "simbolos"):
        rows = profile[field]
        if (
            not isinstance(rows, list)
            or len(rows) != 3
            or not all(
                isinstance(row, str)
                and len(row) == n
                and all("!" <= ch <= "~" for ch in row)
                for n, row in zip(LENGTHS, rows)
            )
        ):
            raise ValueError(
                f"{field} exige 3 linhas de 10, 9 e 7 caracteres ASCII visíveis."
            )
    if sorted("".join(profile["letras"])) != list(string.ascii_lowercase):
        raise ValueError("Use cada letra de a até z em minúsculas uma única vez.")
    dj = profile["dj"]
    if not isinstance(dj, str) or sorted(dj) != list("12345678LS"):
        raise ValueError("Em dj, use cada dígito de 1 a 8, S e L uma única vez.")
    return profile


def read(path):
    with path.open("rb") as stream:
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ValueError("O arquivo deve ter até 16 KiB.")
    return validate(json.loads(raw.decode("utf-8-sig")))


def active():
    path = Path(os.environ.get("DECIFRE_LAYOUT", CONFIG))
    try:
        return read(path)
    except FileNotFoundError:
        if path != CONFIG:
            print(f"Layout não encontrado em {path}. Usando QWERTY.", file=sys.stderr)
    except (OSError, ValueError) as exc:
        print(f"Layout inválido em {path} ({exc}). Usando QWERTY.", file=sys.stderr)
    return read(DEFAULT)


def install(profile, target):
    validate(profile)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", dir=target.parent, encoding="utf-8", delete=False
    ) as out:
        temp = Path(out.name)
        json.dump(profile, out, ensure_ascii=False, indent=2)
        out.write("\n")
    try:
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("acao", choices=["validar", "ativar"])
    parser.add_argument("arquivo", type=Path)
    args = parser.parse_args()
    try:
        data = read(args.arquivo)
        if args.acao == "ativar":
            install(data, CONFIG)
            print(
                f"Layout salvo em {CONFIG}. Reabra o editor ou reinicie o serviço para aplicar."
            )
        else:
            print(f"Layout válido · {data['nome']}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
else:
    PROFILE = active()
