"""
Fonctions utilitaires pour le système de réception satellite
"""

import logging
import sys
from pathlib import Path
import shutil
import subprocess
from datetime import timedelta

def setup_logging(config):
    """
    Configure le système de logging selon la configuration
    
    Args:
        config: Dictionnaire de configuration
    """
    log_config = config.get('logging', {})
    level = getattr(logging, log_config.get('level', 'INFO'))
    
    # Format des logs
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    handlers = []
    
    # Handler console
    if log_config.get('console', True):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(logging.Formatter(log_format))
        handlers.append(console_handler)
    
    # Handler fichier
    if log_config.get('file', True):
        log_dir = Path(config['output']['logs_dir'])
        log_dir.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_dir / 'satellite_receiver.log')
        file_handler.setFormatter(logging.Formatter(log_format))
        handlers.append(file_handler)
    
    # Configuration du logger racine
    logging.basicConfig(
        level=level,
        handlers=handlers,
        force=True
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging configuré au niveau {log_config.get('level', 'INFO')}")

def ensure_directories(config):
    """
    Crée tous les répertoires nécessaires
    
    Args:
        config: Dictionnaire de configuration
    """
    logger = logging.getLogger(__name__)
    
    directories = [
        config['output']['images_dir'],
        config['output']['audio_dir'],
        config['output']['logs_dir'],
        config['tle']['cache_dir']
    ]
    
    for directory in directories:
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Répertoire créé/vérifié: {path}")

def check_dependencies():
    """
    Vérifie que toutes les dépendances système sont installées
    
    Returns:
        bool: True si toutes les dépendances sont présentes
    """
    logger = logging.getLogger(__name__)
    
    dependencies = {
        'rtl_test': 'rtl-sdr',
        'rtl_fm': 'rtl-sdr',
        'noaa-apt': 'noaa-apt'
    }
    
    all_present = True
    
    for cmd, package in dependencies.items():
        if shutil.which(cmd) is None:
            logger.warning(f"⚠️  {cmd} non trouvé. Installez {package}")
            all_present = False
        else:
            logger.debug(f"✅ {cmd} trouvé")
    
    return all_present

def format_duration(seconds):
    """
    Formate une durée en secondes en format lisible
    
    Args:
        seconds: Durée en secondes
        
    Returns:
        str: Durée formatée (ex: "10m 30s")
    """
    td = timedelta(seconds=int(seconds))
    minutes, seconds = divmod(td.seconds, 60)
    hours, minutes = divmod(minutes, 60)
    
    parts = []
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if seconds > 0:
        parts.append(f"{seconds}s")
    
    return " ".join(parts) if parts else "0s"

def format_datetime(dt):
    """
    Formate un datetime pour l'affichage
    
    Args:
        dt: objet datetime
        
    Returns:
        str: Date/heure formatée
    """
    return dt.strftime("%Y-%m-%d %H:%M:%S")

def send_notification(title, message):
    """
    Envoie une notification système (Linux uniquement)
    
    Args:
        title: Titre de la notification
        message: Message de la notification
    """
    try:
        if shutil.which('notify-send'):
            subprocess.run(['notify-send', title, message], check=False)
    except Exception:
        pass  # Notification optionnelle, pas critique
