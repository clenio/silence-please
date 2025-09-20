#!/usr/bin/env python3
"""
Silence Please - CLI White Noise Player
Aplicação CLI simples para tocar white noise e sons de chuva para concentração.
"""

import os
import sys
import argparse

# Suprime mensagens informativas do pygame
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
# Configura pygame para não tentar acessar display
os.environ['SDL_VIDEODRIVER'] = 'dummy'

import random
import signal
import json
from pathlib import Path
from typing import List, Optional
import time
import subprocess

class SilencePleasePlayer:
    def __init__(self):
        self.audio_dir = Path.home() / ".silence-please" / "audio"
        self.audio_dir.mkdir(parents=True, exist_ok=True)
        
        # Arquivo de controle para comunicação entre processos
        self.control_file = Path.home() / ".silence-please" / "control.json"
        self.pid_file = Path.home() / ".silence-please" / "player.pid"
        
        self.current_sound = None
        self.is_playing = False
        self.should_stop = False
        self.mixer_initialized = False
    
    def _init_mixer(self):
        """Inicializa pygame mixer apenas quando necessário"""
        if self.mixer_initialized:
            return True
        
        try:
            # Importa pygame apenas quando necessário
            import pygame
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
            self.mixer_initialized = True
            return True
        except Exception as e:
            print(f"⚠️  Aviso: Problema na inicialização do áudio: {e}")
            # Tenta inicialização alternativa
            try:
                import pygame
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=1024)
                self.mixer_initialized = True
                return True
            except Exception:
                print("❌ Erro crítico: Não foi possível inicializar o sistema de áudio")
                return False
        
    def get_available_sounds(self) -> List[str]:
        """Retorna lista de arquivos de áudio disponíveis"""
        audio_files = []
        for file_path in self.audio_dir.glob("*.mp3"):
            audio_files.append(file_path.stem)
        return sorted(audio_files)
    
    def get_random_sound(self) -> Optional[str]:
        """Retorna um som aleatório disponível"""
        sounds = self.get_available_sounds()
        if not sounds:
            return None
        return random.choice(sounds)
    
    def save_player_state(self, sound: str, pid: int):
        """Salva o estado atual do player"""
        state = {
            "sound": sound,
            "pid": pid,
            "playing": True,
            "timestamp": time.time()
        }
        with open(self.control_file, 'w') as f:
            json.dump(state, f)
        
        # Salva PID em arquivo separado para facilitar stop
        with open(self.pid_file, 'w') as f:
            f.write(str(pid))
    
    def get_player_state(self) -> Optional[dict]:
        """Recupera o estado atual do player"""
        if not self.control_file.exists():
            return None
        try:
            with open(self.control_file, 'r') as f:
                return json.load(f)
        except:
            return None
    
    def clear_player_state(self):
        """Limpa o estado do player"""
        if self.control_file.exists():
            self.control_file.unlink()
        if self.pid_file.exists():
            self.pid_file.unlink()
    
    def is_player_running(self) -> bool:
        """Verifica se há um player rodando"""
        if not self.pid_file.exists():
            return False
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Verifica se o processo ainda existe
            os.kill(pid, 0)  # Signal 0 só verifica se processo existe
            return True
        except (OSError, ValueError):
            # Processo não existe mais, limpa arquivos
            self.clear_player_state()
            return False
    
    def stop_existing_player(self) -> bool:
        """Para um player existente"""
        if not self.pid_file.exists():
            return False
            
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Envia sinal TERM para parar graciosamente
            os.kill(pid, signal.SIGTERM)
            time.sleep(0.5)  # Aguarda um pouco
            
            # Verifica se ainda está rodando
            try:
                os.kill(pid, 0)
                # Se chegou aqui, ainda está rodando, força kill
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass  # Processo já terminou
            
            self.clear_player_state()
            return True
        except (OSError, ValueError):
            self.clear_player_state()
            return False
    
    def play(self, sound_key: Optional[str] = None, loop: bool = True, background: bool = False):
        """Toca um som específico ou aleatório"""
        # Para qualquer player existente
        if self.is_player_running():
            print("⏹️  Parando reprodução anterior...")
            self.stop_existing_player()
        
        available_sounds = self.get_available_sounds()
        
        if not available_sounds:
            print("❌ Nenhum arquivo de áudio encontrado!")
            print(f"📁 Adicione arquivos .mp3 em: {self.audio_dir}")
            return
        
        # Se não especificou som, escolhe aleatório
        if sound_key is None:
            sound_key = self.get_random_sound()
            print(f"🎲 Escolhendo aleatoriamente: {sound_key}")
        
        # Verifica se o som existe
        if sound_key not in available_sounds:
            print(f"❌ Som '{sound_key}' não encontrado.")
            print(f"🎵 Sons disponíveis: {', '.join(available_sounds)}")
            return
        
        if background:
            # Executa em background
            self._play_background(sound_key, loop)
        else:
            # Executa em foreground (modo antigo)
            self._play_foreground(sound_key, loop)
    
    def _play_background(self, sound_key: str, loop: bool):
        """Executa reprodução em processo background usando fork"""
        try:
            pid = os.fork()
            if pid == 0:
                # Processo filho - executa o player
                try:
                    self._setup_signal_handlers()
                    self.save_player_state(sound_key, os.getpid())
                    self._internal_play(sound_key, loop)
                except Exception as e:
                    print(f"Erro no processo filho: {e}")
                finally:
                    os._exit(0)
            else:
                # Processo pai
                time.sleep(0.1)  # Aguarda filho inicializar
                print(f"✅ Som '{sound_key}' iniciado em background (PID: {pid})")
                script_name = "silence-please" if getattr(sys, 'frozen', False) else "./silence-please.py"
                print(f"Use '{script_name} stop' para parar")
        except OSError as e:
            print(f"❌ Erro ao criar processo background: {e}")
            # Fallback para foreground
            print("🔄 Executando em foreground...")
            self._play_foreground(sound_key, loop)
    
    def _play_foreground(self, sound_key: str, loop: bool):
        """Executa reprodução em foreground (modo interativo)"""
        if not self._init_mixer():
            return
            
        file_path = self.audio_dir / f"{sound_key}.mp3"
        
        try:
            import pygame
            pygame.mixer.music.load(str(file_path))
            loops = -1 if loop else 0
            pygame.mixer.music.play(loops)
            
            self.current_sound = sound_key
            self.is_playing = True
            
            print(f"🎵 Tocando: {sound_key}")
            print("Pressione Ctrl+C para parar")
            
            # Mantém o programa rodando
            try:
                while pygame.mixer.music.get_busy():
                    time.sleep(0.1)
            except KeyboardInterrupt:
                self.stop()
                
        except Exception as e:
            print(f"❌ Erro ao tocar {sound_key}: {e}")
    
    def _setup_signal_handlers(self):
        """Configura handlers de sinal para o processo background"""
        def signal_handler(signum, frame):
            self.should_stop = True
            try:
                import pygame
                pygame.mixer.music.stop()
            except:
                pass
        
        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)
    
    def _internal_play(self, sound_key: str, loop: bool):
        """Método interno para reprodução background - não deve ser chamado diretamente"""
        self._setup_signal_handlers()
        
        if not self._init_mixer():
            return
            
        file_path = self.audio_dir / f"{sound_key}.mp3"
        
        try:
            import pygame
            pygame.mixer.music.load(str(file_path))
            loops = -1 if loop else 0
            pygame.mixer.music.play(loops)
            
            # Loop principal do background player
            while pygame.mixer.music.get_busy() and not self.should_stop:
                time.sleep(0.1)
                
        except Exception as e:
            print(f"❌ Erro ao tocar {sound_key}: {e}")
        finally:
            self.clear_player_state()
    
    def stop(self):
        """Para a reprodução (local ou background)"""
        # Para reprodução local
        if self.mixer_initialized:
            try:
                import pygame
                pygame.mixer.music.stop()
            except:
                pass
        self.is_playing = False
        
        # Para reprodução background se existir
        if self.stop_existing_player():
            print("⏹️  Reprodução background parada")
        else:
            print("⏹️  Reprodução parada")
    
    def kill_all(self):
        """Força finalização de todos os processos silence-please"""
        import subprocess
        import signal
        import time
        
        # Primeiro, para reprodução local se existir
        if self.mixer_initialized:
            try:
                import pygame
                pygame.mixer.music.stop()
            except:
                pass
        
        killed_count = 0
        try:
            # Busca todos os processos Python executando silence-please (com ou sem .py)
            result = subprocess.run(['pgrep', '-f', 'silence-please'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                pids = result.stdout.strip().split('\n')
                current_pid = str(os.getpid())
                
                for pid in pids:
                    if pid and pid != current_pid:  # Não mata o processo atual
                        try:
                            # Primeiro tenta SIGTERM (gracioso)
                            os.kill(int(pid), signal.SIGTERM)
                            killed_count += 1
                        except (OSError, ValueError):
                            pass
                
                # Aguarda um pouco para processos terminarem graciosamente
                if killed_count > 0:
                    time.sleep(0.3)
                    
                    # Verifica se ainda há processos e força SIGKILL se necessário
                    result2 = subprocess.run(['pgrep', '-f', 'silence-please'], 
                                           capture_output=True, text=True)
                    if result2.returncode == 0:
                        remaining_pids = result2.stdout.strip().split('\n')
                        force_killed = 0
                        for pid in remaining_pids:
                            if pid and pid != current_pid:
                                try:
                                    os.kill(int(pid), signal.SIGKILL)
                                    force_killed += 1
                                except (OSError, ValueError):
                                    pass
                        if force_killed > 0:
                            print(f"💀 {force_killed} processo(s) forçadamente finalizados")
                
                if killed_count > 0:
                    print(f"🔥 {killed_count} processo(s) silence-please finalizados")
                else:
                    print("✅ Nenhum processo órfão encontrado")
            else:
                print("✅ Nenhum processo silence-please ativo")
                
        except Exception as e:
            print(f"⚠️  Erro ao buscar processos: {e}")
        
        # Limpa arquivos de controle também
        self.clear_player_state()
        self.is_playing = False
    
    def pause(self):
        """Pausa a reprodução"""
        if not self.mixer_initialized:
            print("❌ Nenhuma reprodução ativa")
            return
            
        try:
            import pygame
            if self.is_playing:
                pygame.mixer.music.pause()
                print("⏸️  Pausado")
            else:
                pygame.mixer.music.unpause()
                print("▶️  Retomando")
        except:
            print("❌ Erro ao pausar/retomar")
        self.is_playing = not self.is_playing
    
    def status(self):
        """Mostra o status atual"""
        # Verifica reprodução local
        try:
            import pygame
            if self.mixer_initialized and self.current_sound and pygame.mixer.music.get_busy():
                print(f"🎵 Tocando (foreground): {self.current_sound}")
                return
        except:
            pass
        
        # Verifica reprodução background
        if self.is_player_running():
            state = self.get_player_state()
            if state:
                duration = int(time.time() - state.get('timestamp', 0))
                print(f"🎵 Tocando (background): {state['sound']}")
                print(f"⏰ Tempo: {duration}s")
                print(f"🔧 PID: {state['pid']}")
            else:
                print("🎵 Player background ativo (sem detalhes)")
        else:
            print("⏹️  Nenhum som tocando")
    
    def is_anything_playing(self) -> bool:
        """Verifica rapidamente se há qualquer reprodução ativa (para scripts)"""
        # Verifica processos primeiro (mais rápido)
        import subprocess
        try:
            result = subprocess.run(['pgrep', '-f', 'silence-please'], 
                                  capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                return True
        except:
            pass
        
        # Verifica player state
        if self.is_player_running():
            return True
            
        # Verifica reprodução local
        try:
            import pygame
            if self.mixer_initialized and pygame.mixer.music.get_busy():
                return True
        except:
            pass
            
        return False
    
    def list_sounds(self):
        """Lista todos os sons disponíveis"""
        available_sounds = self.get_available_sounds()
        
        if not available_sounds:
            print("❌ Nenhum arquivo de áudio encontrado!")
            print(f"📁 Pasta de áudio: {self.audio_dir}")
            print("💡 Adicione arquivos .mp3 na pasta acima")
            return
        
        print("🎵 Sons disponíveis:")
        for sound in available_sounds:
            print(f"  ✓ {sound}")
        
        print(f"\n📁 Pasta de áudio: {self.audio_dir}")
        script_name = "silence-please" if getattr(sys, 'frozen', False) else "./silence-please.py"
        print(f"🎲 Use '{script_name} play' para tocar aleatoriamente")
        print(f"🎯 Use '{script_name} play NOME' para tocar específico")
    
    def toggle(self, sound_key: Optional[str] = None, loop: bool = True):
        """Alterna entre tocar e parar: sempre limpa processos primeiro, depois decide se inicia"""
        # SEMPRE mata todos os processos primeiro (abordagem mais agressiva)
        print("🔍 Verificando processos ativos...")
        
        # Primeira verificação: processos do sistema
        import subprocess
        has_processes = False
        try:
            result = subprocess.run(['pgrep', '-f', 'silence-please'], 
                                  capture_output=True, text=True)
            has_processes = result.returncode == 0 and result.stdout.strip()
            if has_processes:
                print(f"🔍 Processos encontrados: {result.stdout.strip()}")
        except Exception as e:
            print(f"⚠️  Erro ao verificar processos: {e}")
        
        # Segunda verificação: player state
        player_running = self.is_player_running()
        if player_running:
            print("🔍 Player state ativo detectado")
        
        # Terceira verificação: mixer local
        mixer_active = False
        try:
            import pygame
            if self.mixer_initialized and self.current_sound:
                mixer_active = pygame.mixer.music.get_busy() if hasattr(pygame.mixer.music, 'get_busy') else True
                if mixer_active:
                    print("🔍 Mixer local ativo detectado")
        except:
            pass
        
        # Se há QUALQUER coisa ativa, mata tudo
        if has_processes or player_running or mixer_active:
            print("⏯️  Finalizando reprodução...")
            self.kill_all()
            return
        
        # Se chegou aqui, nada estava tocando - inicia novo som
        print("✨ Nenhuma reprodução ativa, iniciando som...")
        available_sounds = self.get_available_sounds()
        
        if not available_sounds:
            print("❌ Nenhum arquivo de áudio encontrado!")
            print(f"📁 Adicione arquivos .mp3 em: {self.audio_dir}")
            return
        
        # Se não especificou som, escolhe aleatório ou usa o último tocado
        if sound_key is None:
            state = self.get_player_state()
            if state and state.get('sound') in available_sounds:
                # Reutiliza o último som tocado
                sound_key = state['sound']
                print(f"⏯️  Retomando último som: {sound_key}")
            else:
                # Escolhe aleatório
                sound_key = self.get_random_sound()
                print(f"⏯️  Iniciando som aleatório: {sound_key}")
        else:
            print(f"⏯️  Iniciando: {sound_key}")
        
        # Inicia reprodução em background
        self.play(sound_key, loop=loop, background=True)
    


def main():
    
    parser = argparse.ArgumentParser(description="Silence Please - CLI White Noise Player")
    subparsers = parser.add_subparsers(dest='command', help='Comandos disponíveis')
    
    # Comando play
    play_parser = subparsers.add_parser('play', help='Toca um som (aleatório se não especificado)')
    play_parser.add_argument('sound', nargs='?', help='Nome do arquivo (sem .mp3) - opcional')
    play_parser.add_argument('--no-loop', action='store_true', help='Não repetir em loop')
    play_parser.add_argument('-b', '--background', action='store_true', help='Executa em background (padrão)')
    
    # Comando toggle
    toggle_parser = subparsers.add_parser('toggle', help='Alterna entre tocar e parar (inicia se parado, para se tocando)')
    toggle_parser.add_argument('sound', nargs='?', help='Nome do arquivo (sem .mp3) - opcional')
    toggle_parser.add_argument('--no-loop', action='store_true', help='Não repetir em loop')
    
    # Outros comandos
    subparsers.add_parser('stop', help='Para a reprodução')
    subparsers.add_parser('kill-all', help='Força finalização de todos os processos silence-please')
    subparsers.add_parser('pause', help='Pausa/retoma a reprodução') 
    subparsers.add_parser('status', help='Mostra o status atual')
    subparsers.add_parser('list', help='Lista sons disponíveis')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    player = SilencePleasePlayer()
    
    if args.command == 'play':
        # Por padrão sempre em background (True sempre)
        player.play(args.sound, loop=not args.no_loop, background=True)
    elif args.command == 'toggle':
        player.toggle(args.sound, loop=not args.no_loop)
    elif args.command == 'stop':
        player.stop()
    elif args.command == 'kill-all':
        player.kill_all()
    elif args.command == 'pause':
        player.pause()
    elif args.command == 'status':
        player.status()
    elif args.command == 'list':
        player.list_sounds()


if __name__ == "__main__":
    main()
