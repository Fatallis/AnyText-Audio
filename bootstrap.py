import os
import sys
import builtins
from pathlib import Path

# --- THE DEFINITIVE BOOTSTRAP ---

# 1. Determine safe home
user_home = str(Path.home())
if user_home == '/root' or not os.access(user_home, os.W_OK):
    user_home = os.path.expanduser("~")
    if user_home == '/root' or not os.access(user_home, os.W_OK):
        user_home = os.getcwd()

# Force Environment Variables
os.environ['HOME'] = user_home
os.environ['TTS_HOME'] = os.path.join(user_home, ".local", "share", "tts")
os.environ['HF_HOME'] = os.path.join(user_home, ".cache", "huggingface")
os.environ['TORCH_HOME'] = os.path.join(user_home, ".cache", "torch")
os.environ['XDG_CACHE_HOME'] = os.path.join(user_home, ".cache")

def redirect_path(path):
    if not isinstance(path, (str, Path)):
        return path
    s_path = str(path)
    if s_path.startswith('/root'):
        new_path = s_path.replace('/root', user_home, 1).replace('//', '/')
        return new_path
    return path

# 2. Monkeypatch core OS functions (Global & Persistent)
import os as _os
import os.path as _path

_orig_makedirs = _os.makedirs
def hooked_makedirs(name, mode=0o777, exist_ok=False):
    return _orig_makedirs(redirect_path(name), mode, exist_ok)
_os.makedirs = hooked_makedirs

_orig_exists = _path.exists
def hooked_exists(path):
    return _orig_exists(redirect_path(path))
_path.exists = hooked_exists

_orig_remove = _os.remove
def hooked_remove(path):
    return _orig_remove(redirect_path(path))
_os.remove = hooked_remove

_orig_open = builtins.open
def hooked_open(file, *args, **kwargs):
    if isinstance(file, (str, Path)):
        file = redirect_path(file)
    return _orig_open(file, *args, **kwargs)
builtins.open = hooked_open

# 3. Monkeypatch torch.load (Security + Path)
try:
    import torch
    _orig_torch_load = torch.load
    def hooked_torch_load(f, map_location=None, pickle_module=sys.modules.get('pickle'), **kwargs):
        kwargs['weights_only'] = False
        if isinstance(f, (str, Path)):
            f = redirect_path(f)
        return _orig_torch_load(f, map_location=map_location, pickle_module=pickle_module, **kwargs)
    torch.load = hooked_torch_load
except Exception: pass

# 4. Fix Coqui TTS generic paths
try:
    import TTS.utils.generic_utils as gu
    gu.get_user_data_dir = lambda app: Path(os.environ['TTS_HOME']).joinpath(app)
except Exception: pass

# 5. Fix Bark Specifics (URLs & Paths)
try:
    from TTS.tts.configs.bark_config import BarkConfig
    
    # Repair the broken Hugging Face URLs
    old_base = "https://huggingface.co/erogol/bark/tree/main/"
    new_base = "https://huggingface.co/erogol/bark/resolve/main/"
    
    BarkConfig.REMOTE_BASE_URL = new_base
    BarkConfig.CACHE_DIR = os.path.join(user_home, ".cache", "bark")
    BarkConfig.DEF_SPEAKER_DIR = os.path.join(user_home, ".local", "share", "tts", "bark_v0", "speakers")

    # Patch existing instances or future ones by hooking __post_init__
    _orig_post_init = BarkConfig.__post_init__
    def hooked_post_init(self):
        # Update base first
        if hasattr(self, 'REMOTE_BASE_URL') and "/tree/main/" in self.REMOTE_BASE_URL:
            self.REMOTE_BASE_URL = self.REMOTE_BASE_URL.replace("/tree/main/", "/resolve/main/")
        
        # Override cache before post_init computes local paths
        self.CACHE_DIR = BarkConfig.CACHE_DIR
        _orig_post_init(self)
        
        # Double check REMOTE_MODEL_PATHS
        for k in self.REMOTE_MODEL_PATHS:
            if "/tree/main/" in self.REMOTE_MODEL_PATHS[k]['path']:
                self.REMOTE_MODEL_PATHS[k]['path'] = self.REMOTE_MODEL_PATHS[k]['path'].replace("/tree/main/", "/resolve/main/")
        
        # Double check LOCAL_MODEL_PATHS
        for k in self.LOCAL_MODEL_PATHS:
            self.LOCAL_MODEL_PATHS[k] = redirect_path(self.LOCAL_MODEL_PATHS[k])

    BarkConfig.__post_init__ = hooked_post_init
    
    import TTS.tts.layers.bark.load_model as blm
    blm.CACHE_DIR = BarkConfig.CACHE_DIR
except Exception: pass

print(f"BOOTSTRAP COMPLETE: Redirecting /root to {user_home}")
