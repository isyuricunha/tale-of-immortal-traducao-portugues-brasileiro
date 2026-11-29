"""Extract supplemental translation records from the game's IL2CPP string table."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys


METADATA = Path("guigubahuang_Data/il2cpp_data/Metadata/global-metadata.dat")
MAGIC = 0xFAB11BAF
TARGETS = {
    "patch-notes/1.2.112": "<size=25>【Version 1.2.112 Update Notes】</size>",
    "patch-notes/1.2.113": "<size=25>【Version 1.2.113 Update Notes】</size>",
    "tutorial/movement": "Press {battleMoveUp}{battleMoveDown}{battleMoveLeft}"
                         "{battleMoveRight} to move your character",
}
CHINESE_TITLES = {
    key: (
        f"<size=25>【{key.rsplit('/', 1)[1]} 版本更新内容】</size>".encode("utf-8"),
        f"<size=25>【{key.rsplit('/', 1)[1]} 版本更新內容】</size>".encode("utf-8"),
    )
    for key in TARGETS if key.startswith("patch-notes/")
}


def literals(raw):
    if len(raw) < 24:
        raise ValueError("Cabeçalho IL2CPP incompleto")
    magic, version, index, length, data, data_length = struct.unpack_from("<6I", raw)
    if magic != MAGIC or version != 27:
        raise ValueError(f"Formato IL2CPP incompatível: {magic:#x}, versão {version}")
    if index < 24 or length % 8 or index + length > data or data + data_length > len(raw):
        raise ValueError("Limites inválidos da tabela de strings IL2CPP")
    for offset in range(index, index + length, 8):
        size, position = struct.unpack_from("<II", raw, offset)
        if position + size > data_length:
            raise ValueError(f"String IL2CPP fora da tabela no offset {offset}")
        yield raw[data + position : data + position + size]


def records(raw):
    matches = {key: [] for key in TARGETS}
    context = {key: {} for key in CHINESE_TITLES}
    prefixes = tuple(value.encode("utf-8") for value in TARGETS.values())
    for literal in literals(raw):
        if literal.startswith(prefixes):
            for key, prefix in zip(TARGETS, prefixes):
                if literal.startswith(prefix):
                    matches[key].append(literal)
                    break
        for key, titles in CHINESE_TITLES.items():
            for language, prefix in zip(("ch", "tc"), titles):
                if literal.startswith(prefix):
                    if language in context[key]:
                        raise ValueError(f"Contexto {language} ambíguo para {key}")
                    context[key][language] = literal.decode("utf-8")
    for key, values in matches.items():
        if len(values) != 1:
            raise ValueError(f"Esperava uma ocorrência de {key}; encontrei {len(values)}")
    result = []
    for key, values in matches.items():
        source = {"en": values[0].decode("utf-8"), **context.get(key, {})}
        canonical = json.dumps(source, ensure_ascii=False, sort_keys=True).encode("utf-8")
        result.append({
            "id": key,
            "revision": hashlib.sha256(canonical).hexdigest(),
            "source": source,
            "ptbr": None,
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = records((args.game_root / METADATA).read_bytes())
    except (OSError, ValueError) as error:
        parser.exit(1, f"Erro: {error}\n")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    for row in result:
        print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
