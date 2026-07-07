#!/usr/bin/env python3
"""
Script per rinominare in massa i file di una cartella.

Uso base:
    python rinomina_bulk.py /percorso/cartella --prefisso "foto_" --dry-run
    python rinomina_bulk.py /percorso/cartella --prefisso "foto_"

Funzionalità:
- Aggiunge un prefisso e/o un suffisso al nome dei file
- Numerazione progressiva automatica (es. foto_001.jpg, foto_002.jpg...)
- Modalità --dry-run: mostra cosa farebbe SENZA rinominare davvero nulla
- Log delle operazioni salvato in rename_log.txt (utile per annullare a mano in caso di errore)
"""

import argparse
import os
from pathlib import Path
from datetime import datetime


def rinomina_file(cartella, prefisso="", suffisso="", estensioni=None, dry_run=True):
    cartella = Path(cartella)
    if not cartella.is_dir():
        print(f"Errore: '{cartella}' non è una cartella valida.")
        return

    file_list = sorted([f for f in cartella.iterdir() if f.is_file()])

    if estensioni:
        estensioni = [e.lower().lstrip(".") for e in estensioni]
        file_list = [f for f in file_list if f.suffix.lower().lstrip(".") in estensioni]

    if not file_list:
        print("Nessun file trovato con i criteri specificati.")
        return

    log_lines = []
    for i, file_path in enumerate(file_list, start=1):
        estensione = file_path.suffix
        nuovo_nome = f"{prefisso}{i:03d}{suffisso}{estensione}"
        nuovo_percorso = cartella / nuovo_nome

        # Evita di sovrascrivere file già esistenti con lo stesso nome
        if nuovo_percorso.exists() and nuovo_percorso != file_path:
            print(f"ATTENZIONE: '{nuovo_nome}' esiste già, salto '{file_path.name}'")
            continue

        azione = "SAREBBE rinominato" if dry_run else "Rinominato"
        print(f"{azione}: {file_path.name} -> {nuovo_nome}")
        log_lines.append(f"{file_path.name} -> {nuovo_nome}")

        if not dry_run:
            file_path.rename(nuovo_percorso)

    if not dry_run and log_lines:
        log_path = cartella / "rename_log.txt"
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"\n--- Rinomina eseguita il {datetime.now().isoformat()} ---\n")
            f.write("\n".join(log_lines) + "\n")
        print(f"\nLog salvato in: {log_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rinomina in massa i file di una cartella.")
    parser.add_argument("cartella", help="Percorso della cartella con i file da rinominare")
    parser.add_argument("--prefisso", default="", help="Prefisso da aggiungere al nome (es. 'foto_')")
    parser.add_argument("--suffisso", default="", help="Suffisso da aggiungere prima dell'estensione")
    parser.add_argument("--ext", nargs="*", default=None, help="Filtra solo alcune estensioni, es: --ext jpg png")
    parser.add_argument("--dry-run", action="store_true", help="Mostra le modifiche senza applicarle davvero")

    args = parser.parse_args()

    rinomina_file(
        cartella=args.cartella,
        prefisso=args.prefisso,
        suffisso=args.suffisso,
        estensioni=args.ext,
        dry_run=args.dry_run,
    )
