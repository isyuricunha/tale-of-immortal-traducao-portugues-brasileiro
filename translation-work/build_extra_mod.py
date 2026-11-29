"""Build the optional Windows ModCode localization package."""

import argparse
from collections import defaultdict
from contextlib import closing
import json
from pathlib import Path
import re
import subprocess
import tempfile
import zipfile

from native_mod import MOD_ID, native_text, unpack_resource
from toolkit import database, read_sources, table_rows, translation_state, validate_text


WORK = Path(__file__).resolve().parent
NAMESPACE = f"MOD_{MOD_ID}"


def read_records(name):
    records = [json.loads(line) for line in (WORK / "textos-adicionais" / name).read_text(
        encoding="utf-8"
    ).splitlines()]
    result = {record["id"]: record for record in records}
    if len(result) != len(records):
        raise ValueError(f"IDs duplicados em {name}")
    return result


def catalog():
    source = read_records("batch-0001.jsonl")
    translated = read_records("batch-0001.ptbr.jsonl")
    expected = {"patch-notes/1.2.112", "patch-notes/1.2.113", "tutorial/movement"}
    if source.keys() != translated.keys() or source.keys() != expected:
        raise ValueError("Inventário de traduções adicionais inválido")
    pairs = {}
    for key, record in source.items():
        localized = translated[key]
        original, replacement = record["source"]["en"], localized["ptbr"]
        if localized["revision"] != record["revision"]:
            raise ValueError(f"Revisão desatualizada: {key}")
        validate_text(original, replacement)
        pairs[key] = (original.rstrip("\n"), replacement.rstrip("\n"))
    def literal(value):
        return json.dumps(value, ensure_ascii=False)

    original, replacement = map(literal, pairs["tutorial/movement"])
    notes = [
        "new[] { " + ", ".join(map(literal, pairs[key])) + " }"
        for key in sorted(expected - {"tutorial/movement"})
    ]
    keyed, names = dlc_catalog()
    def dictionary(name, values):
        items = ",\n".join(
            "{ " + literal(key) + ", " + literal(value) + " }" for key, value in sorted(values.items())
        )
        return (
            f"internal static readonly System.Collections.Generic.Dictionary<string, string> {name} "
            "= new System.Collections.Generic.Dictionary<string, string>(System.StringComparer.Ordinal) {\n"
            + items + "\n};\n"
        )

    return (
        f"namespace {NAMESPACE} {{ internal static class ExtraCatalog {{\n"
        f"internal const string MovementSource = {original};\n"
        f"internal const string MovementTranslation = {replacement};\n"
        "internal static readonly string[][] Notes = { " + ", ".join(notes) + " };\n"
        + dictionary("DlcByKey", keyed) + dictionary("DlcNames", names) + "}}\n"
    )


def dlc_catalog():
    keys = re.compile(
        r"^(?:dlcBook_|uiDLC_|D_battleStore_|dlcSkillInfo_|"
        r"(?:skillNameS|skillDescS|prefixDescS|unlockDesc)\d+$|skill_tu$)"
    )
    keyed = {}
    names = defaultdict(set)
    with closing(database(WORK.parent)) as db:
        db.execute("BEGIN")
        _, approved, _ = translation_state(WORK.parent, db)
        for identity, row in table_rows("LocalText", read_sources(db)["LocalText"]):
            key = row["key"]
            if not keys.match(key) or identity not in approved:
                continue
            translated = native_text(approved[identity])
            keyed[key] = translated
            if key.startswith("skillNameS") or key in {
                "dlcBook_title", "D_battleStore_fanhuizhujiemian", "skill_tu",
            }:
                label = row["en"]
                if label and "\n" not in label:
                    names[label].add(translated)
    return keyed, {key: next(iter(values)) for key, values in names.items() if len(values) == 1}


def compile_mod(game, staging):
    sdks = subprocess.check_output(["dotnet", "--list-sdks"], text=True).splitlines()
    if not sdks or not (sdk := re.fullmatch(r"(\S+) \[(.+)\]", sdks[-1])):
        raise ValueError("SDK do .NET não encontrado")
    compiler = Path(sdk[2]) / sdk[1] / "Roslyn/bincore/csc.dll"
    loader = game / "MelonLoader"
    managed = loader / "Managed"
    references = [loader / "0Harmony.dll", loader / "MelonLoader.dll"] + [
        managed / name for name in (
            "mscorlib.dll", "Assembly-CSharp.dll", "Il2Cppmscorlib.dll",
            "UnityEngine.CoreModule.dll", "UnityEngine.UI.dll", "Unity.TextMeshPro.dll",
            "UnhollowerBaseLib.dll",
        )
    ]
    generated = staging / "ExtraCatalog.cs"
    generated.write_text(catalog(), encoding="utf-8")
    binary = staging / f"{NAMESPACE}.dll"
    subprocess.run(
        ["dotnet", str(compiler), "/nologo", "/noconfig", "/nostdlib", "/target:library",
         "/optimize+", "/deterministic+", f"/out:{binary}",
         *(f"/reference:{ref}" for ref in references),
         str(WORK / "ModCode/ModMain.cs"), str(WORK / "ModCode/ExtraText.cs"), str(generated)],
        check=True,
    )
    return binary


def build(game):
    local = WORK / "local"
    prefix = f"Mod_{MOD_ID}/"
    cache = prefix + "ModExportData.cache"
    target = local / "PTBR-Completo.zip"
    with tempfile.TemporaryDirectory(dir=local) as folder:
        staging = Path(folder)
        binary = compile_mod(game, staging)
        with zipfile.ZipFile(local / "PTBR.zip") as base, zipfile.ZipFile(
            staging / target.name, "w", zipfile.ZIP_DEFLATED
        ) as out:
            metadata = json.loads(unpack_resource(base.read(cache)))
            if metadata["projectData"]["soleID"] != MOD_ID or metadata["modNamespace"] is not None:
                raise ValueError("O ZIP base não contém o mod de dados esperado")
            for member in base.namelist():
                if member != cache and not (member.startswith(prefix + "ModExcel/") and member.endswith(".json")):
                    raise ValueError(f"Arquivo inesperado no ZIP base: {member}")
                out.writestr("ModExportData/" + member, base.read(member))
            out.write(binary, f"Mods/{binary.name}")
        with zipfile.ZipFile(staging / target.name) as out:
            if out.testzip() is not None:
                raise ValueError("Pacote corrompido")
        (staging / target.name).replace(target)
    print(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path, required=True)
    build(parser.parse_args().game_root)
