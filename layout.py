"""Manage keyboard and MIDI layouts."""

import argparse
import json
import os
import string
import sys
import tempfile
from pathlib import Path

from language import tr

DEFAULT = Path(__file__).resolve().parent / "layouts/qwerty.json"
CONFIG = Path.home() / ".config/decifre/layout.json"
LENGTHS = (10, 9, 7)


def validate(profile):
    # Accept previously exported Portuguese profiles without rewriting user files.
    if isinstance(profile, dict) and set(profile) == {
        "nome",
        "letras",
        "simbolos",
        "dj",
    }:
        profile = {
            "name": profile["nome"],
            "letters": profile["letras"],
            "symbols": profile["simbolos"],
            "dj": profile["dj"],
        }
    if not isinstance(profile, dict) or set(profile) != {
        "name",
        "letters",
        "symbols",
        "dj",
    }:
        raise ValueError(
            tr(
                "Use exactly four fields: name, letters, symbols and dj.",
                "Use os quatro campos name, letters, symbols e dj.",
            )
        )
    name = profile["name"]
    if (
        not isinstance(name, str)
        or not name.strip()
        or len(name) > 60
        or not name.isprintable()
    ):
        raise ValueError(
            tr(
                "Use 1 to 60 printable characters for the name.",
                "O nome deve conter de 1 a 60 caracteres legíveis.",
            )
        )
    for field in ("letters", "symbols"):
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
                tr(
                    f"{field} requires three rows of 10, 9 and 7 visible ASCII characters.",
                    f"{field} exige 3 linhas de 10, 9 e 7 caracteres ASCII visíveis.",
                )
            )
    if sorted("".join(profile["letters"])) != list(string.ascii_lowercase):
        raise ValueError(
            tr(
                "Use each lowercase letter from a to z exactly once.",
                "Use cada letra de a até z em minúsculas uma única vez.",
            )
        )
    dj = profile["dj"]
    if not isinstance(dj, str) or sorted(dj) != list("12345678LS"):
        raise ValueError(
            tr(
                "In dj, use each digit from 1 to 8, S and L exactly once.",
                "Em dj, use cada dígito de 1 a 8, S e L uma única vez.",
            )
        )
    return profile


def read(path):
    with path.open("rb") as stream:
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ValueError(
            tr("The file must be at most 16 KiB.", "O arquivo deve ter até 16 KiB.")
        )
    return validate(json.loads(raw.decode("utf-8-sig")))


def active():
    path = Path(os.environ.get("DECIFRE_LAYOUT", CONFIG))
    try:
        return read(path)
    except FileNotFoundError:
        if path != CONFIG:
            print(
                tr(
                    f"Layout not found at {path}. Using QWERTY.",
                    f"Layout não encontrado em {path}. Usando QWERTY.",
                ),
                file=sys.stderr,
            )
    except (OSError, ValueError) as exc:
        print(
            tr(
                f"Invalid layout at {path} ({exc}). Using QWERTY.",
                f"Layout inválido em {path} ({exc}). Usando QWERTY.",
            ),
            file=sys.stderr,
        )
    return read(DEFAULT)


def install(profile, target):
    profile = validate(profile)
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
    parser.add_argument("acao", choices=["validate", "activate", "validar", "ativar"])
    parser.add_argument("arquivo", type=Path, metavar="FILE")
    args = parser.parse_args()
    try:
        data = read(args.arquivo)
        if args.acao in ("activate", "ativar"):
            install(data, CONFIG)
            print(
                tr(
                    f"Layout saved to {CONFIG}. Reopen the editor or restart the service to apply it.",
                    f"Layout salvo em {CONFIG}. Reabra o editor ou reinicie o serviço para aplicar.",
                )
            )
        else:
            print(
                tr(f"Valid layout · {data['name']}", f"Layout válido · {data['name']}")
            )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
else:
    PROFILE = active()
