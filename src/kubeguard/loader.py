from pathlib import Path
import yaml


def load_docs(path):
    with open(path) as f:
        return [doc for doc in yaml.safe_load_all(f) if doc]


def find_yaml_files(root):
    root = Path(root)
    if not root.exists():
        raise FileNotFoundError(f"Path does not exist: {root}")
    if root.is_file():
        return [root]
    return sorted(list(root.rglob("*.yaml")) + list(root.rglob("*.yml")))


def load_all(root):
    results = []
    errors = []
    for file in find_yaml_files(root):
        try:
            docs = load_docs(file)
        except yaml.YAMLError as e:
            errors.append((str(file), str(e)))
            continue
        for doc in docs:
            results.append((str(file), doc))
    return results, errors