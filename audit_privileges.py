import json
import os
import sys
import glob
import stat
import requests

def get_users(filter_system=True):
    """Extrae usuarios, filtrando opcionalmente los del sistema (UID < 1000)."""
    users = []
    try:
        with open('/etc/passwd', 'r') as f:
            for line in f:
                parts = line.strip().split(':')
                if len(parts) == 7:
                    uid = int(parts[2])
                    # Mantenemos a root (0) y usuarios estándar (>= 1000)
                    if filter_system and uid != 0 and uid < 1000:
                        continue
                    users.append({
                        'username': parts[0],
                        'uid': uid,
                        'gid': int(parts[3]),
                        'home': parts[5],
                        'shell': parts[6]
                    })
    except Exception as e:
        print(f"Error leyendo /etc/passwd: {e}", file=sys.stderr)
    return users

def get_groups(filter_system=True):
    """Extrae grupos, manteniendo los estándar y los críticos del sistema."""
    groups = []
    # Grupos que siempre queremos auditar, incluso si su GID < 1000
    critical_groups = ['root', 'sudo', 'adm', 'wheel', 'docker', 'lxd', 'lxc']
    try:
        with open('/etc/group', 'r') as f:
            for line in f:
                parts = line.strip().split(':')
                if len(parts) == 4:
                    gid = int(parts[2])
                    group_name = parts[0]
                    
                    if filter_system and gid < 1000 and group_name not in critical_groups:
                        continue
                        
                    members = parts[3].split(',') if parts[3] else []
                    groups.append({
                        'group_name': group_name,
                        'gid': gid,
                        'members': members
                    })
    except Exception as e:
        print(f"Error leyendo /etc/group: {e}", file=sys.stderr)
    return groups

def get_sudoers():
    """Extrae las reglas activas de sudoers, ignorando comentarios."""
    sudoers_files = ['/etc/sudoers']
    
    if os.path.isdir('/etc/sudoers.d'):
        for filepath in glob.glob('/etc/sudoers.d/*'):
            if not filepath.endswith('~') and '.' not in os.path.basename(filepath):
                sudoers_files.append(filepath)

    rules = {}
    for file in sudoers_files:
        if not os.path.isfile(file) or not os.access(file, os.R_OK):
            continue
        
        file_rules = []
        try:
            with open(file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        file_rules.append(line)
        except Exception as e:
            print(f"Error leyendo {file}: {e}", file=sys.stderr)
            
        if file_rules:
            rules[file] = file_rules
            
    return rules

def get_suid_sgid_binaries():
    """Busca binarios con SUID o SGID en rutas estándar."""
    # Limitamos la búsqueda a directorios binarios comunes para que el script sea rápido
    search_dirs = ['/bin', '/sbin', '/usr/bin', '/usr/sbin', '/usr/local/bin', '/usr/local/sbin']
    suspicious_files = []
    
    for directory in search_dirs:
        if not os.path.isdir(directory):
            continue
            
        for root, _, files in os.walk(directory):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    file_stat = os.stat(filepath)
                    mode = file_stat.st_mode
                    is_suid = bool(mode & stat.S_ISUID)
                    is_sgid = bool(mode & stat.S_ISGID)
                    
                    if is_suid or is_sgid:
                        suspicious_files.append({
                            'path': filepath,
                            'suid': is_suid,
                            'sgid': is_sgid,
                            'owner_uid': file_stat.st_uid,
                            'group_gid': file_stat.st_gid
                        })
                except Exception:
                    # Ignoramos enlaces rotos o archivos inaccesibles
                    pass 
                    
    return suspicious_files

def main():
    if os.geteuid() != 0:
        print("Error: Este script debe ejecutarse como root (ej. usando sudo).", file=sys.stderr)
        sys.exit(1)

    data = {
        "server_audit": {
            "users": get_users(),
            "groups": get_groups(),
            "sudoers_rules": get_sudoers(),
            "suid_sgid_binaries": get_suid_sgid_binaries()
        }
    }

    print(json.dumps(data, indent=4))
    
    # URL del webhook de producción en n8n
    webhook_url = "[https://tu-n8n.com/webhook/auditoria-seguridad](https://tu-n8n.com/webhook/auditoria-seguridad)"
    
    try:
        response = requests.post(webhook_url, json=data)
        if response.status_code == 200:
            print("Datos enviados a n8n correctamente.")
        else:
            print(f"Error en n8n: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error de conexión: {e}")

if __name__ == '__main__':
    main()