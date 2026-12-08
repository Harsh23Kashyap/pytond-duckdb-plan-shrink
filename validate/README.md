# validate

Standard library only; imports nothing from src/ or scripts/.

- validate_results.py [out.json]: recomputes every count and geometric mean from the raw progress.jsonl files, checks hashes and rejects planted corruptions.
- compare_rerun.py: compares the clean rerun with the first run and writes results/rerun.json; refuses to overwrite it.
