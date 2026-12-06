import argparse
import re
import socket
import subprocess
import time
from pathlib import Path


HOST = '127.0.0.1'
PORT = 3310


def port_is_open():
    try:
        with socket.create_connection((HOST, PORT), timeout=0.5):
            return True
    except OSError:
        return False


def main():
    parser = argparse.ArgumentParser(description='Inicia o MySQL do Wampserver para o BateriaLimpa.')
    parser.add_argument('--inicializar', action='store_true', help='Prepara uma nova pasta de dados local.')
    parser.add_argument('--wamp-root', type=Path, default=Path(r'C:\wamp64'), help='Pasta do Wampserver64.')
    args = parser.parse_args()
    project = Path(__file__).resolve().parents[1]
    data = project / 'instance' / 'mysql-wamp-isolado'
    if port_is_open():
        raise SystemExit(f'A porta {PORT} já está em uso. Confira a conexão BateriaLimpa Isolado.')

    config = args.wamp_root / 'wampmanager.conf'
    if not config.is_file():
        raise SystemExit(f'Wampserver64 não encontrado em {args.wamp_root}. Use --wamp-root para indicar a pasta.')
    version = re.search(r'^mysqlVersion\s*=\s*"([0-9.]+)"', config.read_text(encoding='latin-1'), re.MULTILINE)
    if not version:
        raise SystemExit(f'Versão do MySQL não encontrada em {config}.')
    server = args.wamp_root / 'bin' / 'mysql' / f'mysql{version[1]}' / 'bin' / 'mysqld.exe'
    if not server.is_file():
        raise SystemExit(f'Executável do MySQL do Wampserver não encontrado: {server}')
    error_log = data / 'bateria-limpa.err'
    if args.inicializar:
        data.mkdir(parents=True, exist_ok=True)
        if any(data.iterdir()):
            raise SystemExit(f'A inicialização exige uma pasta vazia: {data}')
        subprocess.run(
            [str(server), '--no-defaults', '--initialize-insecure', f'--datadir={data}', '--console'],
            check=True,
        )
    if not (data / 'mysql').is_dir():
        raise SystemExit('Inicialize a pasta de dados com --inicializar antes de iniciar o MySQL.')
    process = subprocess.Popen(
        [
            str(server), '--no-defaults', f'--datadir={data}',
            f'--bind-address={HOST}', f'--port={PORT}', '--mysqlx=OFF',
            f'--log-error={error_log}',
        ],
        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline and process.poll() is None:
        if port_is_open():
            print(f'MySQL disponível em {HOST}:{PORT}.')
            return
        time.sleep(0.3)
    raise SystemExit(f'O MySQL ainda não aceitou conexão. Consulte {error_log}.')


if __name__ == '__main__':
    main()
