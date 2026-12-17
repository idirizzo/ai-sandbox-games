try: rel = Path(root).resolve().relative_to(BASE_DIR.resolve()).as_posix()
except ValueError: rel = str(Path(root))
