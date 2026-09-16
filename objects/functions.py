import os

# Chemin relatif
def relative_path(path: str):
    """ Chemin relatif à partir de l'emplacement de main.py """
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)