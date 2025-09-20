#!/usr/bin/env python3
"""
Script de instalação do Silence Please
Copia os arquivos de áudio para a pasta padrão do usuário e adiciona o comando ao PATH
"""

import os
import shutil
import sys
from pathlib import Path

def install_audio_files():
    """Copia arquivos de áudio para a pasta padrão"""
    # Pasta de destino
    audio_dir = Path.home() / ".silence-please" / "audio"
    
    # Pasta de origem (onde estão os arquivos de áudio no projeto)
    source_audio_dir = Path(__file__).parent / "audio"
    
    # Verificar se a pasta de origem existe
    if not source_audio_dir.exists():
        print("❌ Erro: Pasta 'audio' não encontrada no projeto")
        sys.exit(1)
    
    # Criar pasta de destino se não existir
    print(f"📁 Criando diretório: {audio_dir}")
    audio_dir.mkdir(parents=True, exist_ok=True)
    
    # Copiar arquivos de áudio
    audio_files = list(source_audio_dir.glob("*.mp3"))
    
    if not audio_files:
        print("⚠️  Nenhum arquivo .mp3 encontrado na pasta audio/")
        return
    
    print(f"📋 Encontrados {len(audio_files)} arquivos de áudio:")
    
    for audio_file in audio_files:
        dest_file = audio_dir / audio_file.name
        print(f"  📄 Copiando: {audio_file.name}")
        
        # Copiar arquivo
        shutil.copy2(audio_file, dest_file)

def install_binary():
    """Instala o script no PATH do usuário"""
    # Diretório de binários do usuário
    bin_dir = Path.home() / ".local" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    
    # Arquivo de origem
    source_script = Path(__file__).parent / "silence-please.py"
    
    # Arquivo de destino (sem extensão .py)
    dest_script = bin_dir / "silence-please"
    
    print(f"🔗 Instalando comando 'silence-please' em: {dest_script}")
    
    # Copiar o script
    shutil.copy2(source_script, dest_script)
    
    # Garantir que seja executável
    dest_script.chmod(0o755)
    
    return bin_dir

def update_path_instructions(bin_dir):
    """Mostra instruções para atualizar o PATH se necessário"""
    # Verificar se ~/.local/bin está no PATH
    current_path = os.environ.get('PATH', '')
    
    if str(bin_dir) not in current_path:
        print(f"\n⚠️  ATENÇÃO: O diretório {bin_dir} não está no seu PATH")
        print("📝 Para usar 'silence-please' de qualquer lugar, adicione esta linha ao seu shell:")
        print()
        
        # Detectar shell
        shell = os.environ.get('SHELL', '/bin/bash')
        if 'zsh' in shell:
            config_file = "~/.zshrc"
        elif 'fish' in shell:
            config_file = "~/.config/fish/config.fish"
            print(f'   echo "set -gx PATH {bin_dir} $PATH" >> {config_file}')
            print(f"   source {config_file}")
            return
        else:
            config_file = "~/.bashrc"
        
        print(f'   echo "export PATH={bin_dir}:$PATH" >> {config_file}')
        print(f"   source {config_file}")
        print()
        print("🔄 Ou reinicie seu terminal")
    else:
        print("✅ PATH já configurado corretamente!")

def main():
    print("🎵 Instalando Silence Please...")
    
    # Instalar arquivos de áudio
    install_audio_files()
    
    # Instalar binário
    bin_dir = install_binary()
    
    # Verificar PATH
    update_path_instructions(bin_dir)
    
    print(f"\n✅ Instalação concluída!")
    print(f"🎵 Use 'silence-please list' para ver os sons disponíveis")
    print(f"🎮 Use 'silence-please play' para começar a tocar!")
    print(f"📍 Funciona de qualquer diretório!")

if __name__ == "__main__":
    main()