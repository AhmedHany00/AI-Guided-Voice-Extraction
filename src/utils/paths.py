import os
import yaml

def get_project_root():
    # Assuming this file is in src/utils/
    # D:\University\3rd Year\GP\GP_TSE\src\utils\paths.py -> D:\University\3rd Year\GP\GP_TSE
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load_config(config_path=None):
    if config_path is None:
        root = get_project_root()
        config_path = os.path.join(root, "config.yaml")
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config
