"""Language preference shared by the service, editor and command line."""

import os
import sys
import tempfile
from pathlib import Path

CONFIG = Path.home() / ".config/decifre/language"
LANGUAGES = ("en", "pt-BR")


def current():
    value = os.environ.get("DECIFRE_LANG")
    if not value:
        try:
            value = CONFIG.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            return "en"
    return value if value in LANGUAGES else "en"


LANGUAGE = current()


def tr(english, portuguese):
    return portuguese if LANGUAGE == "pt-BR" else english


def save(value):
    if value not in LANGUAGES:
        raise ValueError(tr("Choose en or pt-BR.", "Escolha en ou pt-BR."))
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=CONFIG.parent, delete=False) as out:
        out.write(value + "\n")
    Path(out.name).replace(CONFIG)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(LANGUAGE)
    elif len(sys.argv) == 2:
        try:
            save(sys.argv[1])
            print(sys.argv[1])
        except (OSError, ValueError) as error:
            sys.exit(str(error))
    else:
        sys.exit("decifre --language [en|pt-BR]")
